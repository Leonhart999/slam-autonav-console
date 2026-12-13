"""本地设置服务：保留启动快照，每次读写重新合并默认配置和用户覆盖。"""
import threading
from pathlib import Path

import yaml

from .display_paths import shown
from .config import bilingual, merge
from .settings_common import MISSING, error, lookup, now_iso
from .settings_store import (assign, file_lock, mapping_text, read_mapping, read_text, render,
                             save_overrides, yaml_text)
from .settings_validation import (FIELDS, IMPORT_SKIP, check_effective, check_keys, desired_overrides,
                                  raw_fields, same_override)

IMPORT_LIMIT = 256 * 1024


def import_values(text):
    if not isinstance(text, str):
        raise error(422, 'settings_import_invalid', reason='type')
    try:
        if len(text.encode('utf-8')) > IMPORT_LIMIT:
            raise error(422, 'settings_import_invalid', reason='size')
        document = mapping_text(text)
    except (yaml.YAMLError, UnicodeError, RecursionError, OverflowError, TypeError):
        raise error(422, 'settings_import_invalid', reason='yaml') from None
    except ValueError as exc:
        reason = 'mapping' if exc.args == ('mapping',) else 'yaml'
        raise error(422, 'settings_import_invalid', reason=reason) from None

    # Report an unknown subtree once. Traversal is bounded by the depth of the whitelist,
    # even if the input uses recursive aliases or has a very large unrelated subtree.
    updates, ignored = {}, []

    def visit(tree, prefix):
        for name, value in tree.items():
            key = prefix + str(name)
            if not isinstance(name, str) or '.' in name:
                ignored.append(key)
            elif key in IMPORT_SKIP:
                ignored.append(key)
            elif key in FIELDS:
                updates[key] = value
            elif isinstance(value, dict) and any(k.startswith(key + '.') for k in FIELDS):
                visit(value, key + '.')
            else:
                ignored.append(key)

    visit(document, '')
    return updates, ignored


class Settings:
    def __init__(self, cfg, *, renderer=render):
        self.renderer = renderer
        self.cfg = cfg
        self.target = Path(cfg['user_config_target']) if cfg.get('user_config_target') else None
        self.shipped = Path(cfg['config_files'][0])
        self.lock = threading.Lock()
        self.running = raw_fields(merge(self.defaults(), read_mapping(read_text(self.target))))

    def defaults(self):
        try:
            return read_mapping(self.shipped.read_text(encoding='utf-8'))
        except (OSError, UnicodeError):
            raise error(500, 'settings_file_error', reason='read') from None

    def payload(self, defaults, user):
        effective = merge(defaults, user)
        values = raw_fields(effective)
        profiles = lookup(effective, 'mapping.slam_profiles') or {}
        stacks = self.cfg.get('stacks', {})
        options = [{'name': name, 'label': bilingual(stacks.get(name, {}).get('label'), name)}
                   for name in profiles]
        return {
            'user_file': shown(str(self.target)) if self.target else None,
            'writable': self.target is not None,
            'reason': None if self.target else 'no_user_config',
            'fields': {key: {'value': value, 'default': lookup(defaults, key),
                             'overridden': lookup(user, key, MISSING) is not MISSING}
                       for key, value in values.items()},
            'options': {'batch.slam_stacks': options},
            'read_only': {'server.host': lookup(effective, 'server.host', '127.0.0.1')},
            'pending_restart': values != self.running,
        }

    def require_target(self):
        if self.target is None:
            raise error(409, 'settings_read_only')

    def get(self):
        return self.payload(self.defaults(), read_mapping(read_text(self.target)))

    def reset_all(self):
        return self.apply({}, list(FIELDS))

    def export(self):
        user = read_mapping(read_text(self.target))
        exported = {}
        for key in FIELDS:
            value = lookup(user, key, MISSING)
            if value is not MISSING:
                assign(exported, key, value)
        return dict(format='robot_console.settings', version=1, exported_at=now_iso(),
                    console_yaml=yaml_text(exported) if exported else '')

    def import_yaml(self, text):
        self.require_target()
        values, ignored = import_values(text)
        resets = [k for k in FIELDS if k not in values and k not in IMPORT_SKIP]
        return dict(self.apply(values, resets), ignored=ignored)

    def apply(self, updates, resets):
        self.require_target()
        check_keys(updates, resets)
        with self.lock, file_lock(self.target):
            defaults = self.defaults()
            original = read_text(self.target)
            user = read_mapping(original)
            profiles = lookup(merge(defaults, user), 'mapping.slam_profiles') or {}
            desired = desired_overrides(updates, resets, defaults, profiles)
            changes = {k: v for k, v in desired.items() if not same_override(lookup(user, k, MISSING), v)}
            for key, value in changes.items():
                assign(user, key, value)
            effective = merge(defaults, user)
            check_effective(effective, self.running, self.cfg['server'], desired)
            save_overrides(self.target, original, changes, user, renderer=self.renderer)
            result = self.payload(defaults, user)
            result.update(changed=list(changes), restart_required=result['pending_restart'])
            return result
