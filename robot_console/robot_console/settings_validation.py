"""允许修改的字段、覆盖值计算，以及重启前的有效配置检查。"""
import os
import re
import socket
from urllib.parse import urlsplit

from .settings_common import MISSING, error, invalid, lookup

# Folders: checked at save time so a restart cannot fail on them (exists as a file, or not creatable)
DIR_KEYS = ('paths.data_root', 'mapping.maps_dir', 'mapping.runs_dir', 'evaluation.results_dir', 'server.log_dir',
            'playback.bag_dirs')
# Machine-specific folders are not taken from an imported file: data_root also decides which plugin folders and
# plugin state the console trusts, so a shared settings file must not be able to point it elsewhere
IMPORT_SKIP = DIR_KEYS
TOPIC = re.compile(r'(/[A-Za-z_][A-Za-z0-9_]*)+')


def number(low, high, integer=False):
    def check(key, value):
        if isinstance(value, bool) or not isinstance(value, int if integer else (int, float)):
            raise invalid(key, 'type')
        if not low <= value <= high:
            raise invalid(key, 'range', min=low, max=high)
    return check


def string(key, value):
    if not isinstance(value, str):
        raise invalid(key, 'type')


def path_value(key, value):
    string(key, value)
    if (not value.startswith(('/', '~', '${data_root}')) or len(value) > 512
            or any(c in value for c in '\0\r\n')
            or (key == 'paths.data_root' and '${data_root}' in value)
            or (key == 'navigation.default_map' and not value.endswith('.yaml'))):
        raise invalid(key, 'format')


def topic(key, value):
    string(key, value)
    if not TOPIC.fullmatch(value) and not (key == 'mapping.gt_topic' and value == ''):
        raise invalid(key, 'format')


def location(key, value):
    string(key, value)
    market = key in ('plugins.market.index_urls', 'market_index_url', 'market_index_urls')
    if value == '' and not market:
        return
    if any(c in value for c in '\0\r\n'):
        raise invalid(key, 'format')
    if key in ('pip_index_url', 'plugins.pip.index_url'):
        if not value.startswith(('http://', 'https://')):
            raise invalid(key, 'format')
        return
    if market and os.path.isabs(value):
        return
    schemes = ('https://',) if market else ('http://', 'https://')
    if key in ('plugins.pip.proxy', 'pip_proxy'):   # pip (with PySocks) also takes SOCKS; the market does not
        schemes += ('socks5://', 'socks5h://')
    try:
        parts = urlsplit(value)
        if market and value.startswith('file://') and parts.path:
            return
        if (not value.startswith(schemes) or not parts.hostname or parts.port == 0
                or any(c.isspace() for c in value)):
            raise ValueError
    except ValueError:
        raise invalid(key, 'format') from None


def sequence(check_item, low, high, *, unique=True, ordered=False):
    def check(key, value):
        if not isinstance(value, list):
            raise invalid(key, 'type')
        if not low <= len(value) <= high:
            raise invalid(key, 'count', min=low, max=high)
        for item in value:
            check_item(key, item)
        if ordered and value[0] >= value[1]:
            raise invalid(key, 'order')
        if unique and len(set(value)) != len(value):
            raise invalid(key, 'duplicate')
    return check


FIELDS = {
    'paths.data_root': path_value,
    'mapping.maps_dir': path_value,
    'mapping.runs_dir': path_value,
    'evaluation.results_dir': path_value,
    'server.log_dir': path_value,
    'playback.bag_dirs': sequence(path_value, 1, 8),
    'evaluation.rpe_delta': number(0.01, 100),
    'evaluation.max_diff': number(0.0001, 1),
    'mapping.gt_topic': topic,
    'batch.slam_stacks': sequence(string, 1, 16),
    'batch.run_timeout': number(30, 86400, integer=True),
    'batch.ready_timeout': number(5, 3600, integer=True),
    'batch.max_runs': number(1, 1000, integer=True),
    'batch.speeds': sequence(number(0.1, 100), 1, 8),
    'navigation.default_map': path_value,
    'navigation.goal_timeout': number(1, 86400),
    'navigation.speed_scale_range': sequence(number(0.1, 20), 2, 2, ordered=True),
    'navigation.max_w_cap': number(0.1, 10),
    'playback.rates': sequence(number(0.05, 64), 1, 10),
    'teleop.max_v': number(0.05, 20),
    'teleop.recommended_v': sequence(number(0, 20), 2, 2, ordered=True),
    'teleop.max_w': number(0.05, 10),
    'teleop.timeout': number(0.1, 10),
    'teleop.topic': topic,
    'estop.zero_duration': number(0.2, 10),     # > 0: an E-stop always holds zero velocity for a while
    'server.port': number(1024, 65535, integer=True),
    'server.status_rate': number(0.2, 20),
    'plugins.pip.proxy': location,
    'plugins.pip.index_url': location,
    'plugins.market.proxy': location,
    'plugins.market.index_urls': sequence(location, 1, 8, unique=False),
}


def same_override(left, right):
    """Preserve the supplied numeric type, including inside lists."""
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(same_override(a, b) for a, b in zip(left, right))
    return type(left) is type(right) and left == right


def raw_fields(tree):
    return {key: lookup(tree, key) for key in FIELDS}


def expand_raw(value, data_root):
    value = str(value).replace('${data_root}', os.path.expanduser(str(data_root or '~/robot_console_data')))
    return os.path.expanduser(value)


def check_dir(key, raw, data_root):
    """A folder the console creates at start: it must not exist as a file and must be creatable."""
    path = expand_raw(raw, data_root)
    if os.path.exists(path):
        if not os.path.isdir(path):
            raise invalid(key, 'not_dir')
        if not os.access(path, os.W_OK | os.X_OK):
            raise invalid(key, 'not_writable')
        return
    parent = os.path.dirname(os.path.abspath(path))
    while parent and not os.path.exists(parent):
        parent = os.path.dirname(parent)
    if not os.path.isdir(parent) or not os.access(parent, os.W_OK | os.X_OK):
        raise invalid(key, 'not_writable')


def port_busy(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((host or '127.0.0.1', port))
        except OSError:
            return True
    return False


def check_keys(updates, resets):
    if not isinstance(updates, dict):
        raise invalid('set', 'type')
    if not isinstance(resets, list) or not all(isinstance(key, str) for key in resets):
        raise invalid('reset', 'type')
    for key in [*updates, *resets]:
        if key not in FIELDS:
            raise error(422, 'setting_unknown', key=key)


def desired_overrides(updates, resets, defaults, profiles):
    desired = {}
    for key, value in updates.items():
        FIELDS[key](key, value)
        if key == 'batch.slam_stacks' and any(name not in profiles for name in value):
            raise invalid(key, 'option')
        desired[key] = MISSING if value == lookup(defaults, key, MISSING) else value
    desired.update(dict.fromkeys(resets, MISSING))
    return desired


def check_effective(effective, running, server, desired):
    # Folders and port as the next start will see them (explicit values, resets and folders derived from
    # ${data_root} alike): whatever differs from the running console must work, or the restart fails
    data_root = lookup(effective, 'paths.data_root')
    root_moved = data_root != running.get('paths.data_root')
    for key in DIR_KEYS:
        raw = lookup(effective, key)
        if raw is None or (raw == running.get(key) and not root_moved):
            continue
        for item in (raw if isinstance(raw, list) else [raw]):
            check_dir(key, item, data_root)
    port = lookup(effective, 'server.port')
    running_port = server.get('port')
    if isinstance(port, int) and port != running_port and port_busy(server.get('host'), port):
        raise invalid('server.port', 'busy')
    if {'teleop.recommended_v', 'teleop.max_v'} & desired.keys():
        pair = lookup(effective, 'teleop.recommended_v', MISSING)
        limit = lookup(effective, 'teleop.max_v', 0.6)
        if pair is not MISSING:
            FIELDS['teleop.max_v']('teleop.max_v', limit)
            FIELDS['teleop.recommended_v']('teleop.recommended_v', pair)
            if pair[1] > limit:
                raise invalid('teleop.recommended_v', 'range', min=0, max=limit)
