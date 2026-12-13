"""插件独立 Python 环境的安装、状态与移除。"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time

from .display_paths import shown
from .plugin_common import PluginError


# ---------------- Python environments of plugins ----------------

def requirements_digest(reqs):
    return hashlib.sha256('\n'.join(reqs).encode()).hexdigest()[:16]


def base_python():
    """The interpreter behind the console's own venv (e.g. /usr/bin/python3.10), so the plugin venvs do not
    depend on the console venv."""
    if sys.prefix != sys.base_prefix:
        candidate = os.path.join(sys.base_prefix, 'bin', f'python{sys.version_info[0]}.{sys.version_info[1]}')
        if os.path.isfile(candidate):
            return candidate
    return sys.executable


def clean_env():
    """Environment for venv/pip: without the console's PYTHONPATH (ROS packages), which would make pip treat
    packages as installed that the venv does not have."""
    return {k: v for k, v in os.environ.items()
            if k not in ('PYTHONPATH', 'PYTHONHOME', 'PYTHONSTARTUP', 'VIRTUAL_ENV', 'PYTHONUSERBASE')}


class PythonEnvs:
    """One venv per plugin (envs_dir/<id>) holding the packages of its manifest's python.requirements.

    Installing runs `python -m venv` and `pip install` in a background thread, one plugin at a time; no plugin
    code runs. The record of the last install is envs_dir/<id>.json (state ready/failed, the requirements it was
    built for, pip freeze), pip's output envs_dir/<id>.log. An env built for other requirements (the plugin was
    updated) is 'outdated' and not used until it is reinstalled. A failed install leaves no env behind."""

    TIMEOUT = 1800        # s, the whole install
    LOG_TAIL = 65536      # bytes of pip output returned to the page

    def __init__(self, root, pip=None, python=None):
        self.root = root
        self.pip = pip or {}
        self.python = python or base_python()
        self.lock = threading.Lock()
        self.installing = {}                     # id -> start time
        self.threads = []

    def env_dir(self, pid):
        return os.path.join(self.root, pid)

    def python_of(self, pid):
        return os.path.join(self.env_dir(pid), 'bin', 'python')

    def _record(self, pid):
        try:
            with open(os.path.join(self.root, pid + '.json'), encoding='utf-8') as f:
                record = json.load(f)
            return record if isinstance(record, dict) else None
        except (OSError, ValueError):
            return None

    def status(self, pid, reqs):
        out = {'requirements': list(reqs), 'env': shown(self.env_dir(pid)), 'state': 'missing', 'error': None,
               'finished': None, 'packages': [], 'python': None}
        with self.lock:
            if pid in self.installing:
                return {**out, 'state': 'installing', 'started': self.installing[pid]}
        record = self._record(pid)
        if record is None:
            return out
        out.update(finished=record.get('finished'), error=record.get('error'))
        if record.get('state') == 'failed':
            return {**out, 'state': 'failed'}
        if record.get('state') != 'ready' or not os.path.isfile(self.python_of(pid)):
            return out
        out.update(packages=list(record.get('packages') or []), python=record.get('python'))
        out['state'] = 'ready' if record.get('digest') == requirements_digest(reqs) else 'outdated'
        return out

    def ready_python(self, pid, reqs):
        return self.python_of(pid) if self.status(pid, reqs)['state'] == 'ready' else None

    def install(self, pid, reqs):
        with self.lock:
            if self.installing:
                raise PluginError('plugin_python_busy', status=409, id=next(iter(self.installing)))
            self.installing[pid] = time.time()
        thread = threading.Thread(target=self._install, args=(pid, list(reqs)), daemon=True,
                                  name=f'plugin-env-{pid}')
        self.threads = [t for t in self.threads if t.is_alive()] + [thread]
        thread.start()

    def _pip_options(self):
        opts = []
        for key, flag in (('index_url', '--index-url'), ('extra_index_url', '--extra-index-url'),
                          ('proxy', '--proxy'), ('timeout', '--timeout'), ('retries', '--retries')):
            value = self.pip.get(key)
            if value not in (None, ''):
                opts += [flag, str(value)]
        return opts

    def _install(self, pid, reqs):
        env = self.env_dir(pid)
        log_path = os.path.join(self.root, pid + '.log')
        record = {'state': 'failed', 'requirements': reqs, 'digest': requirements_digest(reqs),
                  'started': time.time(), 'error': None}
        deadline = time.monotonic() + self.TIMEOUT
        try:
            os.makedirs(self.root, exist_ok=True)
            with open(log_path, 'w', encoding='utf-8') as log:
                def run(cmd):
                    log.write('$ ' + ' '.join(cmd) + '\n')
                    log.flush()
                    left = deadline - time.monotonic()
                    if left <= 0:
                        raise RuntimeError(f'install took longer than {self.TIMEOUT} s')
                    p = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                       cwd=self.root, timeout=left, env=clean_env())
                    log.flush()
                    if p.returncode:
                        raise RuntimeError(f'{os.path.basename(cmd[0])} {cmd[1]} {cmd[2]} exited with code '
                                           f'{p.returncode}')

                shutil.rmtree(env, ignore_errors=True)
                run([self.python, '-m', 'venv', env])
                req_file = os.path.join(env, 'requirements.txt')
                with open(req_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(reqs) + '\n')
                python = self.python_of(pid)
                run([python, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-input', '--prefer-binary',
                     *self._pip_options(), '-r', req_file])
                freeze = subprocess.run([python, '-m', 'pip', 'freeze', '--all', '--disable-pip-version-check'],
                                        capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL,
                                        env=clean_env())
                version = subprocess.run([python, '-c', 'import platform; print(platform.python_version())'],
                                         capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
                                         env=clean_env())
                record.update(state='ready', packages=freeze.stdout.split(), python=version.stdout.strip())
                log.write('\nInstalled.\n')
        except Exception as e:  # noqa: BLE001  reported on the page
            reason = str(e) if isinstance(e, RuntimeError) else f'{type(e).__name__}: {e}'
            # pip's own last ERROR line says more than its exit code
            errors = [line.strip() for line in self.log(pid).splitlines() if line.startswith('ERROR:')]
            record['error'] = (f'{reason}. {errors[-1]}' if errors else reason)[:600]
            shutil.rmtree(env, ignore_errors=True)
        finally:
            record['finished'] = time.time()
            try:
                os.makedirs(self.root, exist_ok=True)
                tmp = os.path.join(self.root, pid + '.json.tmp')
                with open(tmp, 'w', encoding='utf-8') as f:
                    json.dump(record, f, ensure_ascii=False, indent=2)
                os.replace(tmp, os.path.join(self.root, pid + '.json'))
            except OSError:
                pass
            with self.lock:
                self.installing.pop(pid, None)

    def log(self, pid):
        try:
            with open(os.path.join(self.root, pid + '.log'), 'rb') as f:
                f.seek(0, os.SEEK_END)
                size = f.tell()
                f.seek(max(0, size - self.LOG_TAIL))
                return f.read().decode('utf-8', 'replace')
        except OSError:
            return ''

    def remove(self, pid):
        with self.lock:
            if pid in self.installing:
                raise PluginError('plugin_python_busy', status=409, id=pid)
        shutil.rmtree(self.env_dir(pid), ignore_errors=True)
        for suffix in ('.json', '.log'):
            try:
                os.remove(os.path.join(self.root, pid + suffix))
            except OSError:
                pass

    def wait(self, timeout=None):
        """Wait for running installs (tests)."""
        for t in list(self.threads):
            t.join(timeout)
