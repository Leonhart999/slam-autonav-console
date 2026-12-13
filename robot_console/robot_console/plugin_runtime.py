"""插件发现、装载、运行状态和关闭协调。"""
import importlib.util
import os
import sys
import threading
import traceback

from .display_paths import shown
from .bundled import BUNDLED_PLUGIN_IDS
from .plugin_common import PluginError
from .plugin_context import PluginContext, emit
from .plugin_envs import PythonEnvs
from .plugin_manifest import PLUGIN_API, SUPPORTED_APIS, read_manifest
from .plugin_market import origin
from .plugin_state import StateFile

NO_PLUGINS_ENV = 'ROBOT_CONSOLE_NO_PLUGINS'
MODULE_PREFIX = 'robot_console_ext'


# ---------------- manager ----------------

class PluginRecord:
    def __init__(self, pid, folder):
        self.id = pid
        self.dir = folder
        self.manifest = None
        self.issue = None          # PluginError of the manifest (invalid / duplicate / incompatible)
        self.active = False        # loaded at this console start (backend set up, frontend served)
        self.load_error = None     # PluginError when loading at this start failed
        self.context = None
        self.disk_version = None   # of an active plugin: the version now on disk when it differs (updated)


class PluginRuntime:
    def __init__(self, cfg, logger, *, create_jobs):
        self.create_jobs = create_jobs
        pc = cfg.get('plugins') or {}
        self.cfg = cfg
        self.dirs = list(pc.get('dirs') or [])
        shipped_dir = pc.get('shipped_dir')
        self.shipped_dir = os.path.normpath(shipped_dir) if shipped_dir else None
        self.data_dir = pc.get('data_dir') or os.path.join(cfg['paths']['data_root'], 'plugin_data')
        self.state = StateFile(pc.get('state_file') or os.path.join(cfg['paths']['data_root'], 'plugin_state.json'))
        self.envs = PythonEnvs(pc.get('envs_dir') or os.path.join(cfg['paths']['data_root'], 'plugin_envs'),
                               pip=pc.get('pip') or {}, python=pc.get('python') or None)
        self.logger = logger
        self.disabled_by_env = os.environ.get(NO_PLUGINS_ENV, '') not in ('', '0')
        self.app = None
        self.lock = threading.RLock()
        self.records = {}
        if self.dirs:
            try:
                os.makedirs(self.dirs[0], exist_ok=True)     # so "Open folder" works before the first plugin
            except OSError:
                pass
        self.scan()

    # -- discovery (reads manifests only) --

    def discoverable(self, base, pid):
        return os.path.normpath(base) != self.shipped_dir or pid in BUNDLED_PLUGIN_IDS

    def scan(self):
        with self.lock:
            old = self.records
            records = {}
            for base in self.dirs:
                is_shipped = bool(self.shipped_dir) and os.path.normpath(base) == self.shipped_dir
                try:
                    names = sorted(os.listdir(base))
                except OSError:
                    continue
                for name in names:
                    folder = os.path.join(base, name)
                    if name.startswith(('.', '_')) or not self.discoverable(base, name) or not os.path.isdir(folder):
                        continue
                    prev = next((r for r in old.values() if r.dir == folder), None)
                    if prev is not None and prev.active:
                        rec = prev           # loaded code stays as it was until the restart
                        key = rec.id
                        try:                 # replaced on disk (market update): applies at the next start
                            version = read_manifest(folder)['version']
                        except PluginError:
                            version = None
                        rec.disk_version = version if version != rec.manifest['version'] else None
                    else:
                        rec = PluginRecord(name, folder)
                        try:
                            rec.manifest = read_manifest(folder)
                            if rec.manifest['api'] not in SUPPORTED_APIS:
                                rec.issue = PluginError('plugin_api_unsupported', api=rec.manifest['api'],
                                                        supported=', '.join(map(str, SUPPORTED_APIS)))
                        except PluginError as e:
                            rec.issue = e
                        if prev is not None:
                            rec.load_error = prev.load_error
                        key = rec.manifest['id'] if rec.manifest else name
                    if key in records:
                        # A user/market install in an earlier dir shadows the bundled copy instead of
                        # showing a duplicate-plugin error card. If the bundled copy is still loaded from
                        # startup, keep the active record until restart and mark its pending version.
                        if is_shipped:
                            if rec.active and records[key].manifest is not None:
                                rec.disk_version = records[key].manifest['version']
                                records[key] = rec
                            continue
                        dup = PluginRecord(name, folder)
                        dup.manifest = rec.manifest
                        dup.issue = PluginError('plugin_duplicate', id=key, other=records[key].dir)
                        records[f'{key}@{folder}'] = dup
                        continue
                    records[key] = rec
            # Plugins loaded at start stay listed even if their folder was removed meanwhile
            for pid, rec in old.items():
                if rec.active and pid not in records:
                    records[pid] = rec
                elif rec.active and pid in records and records[pid] is not rec and not os.path.isdir(rec.dir):
                    # Active market override was uninstalled while a bundled copy exists: keep the loaded
                    # instance listed until restart and show the bundled version as pending.
                    rec.disk_version = records[pid].manifest['version'] if records[pid].manifest else ''
                    records[pid] = rec
            self.records = records
        return self.list()

    def usable(self, rec):
        return rec.manifest is not None and rec.issue is None

    # -- loading at start --

    def load(self, app):
        """Import and set up every enabled plugin. Called once while the app is built, before the routes
        of the plugins are mounted."""
        self.app = app
        if self.disabled_by_env:
            self._log('warn', f'{NO_PLUGINS_ENV} is set: no plugin is loaded')
            return
        for rec in list(self.records.values()):
            if not self.usable(rec) or not self.state.enabled(rec.id):
                continue
            ctx = None
            rec.load_error = None
            try:
                ctx = PluginContext(self, rec)
                ctx._pin_package()
                backend = rec.manifest['backend']
                if backend:
                    module = self._import(rec, backend)
                    setup = getattr(module, 'setup', None)
                    if not callable(setup):
                        raise PluginError('plugin_no_setup', module=backend['module'])
                    setup(ctx)
                    ctx.jobs.mount(ctx.router)  # the plugin's own routes take priority
                self._mount(app, ctx)
            except PluginError as e:
                rec.load_error = e
            except (Exception, SystemExit) as e:  # noqa: BLE001  a plugin must never stop the console
                rec.load_error = PluginError('plugin_load_failed', reason=f'{type(e).__name__}: {e}'[:300])
                self._log('error', f'plugin {rec.id} failed to load:\n{traceback.format_exc()}')
            if rec.load_error is not None:
                self._log('error', f'plugin {rec.id} not loaded: {rec.load_error.code} {rec.load_error.params}')
                if ctx is not None:
                    self._close_context(ctx)
                name = f'{MODULE_PREFIX}.{rec.id}'
                for key in list(sys.modules):
                    if key == name or key.startswith(name + '.'):
                        sys.modules.pop(key, None)
                continue
            rec.active = True
            rec.context = ctx
            self._log('info', f'plugin {rec.id} {rec.manifest["version"]} loaded')

    @staticmethod
    def _mount(app, ctx):
        # FastAPI appends routes and lifecycle handlers incrementally during app construction.
        router = app.router
        lists = (router.routes, router.on_startup, router.on_shutdown)
        lengths = [len(items) for items in lists]
        lifespan = router.lifespan_context
        try:
            app.include_router(ctx.router, prefix=f'/api/ext/{ctx.id}')
        except (Exception, SystemExit):
            for items, length in zip(lists, lengths):
                del items[length:]
            router.lifespan_context = lifespan
            raise

    def _import(self, rec, backend):
        if MODULE_PREFIX not in sys.modules:
            pkg = importlib.util.module_from_spec(importlib.util.spec_from_loader(MODULE_PREFIX, loader=None))
            pkg.__path__ = []
            sys.modules[MODULE_PREFIX] = pkg
        name = f'{MODULE_PREFIX}.{rec.id}'
        kwargs = {'submodule_search_locations': [os.path.dirname(backend['path'])]} if backend['package'] else {}
        spec = importlib.util.spec_from_file_location(name, backend['path'], **kwargs)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    def cancel_jobs(self):
        """Cancel active jobs across all loaded plugins without shutting the plugins down."""
        cancelled = []
        for rec in self.records.values():
            if rec.context is not None and rec.context._jobs is not None:
                try:
                    cancelled.extend(rec.context._jobs.cancel_all())
                except Exception as e:  # noqa: BLE001
                    self._log('warn', f'plugin {rec.id} jobs could not be cancelled: {e}')
        return cancelled

    def _close_context(self, ctx):
        for fn in reversed(ctx._shutdown):
            try:
                fn()
            except (Exception, SystemExit) as e:  # noqa: BLE001
                self._log('warn', f'plugin {ctx.id} shutdown hook failed: {e}')
        if ctx._jobs is not None:
            try:
                ctx._jobs.close()
            except (Exception, SystemExit) as e:  # noqa: BLE001
                self._log('warn', f'plugin {ctx.id} jobs did not stop: {e}')

        if ctx._runtime is not None:
            ctx._runtime.cleanup()

    def shutdown(self):
        for rec in self.records.values():
            if rec.context is not None:
                self._close_context(rec.context)

    def _log(self, level, msg):
        emit(self.logger, level, msg if self.logger is not None else f'[robot_console] {msg}')

    # -- queries and changes from the page --

    def get(self, pid):
        rec = self.records.get(pid)
        if rec is None:
            raise PluginError('plugin_not_found', status=404, id=pid)
        return rec

    def status_of(self, rec):
        if rec.issue is not None:
            return {'plugin_duplicate': 'duplicate', 'plugin_api_unsupported': 'incompatible'}.get(
                rec.issue.code, 'invalid')
        if rec.active:
            return 'active'
        if rec.load_error is not None and self.state.enabled(rec.id):
            return 'failed'
        return 'disabled'

    def info(self, rec):
        m = rec.manifest
        enabled = self.state.enabled(rec.id) if self.usable(rec) else False
        state = self.status_of(rec)
        issue = rec.issue or (rec.load_error if state == 'failed' else None)
        fe = m['frontend'] if m and rec.active else None
        return {
            'id': rec.id, 'dir': shown(rec.dir), 'path': rec.dir, 'state': state, 'enabled': enabled,
            # the switch differs from what runs now: the change applies at the next start (a plugin that failed
            # at this start is not a pending change; a restart only retries it)
            'restart_needed': not self.disabled_by_env and (
                (enabled and not rec.active and rec.load_error is None) or (not enabled and rec.active)
                or (rec.active and (rec.disk_version is not None or not os.path.isdir(rec.dir)))),
            # version on disk of a loaded plugin that was updated or removed since the start ('' = removed)
            'pending_version': (rec.disk_version if rec.disk_version is not None else ('' if rec.active and not os.path.isdir(rec.dir) else None)),
            # how the folder got there: 'market' / 'file' (plugin market, .market.json), None (put by hand/shipped)
            'origin': origin(rec.dir),
            'issue': {'code': issue.code, 'params': issue.params} if issue else None,
            'manifest': None if m is None else {
                k: m.get(k, '') for k in ('api', 'version', 'name', 'description', 'author', 'license', 'homepage',
                                          'upstream')},
            'has_backend': bool(m and m['backend']), 'has_frontend': bool(m and m['frontend']),
            'frontend': None if fe is None else {
                'script': f'/ext/{rec.id}/{fe["script"]}',
                'style': f'/ext/{rec.id}/{fe["style"]}' if fe.get('style') else None},
            'settings': [{k: v for k, v in s.items() if not (s['type'] == 'secret' and k == 'default')}
                         for s in (m['settings'] if m else [])],
            'python': self.envs.status(rec.id, m['python']['requirements']) if m and m.get('python') else None,
        }

    def python_of(self, pid):
        rec = self.get(pid)
        if rec.manifest is None or not rec.manifest.get('python') or rec.issue is not None:
            raise PluginError('plugin_python_none', status=409, id=pid)
        return rec

    def install_python(self, pid):
        """Install (or rebuild) the plugin's venv in the background; the page polls GET /api/plugins."""
        with self.lock:
            rec = self.python_of(pid)
            self.envs.install(pid, rec.manifest['python']['requirements'])
            return self.info(rec)

    def remove_python(self, pid):
        with self.lock:
            rec = self.python_of(pid)
            self.envs.remove(pid)
            return self.info(rec)

    def list(self):
        with self.lock:
            records = sorted(self.records.values(), key=lambda r: (r.issue is not None, r.id))
            return {'api_version': PLUGIN_API, 'dirs': [shown(d) for d in self.dirs], 'paths': self.dirs,
                    'disabled_by_env': self.disabled_by_env,
                    'plugins': [self.info(r) for r in records]}

    def set_enabled(self, pid, enabled):
        with self.lock:
            rec = self.get(pid)
            if enabled and not self.usable(rec):
                raise PluginError('plugin_unusable', status=409, id=pid)
            self.state.update(pid, enabled=bool(enabled))
            return self.info(rec)

    def values(self, pid, secrets=False):
        return self.state.values(pid, self.get(pid).manifest, secrets=secrets)

    def settings_view(self, pid):
        return self.state.settings_view(pid, self.get(pid).manifest)

    def save_settings(self, pid, values, clear=()):
        # 与扫描、市场更新及卸载互斥，校验和写入必须使用同一版清单。
        with self.lock:
            return self.state.save_settings(pid, self.get(pid).manifest, values, clear)

    def asset(self, pid, path):
        """File of an active plugin's frontend folder, or None."""
        rec = self.records.get(pid)
        if rec is None or not rec.active or not rec.manifest['frontend']:
            return None
        base = os.path.realpath(rec.manifest['frontend']['dir'])
        full = os.path.realpath(os.path.join(base, path))
        if not full.startswith(base + os.sep) or not os.path.isfile(full):
            return None
        return full
