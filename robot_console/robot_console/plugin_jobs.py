"""每个插件的后台任务队列、进程管理与历史记录。"""
import collections
import copy
import json
import math
import os
import re
import shutil
import signal
import subprocess
import threading
import time
import uuid

from .plugin_common import _inside


# ---------------- background jobs of plugins ----------------

JOB_ID_RE = re.compile(r'^[0-9a-f]{32}$')
JOB_ACTIVE = ('queued', 'running')
_OMITTED = object()


class PluginJobs:
    """Background jobs of one plugin: each job runs a worker script of the plugin in its Python environment, one
    job at a time, in its own process group (cancel kills it).

    Files: <data_dir>/jobs/<job id>/ with job.json (the record), input.json (what the worker reads), log.txt, and
    whatever the worker writes there; result.json when it succeeded, error.json ({code, params}) when it failed
    with a coded error. Worker protocol: `python -E -s <script> <job dir>`, cwd = job dir; stdout lines that are
    JSON objects with "progress" (0..1) and/or "phase" update the job, every other line goes to log.txt.
    Records survive restarts: a job that was queued or running when the console stopped becomes interrupted."""

    KEEP = 50
    LOG_LINES = 400

    def __init__(self, ctx):
        self._ctx = ctx
        self.root = os.path.join(ctx._data_dir, 'jobs')
        self.lock = threading.RLock()
        self.jobs = {}
        self._result_cache = {}
        self.queue = collections.deque()
        self.wake = threading.Condition(self.lock)
        self.thread = None
        self.proc = None
        self.closed = False
        if os.path.isdir(self.root):
            for jid in os.listdir(self.root):
                job = self._read(jid)
                if job is None:
                    continue
                if job['state'] in JOB_ACTIVE:
                    job.update(state='interrupted', finished=job.get('finished') or time.time(),
                               error={'code': 'plugin_job_interrupted', 'params': {}})
                    self._write(job)
                self.jobs[jid] = job
            self._prune()

    def _dir(self, jid):
        return os.path.join(self.root, jid)

    def _read(self, jid):
        if not JOB_ID_RE.fullmatch(jid):
            return None
        try:
            with open(os.path.join(self._dir(jid), 'job.json'), encoding='utf-8') as f:
                job = json.load(f)
            if not isinstance(job, dict) or job.get('id') != jid:
                return None
            if job.get('state') not in (*JOB_ACTIVE, 'succeeded', 'failed', 'cancelled', 'interrupted'):
                return None
            # Older records may only have the completion timestamp; both list() and _prune() sort jobs.
            job.setdefault('created', job.get('finished'))
            job.setdefault('kind', '')
            if job['created'] is None or not isinstance(job['kind'], str):
                return None
            for key in ('created', 'started', 'finished', 'progress'):
                value = job.get(key)
                if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                    return None
            return job
        except (OSError, ValueError, OverflowError, RecursionError):
            return None

    def _write(self, job):
        path = os.path.join(self._dir(job['id']), 'job.json')
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(job, f, ensure_ascii=False)
        os.replace(tmp, path)

    def _update(self, job, **fields):
        with self.lock:
            # 已执行的操作无法随磁盘写入失败回滚。保留真实状态，并在下一次成功时解除告警。
            previous_error = job.pop('persistence_error', None)
            job.update(fields)
            try:
                self._write(job)
            except OSError as exc:
                job['persistence_error'] = str(exc)
                if not previous_error:
                    self._ctx.log.warn(f'plugin job {job["id"]} state not persisted: {exc}')

    RESULT_IN_LIST = 65536     # bytes: results up to this size are part of the job list too

    def view(self, job, result=False):
        out = {k: v for k, v in job.items() if k not in ('script', 'cancel')}
        if result and job['state'] == 'succeeded':
            jid = job['id']
            if result == 'small':
                with self.lock:
                    if jid in self._result_cache:
                        cached = self._result_cache[jid]
                        if cached is not _OMITTED:
                            out['result'] = copy.deepcopy(cached)
                        return out
            path = os.path.join(self._dir(jid), 'result.json')
            try:
                if result == 'small' and os.path.getsize(path) > self.RESULT_IN_LIST:
                    with self.lock:
                        self._result_cache[jid] = _OMITTED
                    return out
                with open(path, encoding='utf-8') as f:
                    val = json.load(f)
                if result == 'small':
                    with self.lock:
                        self._result_cache[jid] = val
                    out['result'] = copy.deepcopy(val)
                else:
                    out['result'] = val
            except (OSError, ValueError):
                out['result'] = None
        return out

    def submit(self, kind, params, title='', target='', script='worker.py'):
        """Queue a job; returns its record. Raises HTTPException 409 when the plugin's Python environment is not
        ready. params must be JSON-serialisable; the worker finds them in input.json."""
        python = self._ctx.python
        if python is None:
            raise self._ctx._core_error(409, 'plugin_python_missing', id=self._ctx.id)
        full = _inside(self._ctx.dir, script, 'script')
        if not os.path.isfile(full):
            raise self._ctx._core_error(500, 'plugin_job_failed', reason=f'worker script {script} is missing')
        with self.lock:
            if self.closed:
                raise self._ctx._core_error(503, 'plugin_job_failed', reason='the console is stopping')
            jid = uuid.uuid4().hex
            os.makedirs(self._dir(jid))
            job = {'id': jid, 'kind': str(kind), 'title': str(title), 'target': str(target), 'state': 'queued',
                   'phase': '', 'progress': 0.0, 'created': time.time(), 'started': None, 'finished': None,
                   'error': None, 'params': params, 'script': script}
            with open(os.path.join(self._dir(jid), 'input.json'), 'w', encoding='utf-8') as f:
                json.dump({'id': jid, 'kind': job['kind'], 'target': job['target'], 'params': params,
                           'plugin_dir': self._ctx.dir, 'data_dir': self._ctx.data_dir, 'job_dir': self._dir(jid)},
                          f, ensure_ascii=False, indent=2)
            self._write(job)
            self.jobs[jid] = job
            self.queue.append(jid)
            if self.thread is None or not self.thread.is_alive():
                self.thread = threading.Thread(target=self._loop, daemon=True, name=f'plugin-jobs-{self._ctx.id}')
                self.thread.start()
            self.wake.notify_all()
            return self.view(job)

    def _loop(self):
        while True:
            with self.lock:
                while not self.queue and not self.closed:
                    self.wake.wait()
                if self.closed:
                    return
                job = self.jobs.get(self.queue.popleft())
                if job is None or job['state'] != 'queued':
                    continue
            try:
                self._run(job)
            except Exception as e:  # noqa: BLE001  keep the loop alive
                self._update(job, state='failed', finished=time.time(),
                             error={'code': 'plugin_job_failed', 'params': {'reason': f'{type(e).__name__}: {e}'}})
            with self.lock:
                self._prune()

    def _run(self, job):
        with self.lock:
            if job['state'] != 'queued':
                return
            if self.closed or job.get('cancel'):
                self._update(job, state='cancelled', finished=time.time(), error=None)
                return
            self._update(job, state='running', started=time.time(), phase='')
        jdir = self._dir(job['id'])
        python = self._ctx.python
        if python is None:
            with self.lock:
                if job.get('cancel'):
                    self._update(job, state='cancelled', finished=time.time(), error=None)
                else:
                    self._update(job, state='failed', finished=time.time(),
                                 error={'code': 'plugin_python_missing', 'params': {'id': self._ctx.id}})
            return
        script = os.path.join(self._ctx.dir, job['script'])
        tail = collections.deque(maxlen=self.LOG_LINES)
        env = dict(os.environ, PYTHONUNBUFFERED='1', PYTHONDONTWRITEBYTECODE='1')
        with open(os.path.join(jdir, 'log.txt'), 'w', encoding='utf-8') as log:
            proc = subprocess.Popen([python, '-E', '-s', script, jdir], cwd=jdir, env=env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                                    errors='replace', start_new_session=True)
            with self.lock:
                self.proc = proc
                cancelled = bool(job.get('cancel'))
            if cancelled:
                # cancel() or close() came while the process did not exist yet (proc was still None), so nothing
                # was killed then; without this the worker would run to the end before the job is marked cancelled
                self._kill(proc)
            last = 0.0
            for line in proc.stdout:
                msg = None
                if line.startswith('{'):
                    try:
                        msg = json.loads(line)
                    except ValueError:
                        msg = None
                if isinstance(msg, dict) and ('progress' in msg or 'phase' in msg):
                    fields = {}
                    p = msg.get('progress')
                    if isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p):
                        fields['progress'] = round(min(max(float(p), 0.0), 1.0), 4)
                    if isinstance(msg.get('phase'), str):
                        fields['phase'] = msg['phase'][:80]
                    if isinstance(msg.get('detail'), dict):
                        fields['detail'] = msg['detail']
                    now = time.monotonic()
                    with self.lock:
                        if fields.get('phase', job['phase']) != job['phase'] or now - last > 0.5:
                            last = now
                            self._update(job, **fields)
                        else:
                            job.update(fields)
                    continue
                tail.append(line)
                log.write(line)
                log.flush()
            code = proc.wait()
        with self.lock:
            self.proc = None
            if job.get('cancel'):
                self._update(job, state='cancelled', finished=time.time(), error=None)
            elif code == 0 and os.path.isfile(os.path.join(jdir, 'result.json')):
                self._update(job, state='succeeded', progress=1.0, finished=time.time())
            else:
                error = None
                try:
                    with open(os.path.join(jdir, 'error.json'), encoding='utf-8') as f:
                        error = json.load(f)
                except (OSError, ValueError):
                    pass
                if not (isinstance(error, dict) and isinstance(error.get('code'), str)):
                    lines = [s.strip() for s in tail if s.strip()]
                    error = {'code': 'plugin_job_failed',
                             'params': {'reason': (lines[-1] if lines else f'exit code {code}')[:400]}}
                else:
                    error = {'code': error['code'], 'params': error.get('params') if isinstance(error.get('params'), dict)
                             else {}}
                self._update(job, state='failed', finished=time.time(), error=error)

    def _prune(self):
        done = sorted((j for j in self.jobs.values() if j['state'] not in JOB_ACTIVE),
                      key=lambda j: j.get('finished') or j['created'], reverse=True)
        for job in done[self.KEEP:]:
            shutil.rmtree(self._dir(job['id']), ignore_errors=True)
            self.jobs.pop(job['id'], None)
            self._result_cache.pop(job['id'], None)

    def get(self, jid):
        with self.lock:
            job = self.jobs.get(jid)
            if job is None:
                raise self._ctx._core_error(404, 'plugin_job_not_found', id=jid)
            return job

    def list(self, kind=None):
        with self.lock:
            jobs = [j for j in self.jobs.values() if kind is None or j['kind'] == kind]
            return [self.view(j, result='small') for j in sorted(jobs, key=lambda j: j['created'], reverse=True)]

    def dir_of(self, jid):
        """Folder of a job (its outputs), for the plugin's own routes."""
        return self._dir(self.get(jid)['id'])

    def cancel(self, jid):
        with self.lock:
            job = self.get(jid)
            if job['state'] == 'queued':
                self._update(job, state='cancelled', finished=time.time())
                return self.view(job)
            if job['state'] != 'running':
                return self.view(job)
            job['cancel'] = True
            proc = self.proc
        if proc is not None:
            self._kill(proc)
        return self.view(job)

    @staticmethod
    def _kill(proc):
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            return
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    def remove(self, jid):
        with self.lock:
            job = self.get(jid)
            if job['state'] in JOB_ACTIVE:
                raise self._ctx._core_error(409, 'plugin_job_active', id=jid)
            shutil.rmtree(self._dir(jid), ignore_errors=True)
            self.jobs.pop(jid, None)
            self._result_cache.pop(jid, None)

    def file(self, jid, name):
        """A file the job wrote (inside its folder), or None."""
        base = os.path.realpath(self.dir_of(jid))
        full = os.path.realpath(os.path.join(base, name))
        if not full.startswith(base + os.sep) or not os.path.isfile(full):
            return None
        return full

    def cancel_all(self):
        """Cancel all queued/running plugin jobs without closing the worker loop."""
        cancelled = []
        with self.lock:
            for job in self.jobs.values():
                if job['state'] == 'queued':
                    self._update(job, state='cancelled', finished=time.time(), error=None)
                    cancelled.append(job['id'])
                elif job['state'] == 'running':
                    job['cancel'] = True
                    cancelled.append(job['id'])
            proc = self.proc
        if proc is not None:
            threading.Thread(target=self._kill, args=(proc,), daemon=True).start()
        return cancelled

    def close(self):
        with self.lock:
            self.closed = True
            proc = self.proc
            for job in self.jobs.values():
                if job['state'] in JOB_ACTIVE:
                    job['cancel'] = True
            self.wake.notify_all()
            thread = self.thread
        if proc is not None:
            self._kill(proc)
        if thread is not None and thread is not threading.current_thread():
            thread.join(10)

    def log(self, jid):
        path = os.path.join(self.dir_of(jid), 'log.txt')
        try:
            with open(path, 'rb') as f:
                f.seek(0, os.SEEK_END)
                f.seek(max(0, f.tell() - 65536))
                return {'text': f.read().decode('utf-8', 'replace')}
        except OSError:
            return {'text': ''}

    def mount(self, router):
        # 保留插件接口；路由注册由 HTTP 层负责。
        from .plugin_routes import register_job_routes
        register_job_routes(router, self, self._ctx)
