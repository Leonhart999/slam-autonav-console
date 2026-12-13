"""插件接口 v1：日志、运行期包快照、服务访问和子进程调用。"""
import asyncio
import os
import shutil
import signal
import sys
import tempfile

from fastapi import APIRouter, HTTPException

from .plugin_api import ApiCallError, ConsoleApi
from .plugin_common import PluginError
from .plugin_manifest import PLUGIN_API, SUPPORTED_APIS, read_manifest
from .plugin_market import origin


# ---------------- plugin context ----------------

def emit(logger, level, msg):
    """Log through the console's ROS logger (stderr without one). rclpy remembers the severity of each call site
    and raises when one site logs with another severity, so every severity has its own line here."""
    try:
        if logger is None:
            print(msg, file=sys.stderr)
        elif level == 'info':
            logger.info(msg)
        elif level == 'warn':
            logger.warn(msg)
        else:
            logger.error(msg)
    except Exception:  # noqa: BLE001  logging must never break the console
        print(msg, file=sys.stderr)


class PluginLog:
    def __init__(self, pid, logger):
        self._prefix = f'[plugin {pid}] '
        self._logger = logger

    def _emit(self, level, msg):
        emit(self._logger, level, self._prefix + str(msg))

    def info(self, msg):
        self._emit('info', msg)

    def warn(self, msg):
        self._emit('warn', msg)

    warning = warn

    def error(self, msg):
        self._emit('error', msg)


class PluginContext:
    """Everything a plugin backend may use (plugin interface v1). See docs/plugins.md."""

    api_version = PLUGIN_API

    def __init__(self, manager, record):
        self.id = record.id
        self.dir = record.dir
        self._runtime = None
        self.router = APIRouter()
        self.log = PluginLog(record.id, manager.logger)
        self.api = ConsoleApi(lambda: manager.app)
        self._manager = manager
        self._record = record
        self._data_dir = os.path.join(manager.data_dir, record.id)
        self._shutdown = []
        self._jobs = None

    def _pin_package(self):
        # 市场可在运行中替换安装目录。后端、延迟导入、页面和脚本必须使用同一份包。
        if not origin(self.dir):
            return
        self._runtime = tempfile.TemporaryDirectory(prefix='console-plugin-', ignore_cleanup_errors=True)
        folder = os.path.join(self._runtime.name, self.id)
        shutil.copytree(self.dir, folder, symlinks=True, ignore=shutil.ignore_patterns('__pycache__'))
        manifest = read_manifest(folder)
        if manifest['api'] not in SUPPORTED_APIS or manifest['version'] != self._record.manifest['version']:
            raise PluginError('plugin_load_failed', reason='package changed during startup')
        self.dir = folder
        self._record.manifest = manifest

    @property
    def data_dir(self):
        os.makedirs(self._data_dir, exist_ok=True)
        return self._data_dir

    def settings(self):
        """Current values (defaults filled in, secrets included). Read again on every call: changes made on the
        Plugins page apply without a restart."""
        return self._manager.values(self.id, secrets=True)

    def error(self, status, code, **params):
        """An HTTPException whose code the plugin's own language pack translates (errors.<code>)."""
        return HTTPException(status, detail={'code': f'plugin.{self.id}.{code}', 'params': params})

    ApiCallError = ApiCallError       # what ctx.api raises, so plugins need not import console modules

    @staticmethod
    def console_error(status, code, **params):
        """An HTTPException with one of the console's own error codes (translated by the console), e.g. to pass
        on the {code, params} of a failed ctx.api call."""
        return HTTPException(status, detail={'code': code, 'params': params})

    _core_error = console_error

    def on_shutdown(self, fn):
        self._shutdown.append(fn)

    # -- Python packages of the manifest (python.requirements) --

    def _requirements(self):
        python = (self._record.manifest or {}).get('python')
        return python['requirements'] if python else None

    @property
    def python(self):
        """Interpreter of the plugin's own venv when it is installed and up to date, else None. A plugin without
        python.requirements gets the console's interpreter."""
        reqs = self._requirements()
        if reqs is None:
            return sys.executable
        return self._manager.envs.ready_python(self.id, reqs)

    def python_status(self):
        """{state: missing|installing|ready|outdated|failed, requirements, packages, error, ...}, or None when
        the manifest lists no packages."""
        reqs = self._requirements()
        return None if reqs is None else self._manager.envs.status(self.id, reqs)

    async def run_python(self, args, input_data=None, timeout=60, cwd=None):
        """Run the plugin's Python (its venv) with args, e.g. [script path, ...], without blocking the console.
        Returns (exit code, stdout, stderr). Raises HTTPException 409 when the environment is not ready."""
        python = self.python
        if python is None:
            raise self._core_error(409, 'plugin_python_missing', id=self.id)
        proc = await asyncio.create_subprocess_exec(
            python, '-E', '-s', *[str(a) for a in args], cwd=cwd or self.data_dir,
            stdin=asyncio.subprocess.PIPE if input_data is not None else asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), start_new_session=True)
        data = input_data.encode() if isinstance(input_data, str) else input_data
        try:
            out, err = await asyncio.wait_for(proc.communicate(data), timeout)
        except asyncio.TimeoutError:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            await proc.wait()
            raise self._core_error(504, 'plugin_job_failed', reason=f'took longer than {timeout} s')
        return proc.returncode, out.decode('utf-8', 'replace'), err.decode('utf-8', 'replace')

    @property
    def jobs(self):
        """Background jobs of this plugin (PluginJobs). Every plugin with a backend also gets the routes
        GET /jobs, GET /jobs/{id}, POST /jobs/{id}/cancel, DELETE /jobs/{id}, GET /jobs/{id}/log and
        GET /jobs/{id}/files/{name} under /api/ext/<id>/ (mounted after setup(), so its own routes win)."""
        if self._jobs is None:
            self._jobs = self._manager.create_jobs(self)
        return self._jobs
