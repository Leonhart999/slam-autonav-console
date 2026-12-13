"""Edit the raw console configuration. Running services keep their startup configuration."""
import os
import socket
import ssl
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .display_paths import shown
from . import settings_host, settings_local, settings_network, settings_store, settings_updates
from .settings_common import GITHUB, MISSING, error, invalid, lookup, now_iso
from .settings_host import about, disk_info
from .settings_local import IMPORT_LIMIT, import_values
from .settings_network import DEFAULT_INDEX_URLS, PYPI, market_summary, probe_error
from .settings_proxy import ProxyTransport, TunnelTLS, WebRedirect, socks_socket, urlopen
from .settings_routes import SettingsRoute, attach_settings_routes, require_json
from .settings_store import (HEADER, YAML, RoundTripError, assign, backup, file_lock, mapping_text, read_mapping,
                             read_text, render, write_config, yaml_text)
from .settings_updates import version_key
from .settings_validation import (DIR_KEYS, FIELDS, IMPORT_SKIP, TOPIC, check_dir, expand_raw, location, number,
                                  path_value, port_busy, raw_fields, same_override, sequence, string, topic)
from .version import REPO, VERSION

__all__ = [
    'Settings', 'UpdateCheck', 'SettingsRoute', 'register_settings_routes', 'require_json',
    'GITHUB', 'PYPI', 'REPO', 'VERSION', 'DEFAULT_INDEX_URLS', 'HEADER', 'YAML', 'RoundTripError',
    'MISSING', 'IMPORT_LIMIT', 'DIR_KEYS', 'FIELDS', 'IMPORT_SKIP', 'TOPIC',
    'error', 'invalid', 'lookup', 'now_iso', 'shown', 'about', 'disk_info', 'folder_info', 'storage',
    'assign', 'backup', 'checked_render', 'file_lock', 'mapping_text', 'read_mapping', 'read_text',
    'render', 'write_config', 'yaml_text', 'import_values', 'check_dir', 'expand_raw', 'location',
    'number', 'path_value', 'port_busy', 'raw_fields', 'same_override', 'sequence', 'string', 'topic',
    'network_probe', 'market_summary', 'probe_error', 'version_key', 'socks_socket', 'ProxyTransport',
    'TunnelTLS', 'WebRedirect', 'urlopen', 'os', 'socket', 'ssl', 'time', 'urllib',
]
if YAML is not None:
    from .settings_store import ConsoleResolver
    __all__ += ['ConsoleResolver']


# 保留原入口；时钟、请求和 YAML 渲染在实际调用时解析，注册后也可替换。
class Settings(settings_local.Settings):
    def __init__(self, cfg):
        super().__init__(cfg, renderer=lambda original, changes: render(original, changes))


def checked_render(original, changes, expected):
    return settings_store.checked_render(original, changes, expected, renderer=render)


class UpdateCheck(settings_updates.UpdateCheck):
    def __init__(self, proxy):
        super().__init__(proxy, fetch=lambda url, proxy, timeout: urlopen(url, proxy, timeout),
                         clock=lambda: time.monotonic())


def folder_info(key, path):
    return settings_host.folder_info(key, path, clock=time.monotonic)


def storage(cfg, pool):
    return settings_host.storage(cfg, pool, scan=folder_info)


def network_probe(target, url, proxy):
    return settings_network.network_probe(target, url, proxy, fetch=urlopen, clock=time.monotonic)


def register_settings_routes(app, cfg, plugins=None):
    settings = Settings(cfg)
    market_proxy = settings_network.configured_proxy(cfg)
    updates = UpdateCheck(market_proxy)
    scans = ThreadPoolExecutor(max_workers=16, thread_name_prefix='console-storage')

    def check_network(body):
        return settings_network.check_network(cfg, body, market_proxy, probe=network_probe)

    attach_settings_routes(app, settings, updates, storage_info=lambda: storage(cfg, scans),
                           about_info=lambda: about(cfg, plugins), check_network=check_network)
