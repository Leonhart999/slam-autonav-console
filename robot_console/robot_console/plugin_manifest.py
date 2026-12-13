"""插件清单、依赖声明和设置值校验，扫描时不加载插件代码。"""
import json
import math
import os
import re

import yaml

from .plugin_common import PluginError, _inside

PLUGIN_API = 1                     # version of the plugin interface this console implements
SUPPORTED_APIS = (1,)
MANIFEST = 'plugin.yaml'
ID_RE = re.compile(r'^[a-z][a-z0-9_]{1,39}$')
MODULE_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
KEY_RE = re.compile(r'^[a-z][a-z0-9_]{0,39}$')
SETTING_TYPES = ('string', 'text', 'number', 'integer', 'boolean', 'select', 'secret')
MAX_LENGTH = {'string': 1000, 'text': 20000, 'secret': 4000}
# One pip requirement: a name with optional extras and version specifiers. No URLs, paths, markers or pip options,
# so a manifest cannot point pip at another index or run an option such as --index-url.
_SPEC = r'(?:===|==|!=|~=|<=|>=|<|>)\s*[A-Za-z0-9.*+!_-]+'
REQ_RE = re.compile(rf'^[A-Za-z0-9][A-Za-z0-9._-]*(?:\[[A-Za-z0-9._-]+(?:,[A-Za-z0-9._-]+)*\])?'
                    rf'(?:\s*{_SPEC}(?:\s*,\s*{_SPEC})*)?$')
MAX_REQUIREMENTS = 40


# ---------------- manifest ----------------

def _bilingual(value, field, required=False):
    if value is None or value == '':
        if required:
            raise PluginError('plugin_manifest_field', field=field)
        return {'zh': '', 'en': ''}
    if isinstance(value, str):
        return {'zh': value, 'en': value}
    if isinstance(value, dict) and all(isinstance(value.get(k, ''), str) for k in ('zh', 'en')):
        zh, en = value.get('zh') or '', value.get('en') or ''
        if required and not (zh or en):
            raise PluginError('plugin_manifest_field', field=field)
        return {'zh': zh or en, 'en': en or zh}
    raise PluginError('plugin_manifest_field', field=field)


def _optional_str(m, key):
    value = m.get(key)
    if value is None:
        return ''
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        raise PluginError('plugin_manifest_field', field=key)
    return str(value)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _setting(raw, index):
    field = f'settings[{index}]'
    if not isinstance(raw, dict):
        raise PluginError('plugin_manifest_field', field=field)
    key = raw.get('key')
    if not isinstance(key, str) or not KEY_RE.match(key):
        raise PluginError('plugin_manifest_field', field=f'{field}.key')
    kind = raw.get('type')
    if kind not in SETTING_TYPES:
        raise PluginError('plugin_manifest_field', field=f'settings.{key}.type')
    s = {'key': key, 'type': kind, 'label': _bilingual(raw.get('label') or key, f'settings.{key}.label'),
         'help': _bilingual(raw.get('help'), f'settings.{key}.help')}
    if kind in ('number', 'integer'):
        for bound in ('min', 'max', 'step'):
            if raw.get(bound) is not None:
                if not _number(raw[bound]) or (kind == 'integer' and bound != 'step' and int(raw[bound]) != raw[bound]):
                    raise PluginError('plugin_manifest_field', field=f'settings.{key}.{bound}')
                s[bound] = raw[bound]
        if 'min' in s and 'max' in s and s['min'] > s['max']:
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.min')
    if kind in MAX_LENGTH:
        limit = raw.get('max_length', MAX_LENGTH[kind])
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_LENGTH[kind]:
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.max_length')
        s['max_length'] = limit
    if kind == 'select':
        options = raw.get('options')
        if not isinstance(options, list) or not options:
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.options')
        s['options'] = []
        for o in options:
            value, label = (o.get('value'), o.get('label')) if isinstance(o, dict) else (o, None)
            if not isinstance(value, str) and not _number(value):
                raise PluginError('plugin_manifest_field', field=f'settings.{key}.options')
            s['options'].append({'value': value, 'label': _bilingual(label if label is not None else str(value),
                                                                     f'settings.{key}.options')})
        if len({json.dumps(o['value']) for o in s['options']}) != len(s['options']):
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.options')
    if kind == 'secret':
        if raw.get('default') not in (None, ''):
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.default')   # no secrets in manifests
        s['default'] = ''
    else:
        default = raw.get('default', _EMPTY[kind](s))
        try:
            s['default'] = check_value(s, default)
        except PluginError:
            raise PluginError('plugin_manifest_field', field=f'settings.{key}.default')
    return s


_EMPTY = {
    'string': lambda s: '', 'text': lambda s: '', 'boolean': lambda s: False, 'secret': lambda s: '',
    'number': lambda s: s.get('min', 0), 'integer': lambda s: int(s.get('min', 0)),
    'select': lambda s: s['options'][0]['value'],
}


def check_value(spec, value):
    """The setting value, checked against its specification; PluginError when it does not fit."""
    key, kind = spec['key'], spec['type']
    if kind in ('string', 'text', 'secret'):
        if not isinstance(value, str):
            raise PluginError('plugin_setting_type', key=key, type=kind)
        if len(value) > spec['max_length']:
            raise PluginError('plugin_setting_length', key=key, max=spec['max_length'])
        return value
    if kind == 'boolean':
        if not isinstance(value, bool):
            raise PluginError('plugin_setting_type', key=key, type=kind)
        return value
    if kind in ('number', 'integer'):
        if not _number(value) or (kind == 'integer' and int(value) != value):
            raise PluginError('plugin_setting_type', key=key, type=kind)
        if kind == 'integer':
            value = int(value)
        if value < spec.get('min', -math.inf) or value > spec.get('max', math.inf):
            raise PluginError('plugin_setting_range', key=key, min=spec.get('min', '-∞'), max=spec.get('max', '∞'))
        return value
    if kind == 'select':
        for o in spec['options']:
            if o['value'] == value and type(o['value']) is type(value):
                return value
        raise PluginError('plugin_setting_option', key=key)
    raise PluginError('plugin_setting_type', key=key, type=kind)


def read_manifest(folder):
    """The checked manifest of the plugin in `folder` (no plugin code is run). PluginError when it is invalid."""
    path = os.path.join(folder, MANIFEST)
    if not os.path.isfile(path):
        raise PluginError('plugin_manifest_missing', file=MANIFEST)
    try:
        with open(path, encoding='utf-8') as f:
            m = yaml.safe_load(f)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        raise PluginError('plugin_manifest_unreadable', reason=str(e).splitlines()[0][:200])
    if not isinstance(m, dict):
        raise PluginError('plugin_manifest_unreadable', reason='not a mapping')
    pid = m.get('id')
    if not isinstance(pid, str) or not ID_RE.match(pid):
        raise PluginError('plugin_manifest_field', field='id')
    if pid != os.path.basename(os.path.normpath(folder)):
        raise PluginError('plugin_id_mismatch', id=pid, folder=os.path.basename(os.path.normpath(folder)))
    api = m.get('api')
    if not isinstance(api, int) or isinstance(api, bool):
        raise PluginError('plugin_manifest_field', field='api')
    version = _optional_str(m, 'version')
    if not version:
        raise PluginError('plugin_manifest_field', field='version')
    out = {
        'id': pid, 'api': api, 'version': version,
        'name': _bilingual(m.get('name'), 'name', required=True),
        'description': _bilingual(m.get('description'), 'description'),
        'author': _optional_str(m, 'author'), 'license': _optional_str(m, 'license'),
        'homepage': _optional_str(m, 'homepage'), 'upstream': _optional_str(m, 'upstream'),
        'backend': None, 'frontend': None, 'settings': [], 'python': None,
    }
    for key in ('homepage', 'upstream'):
        if out[key] and not re.match(r'^https?://', out[key]):
            raise PluginError('plugin_manifest_field', field=key)
    backend = m.get('backend')
    if backend is not None:
        module = backend.get('module') if isinstance(backend, dict) else None
        if not isinstance(module, str) or not MODULE_RE.match(module):
            raise PluginError('plugin_manifest_field', field='backend.module')
        file = os.path.join(folder, module + '.py')
        package = os.path.join(folder, module, '__init__.py')
        if not os.path.isfile(file) and not os.path.isfile(package):
            raise PluginError('plugin_file_missing', path=module + '.py')
        out['backend'] = {'module': module, 'path': file if os.path.isfile(file) else package,
                          'package': not os.path.isfile(file)}
    frontend = m.get('frontend')
    if frontend is not None:
        if not isinstance(frontend, dict):
            raise PluginError('plugin_manifest_field', field='frontend')
        fdir = _inside(folder, frontend.get('dir', 'ui'), 'frontend.dir')
        fe = {'dir': fdir}
        for key, required in (('script', True), ('style', False)):
            rel = frontend.get(key)
            if rel is None and not required:
                continue
            full = _inside(fdir, rel, f'frontend.{key}')
            if not os.path.isfile(full):
                raise PluginError('plugin_file_missing', path=os.path.relpath(full, folder))
            fe[key] = os.path.relpath(full, fdir).replace(os.sep, '/')
        out['frontend'] = fe
    settings = m.get('settings') or []
    if not isinstance(settings, list):
        raise PluginError('plugin_manifest_field', field='settings')
    out['settings'] = [_setting(s, i) for i, s in enumerate(settings)]
    if len({s['key'] for s in out['settings']}) != len(out['settings']):
        raise PluginError('plugin_manifest_field', field='settings.key')
    python = m.get('python')
    if python is not None:
        reqs = python.get('requirements') if isinstance(python, dict) else None
        if (not isinstance(reqs, list) or not 1 <= len(reqs) <= MAX_REQUIREMENTS
                or not all(isinstance(r, str) and len(r) <= 200 and REQ_RE.match(r.strip()) for r in reqs)):
            raise PluginError('plugin_manifest_field', field='python.requirements')
        out['python'] = {'requirements': [r.strip() for r in reqs]}
    return out
