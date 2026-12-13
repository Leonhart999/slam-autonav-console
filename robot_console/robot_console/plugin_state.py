"""插件开关、设置与密钥的本地状态文件。"""
import copy
import json
import os
import sys
import threading

from .plugin_common import PluginError
from .plugin_manifest import check_value


# ---------------- state file ----------------

class StateFile:
    """Enabled flags and settings of every plugin: {"version": 1, "plugins": {id: {"enabled", "settings"}}}."""

    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.data = self._read()

    def _read(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            return {'version': 1, 'plugins': {}}
        except (OSError, ValueError) as e:
            # Keep the broken file for the user, start with everything disabled
            print(f'[robot_console] plugin state {self.path} unreadable ({e}); plugins start disabled',
                  file=sys.stderr)
            try:
                os.replace(self.path, self.path + '.broken')
            except OSError:
                pass
            return {'version': 1, 'plugins': {}}
        plugins = data.get('plugins') if isinstance(data, dict) else None
        return {'version': 1, 'plugins': plugins if isinstance(plugins, dict) else {}}

    def entry(self, pid):
        e = self.data['plugins'].get(pid)
        return e if isinstance(e, dict) else {}

    def enabled(self, pid):
        return self.entry(pid).get('enabled') is True

    def settings(self, pid):
        s = self.entry(pid).get('settings')
        return dict(s) if isinstance(s, dict) else {}

    def update(self, pid, **fields):
        with self.lock:
            plugins = self.data['plugins'].copy()
            plugins[pid] = {**self.entry(pid), **fields}
            self._write(plugins)

    def forget(self, pid):
        """Drop the enabled flag and the settings of a plugin (uninstall with purge)."""
        with self.lock:
            if pid in self.data['plugins']:
                plugins = self.data['plugins'].copy()
                del plugins[pid]
                self._write(plugins)

    def _write(self, plugins):
        candidate = {**self.data, 'plugins': plugins}
        os.makedirs(os.path.dirname(self.path) or '.', exist_ok=True)
        tmp = self.path + '.tmp'
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(candidate, f, ensure_ascii=False, indent=2)
        os.chmod(tmp, 0o600)
        os.replace(tmp, self.path)
        self.data = candidate

    def values(self, pid, manifest, secrets=False):
        """Setting values with defaults filled in. Stored values that no longer fit the manifest (the plugin was
        updated) fall back to the default."""
        stored = self.settings(pid)
        out = {}
        for spec in (manifest['settings'] if manifest else []):
            value = stored.get(spec['key'], spec['default'])
            try:
                value = check_value(spec, value)
            except PluginError:
                value = spec['default']
            if spec['type'] == 'secret' and not secrets:
                continue
            out[spec['key']] = value
        return out

    def settings_view(self, pid, manifest):
        if manifest is None:
            raise PluginError('plugin_unusable', status=409, id=pid)
        stored = self.settings(pid)
        return {'values': self.values(pid, manifest),
                'secrets': {s['key']: bool(stored.get(s['key'])) for s in manifest['settings']
                            if s['type'] == 'secret'}}

    def save_settings(self, pid, manifest, values, clear=()):
        """values: new values (only the keys to change; a secret given as '' stays unchanged).
        clear: secrets to remove. Everything is checked before anything is written."""
        if manifest is None:
            raise PluginError('plugin_unusable', status=409, id=pid)
        specs = {s['key']: s for s in manifest['settings']}
        if not isinstance(values, dict):
            raise PluginError('plugin_setting_type', key='values', type='object')
        for key in list(values) + list(clear):
            if key not in specs:
                raise PluginError('plugin_setting_unknown', key=key)
        stored = self.settings(pid)
        new = copy.deepcopy(stored)
        for key, value in values.items():
            spec = specs[key]
            if spec['type'] == 'secret' and value == '':
                continue
            new[key] = check_value(spec, value)
        for key in clear:
            if specs[key]['type'] != 'secret':
                raise PluginError('plugin_setting_type', key=key, type='secret')
            new.pop(key, None)
        # drop keys the manifest no longer has
        new = {k: v for k, v in new.items() if k in specs}
        self.update(pid, settings=new)
        return self.settings_view(pid, manifest)
