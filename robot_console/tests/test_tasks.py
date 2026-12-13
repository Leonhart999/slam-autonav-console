"""Durable background jobs: deduplication, bounded work, recovery and HTTP projection/evaluation."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import socket
import subprocess
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import uvicorn

from fastapi import FastAPI, HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.tasks import Tasks, tasks_for
from robot_console.evaluation import EvalError, Evaluation, register_evaluation_routes
from robot_console.map_regrid import register_regrid_routes, run_worker


def worker_ready(marker):
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        if marker.exists() and marker.stat().st_size:
            return int(marker.read_text())
        time.sleep(.005)
    raise AssertionError('worker did not reach the barrier')


def finished(tasks, ident):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        job = tasks.get(ident)
        if job['state'] not in ('queued', 'running'):
            return job
        time.sleep(0.005)
    raise AssertionError('task did not finish')


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.tasks = Tasks(self.root / 'tasks')

    def tearDown(self):
        self.tasks.close(wait=True)
        self.tmp.cleanup()

    def test_result_and_input_survive_a_new_service_instance(self):
        def work(target, params, progress):
            progress('writing')
            return {'target': target, 'value': params['value']}
        self.tasks.register('evaluate', work)
        job = self.tasks.submit('evaluate', 'run-1', {'value': 12})
        result = finished(self.tasks, job['id'])
        recovered = Tasks(self.root / 'tasks')
        self.assertEqual(recovered.get(job['id']), result)
        self.assertEqual(result['input'], {'value': 12})
        self.assertEqual(result['result'], {'target': 'run-1', 'value': 12})
        self.assertEqual(recovered.list()[0]['result'], None)

    def test_concurrent_identical_submissions_share_one_job(self):
        release = threading.Event()
        calls = []
        def work(target, params, progress):
            calls.append(target)
            release.wait(5)
            return {'ok': True}
        self.tasks.register('regrid', work)
        try:
            with ThreadPoolExecutor(8) as pool:
                jobs = list(pool.map(lambda _: self.tasks.submit('regrid', 'map-a', {'res': .05}), range(8)))
            self.assertEqual(len({job['id'] for job in jobs}), 1)
        finally:
            release.set()
        self.assertEqual(finished(self.tasks, jobs[0]['id'])['state'], 'succeeded')
        self.assertEqual(calls, ['map-a'])

    def test_queue_limit_and_shared_resource_serialization(self):
        tasks = Tasks(self.root / 'bounded', workers=2, limit=2)
        release, entered = threading.Event(), threading.Event()
        calls = []
        def work(target, params, progress):
            calls.append(target)
            entered.set()
            release.wait(5)
            return {'target': target}
        tasks.register('evaluate', work, resource='evo')
        tasks.register('eval_export', work, resource='evo')
        try:
            first = tasks.submit('evaluate', 'a', {})
            self.assertTrue(entered.wait(2))
            second = tasks.submit('eval_export', 'b', {})
            self.assertEqual(tasks.get(second['id'])['state'], 'queued')
            with self.assertRaises(HTTPException) as caught:
                tasks.submit('evaluate', 'c', {})
            self.assertEqual(caught.exception.status_code, 409)
            self.assertEqual(calls, ['a'])
        finally:
            release.set()
            tasks.close(wait=True)
        self.assertEqual(finished(tasks, first['id'])['state'], 'succeeded')
        self.assertEqual(finished(tasks, second['id'])['state'], 'succeeded')

    def test_shutdown_interrupts_jobs_waiting_for_a_busy_resource(self):
        entered, release = threading.Event(), threading.Event()
        calls = []

        def work(target, *_):
            calls.append(target)
            entered.set()
            release.wait(5)
            return {'target': target}

        self.tasks.register('evaluate', work)
        first = self.tasks.submit('evaluate', 'first', {})
        try:
            self.assertTrue(entered.wait(2))
            second = self.tasks.submit('evaluate', 'second', {})
            self.tasks.close(interrupt=True)
            self.assertEqual(self.tasks.get(second['id'])['state'], 'interrupted')
        finally:
            release.set()
        self.tasks.close(wait=True, terminate=True)
        self.assertEqual(calls, ['first'])
        self.assertEqual(self.tasks.get(first['id'])['state'], 'interrupted')

    def test_worker_registered_after_interrupt_is_stopped(self):
        entered, release = threading.Event(), threading.Event()
        proc = object()

        def work(*_):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('test did not release worker')
            with self.tasks.track_process(proc):
                return {'ok': True}

        self.tasks.register('evaluate', work)
        with patch.object(self.tasks, '_terminate_procs') as terminate:
            job = self.tasks.submit('evaluate', 'run', {})
            try:
                self.assertTrue(entered.wait(2))
                self.assertEqual(self.tasks.interrupt_all(), [job['id']])
            finally:
                release.set()
            self.assertEqual(finished(self.tasks, job['id'])['state'], 'interrupted')
            terminate.assert_called_once_with((proc,))

    def test_abort_during_spawn_waits_for_real_evo_exit(self):
        service = Evaluation({'mapping': {'runs_dir': str(self.root)}}, None)
        service.python = sys.executable
        worker = self.root / 'slow.py'
        worker.write_text('import time\ntime.sleep(15)\n')
        started, register = threading.Event(), threading.Event()
        popen = subprocess.Popen
        procs = []

        def spawn(*args, **kwargs):
            proc = popen(*args, **kwargs)
            procs.append(proc)
            started.set()
            register.wait(5)
            return proc

        self.tasks.register('evaluate', lambda *_: service._worker({}, self.root, 10))
        with patch('robot_console.evaluation.WORKER', worker), patch('subprocess.Popen', side_effect=spawn):
            job = self.tasks.submit('evaluate', 'run', {})
            try:
                self.assertTrue(started.wait(2))
                self.tasks.interrupt_all()
                self.assertIsNone(procs[0].poll())
                self.assertEqual(self.tasks.get(job['id'])['state'], 'running')
            finally:
                register.set()
            self.assertEqual(finished(self.tasks, job['id'])['state'], 'interrupted')
            self.assertLess(procs[0].returncode, 0)
            self.assertFalse(self.tasks._procs)

    def test_regrid_timeout_reaps_the_real_worker(self):
        worker = self.root / 'slow.py'
        worker.write_text('import time\ntime.sleep(30)\n')
        started = []
        popen = subprocess.Popen

        def spawn(*args, **kwargs):
            proc = popen(*args, **kwargs)
            started.append(proc)
            return proc

        with patch('robot_console.map_regrid.WORKER', worker), patch('subprocess.Popen', side_effect=spawn):
            with self.assertRaisesRegex(RuntimeError, 'Projection took longer'):
                run_worker(sys.executable, 'unused', self.root, {}, timeout=.2)
        self.assertLess(started[0].returncode, 0)
        with self.assertRaises(ChildProcessError):
            os.waitpid(started[0].pid, os.WNOHANG)

    def test_failure_is_visible_and_retry_preserves_old_attempt(self):
        def work(target, params, progress):
            raise HTTPException(422, detail={'code': 'evaluation_failed', 'params': {'reason': 'bad trajectory'}})
        self.tasks.register('evaluate', work)
        first = self.tasks.submit('evaluate', 'bad-run', {})
        old = finished(self.tasks, first['id'])
        self.assertEqual(old['error']['params']['reason'], 'bad trajectory')
        self.tasks.register('evaluate', lambda *args: {'recovered': True})
        new = self.tasks.retry(first['id'])
        self.assertNotEqual(first['id'], new['id'])
        self.assertEqual(new['retry_of'], first['id'])
        self.assertEqual(finished(self.tasks, new['id'])['result'], {'recovered': True})
        self.assertEqual(self.tasks.get(first['id'])['state'], 'failed')

    def test_restart_marks_unfinished_work_interrupted_without_automatically_rerunning(self):
        folder = self.root / 'restart'
        folder.mkdir()
        ident = 'a' * 32
        record = {'id': ident, 'kind': 'evaluate', 'target': 'run-1', 'params': {'force': True},
                  'fingerprint': 'old', 'created': 1, 'updated': 1, 'finished': None,
                  'state': 'running', 'phase': 'evaluating', 'error': None, 'retry_of': None}
        (folder / f'{ident}.json').write_text(json.dumps(record))
        restarted = Tasks(folder)
        restarted.register('evaluate', lambda *args: {'ok': True})
        try:
            old = restarted.get(ident)
            self.assertEqual(old['state'], 'interrupted')
            self.assertEqual(old['error']['code'], 'task_interrupted')
            self.assertEqual(restarted._threads, [])
            new = restarted.retry(ident)
            self.assertEqual(finished(restarted, new['id'])['state'], 'succeeded')
        finally:
            restarted.close(wait=True)

    def test_missing_results_and_unknown_jobs_are_explicit_errors(self):
        self.tasks.register('evaluate', lambda *args: {'ok': True})
        job = self.tasks.submit('evaluate', 'a', {})
        finished(self.tasks, job['id'])
        (self.tasks.root / (job['id'] + '.result.json')).unlink()
        with self.assertRaises(HTTPException) as caught:
            self.tasks.get(job['id'])
        self.assertEqual(caught.exception.status_code, 410)
        with self.assertRaises(HTTPException):
            self.tasks.get('../outside')

    def test_succeeded_jobs_cannot_be_retried(self):
        self.tasks.register('evaluate', lambda *args: {'ok': True})
        job = self.tasks.submit('evaluate', 'a', {})
        finished(self.tasks, job['id'])
        with self.assertRaises(HTTPException) as caught:
            self.tasks.retry(job['id'])
        self.assertEqual(caught.exception.status_code, 409)

    def test_saved_projection_destination_survives_restart(self):
        self.tasks.register('regrid', lambda *args: {'token': 'b' * 32})
        job = self.tasks.submit('regrid', 'map-a', {})
        finished(self.tasks, job['id'])
        self.tasks.mark_saved_preview('b' * 32, 'map-new')
        recovered = Tasks(self.tasks.root)
        self.assertEqual(recovered.get(job['id'])['saved_map'], 'map-new')

    def test_corrupt_records_are_skipped_without_breaking_future_submissions(self):
        folder = self.root / 'corrupt'
        folder.mkdir()
        (folder / ('a' * 32 + '.json')).write_text(json.dumps({'id': 'a' * 32, 'state': 'queued'}))
        (folder / ('b' * 32 + '.json')).write_text('{broken')
        recovered = Tasks(folder)
        try:
            self.assertEqual(recovered.list(), [])
            recovered.register('evaluate', lambda *args: {'ok': True})
            job = recovered.submit('evaluate', 'run', {})
            self.assertEqual(finished(recovered, job['id'])['state'], 'succeeded')
        finally:
            recovered.close(wait=True)

    def test_worker_survives_failure_to_persist_an_error(self):
        self.tasks.register('evaluate', lambda *args: {'ok': True})
        original = self.tasks._write
        failures = []
        def write(job):
            if job['state'] in ('running', 'failed') and job['target'] == 'bad':
                failures.append(job['state'])
                raise OSError('disk unavailable')
            original(job)
        with patch.object(self.tasks, '_write', side_effect=write):
            bad = self.tasks.submit('evaluate', 'bad', {})
            self.assertEqual(finished(self.tasks, bad['id'])['state'], 'failed')
            good = self.tasks.submit('evaluate', 'good', {})
            self.assertEqual(finished(self.tasks, good['id'])['state'], 'succeeded')
        self.assertEqual(failures, ['running', 'failed'])

    def test_remove_and_clear_delete_finished_records_but_keep_active_work(self):
        release = threading.Event()
        self.tasks.register('evaluate', lambda target, *args: {'target': target})
        self.tasks.register('regrid', lambda *args: release.wait(5) and {'ok': True})
        done = [finished(self.tasks, self.tasks.submit('evaluate', t, {})['id']) for t in ('a', 'b', 'c')]
        try:
            busy = self.tasks.submit('regrid', 'map', {})
            deadline = time.monotonic() + 5
            while self.tasks.get(busy['id'])['state'] != 'running' and time.monotonic() < deadline:
                time.sleep(0.005)
            self.tasks.remove(done[0]['id'])
            self.assertFalse((self.tasks.root / (done[0]['id'] + '.json')).exists())
            self.assertFalse((self.tasks.root / (done[0]['id'] + '.result.json')).exists())
            with self.assertRaises(HTTPException) as caught:
                self.tasks.remove(busy['id'])
            self.assertEqual(caught.exception.status_code, 409)
            self.assertEqual(caught.exception.detail['code'], 'task_active')
            self.assertEqual(self.tasks.clear(), (2, 0))
            self.assertEqual([j['id'] for j in self.tasks.list()], [busy['id']])
            self.assertEqual(sorted(p.name for p in self.tasks.root.iterdir()), [busy['id'] + '.json'])
            with self.assertRaises(HTTPException) as caught:
                self.tasks.remove(done[1]['id'])
            self.assertEqual(caught.exception.status_code, 404)
        finally:
            release.set()
        self.assertEqual(finished(self.tasks, busy['id'])['state'], 'succeeded')
        self.assertEqual(Tasks(self.tasks.root).list()[0]['id'], busy['id'])

    def test_only_the_newest_finished_records_are_kept(self):
        tasks = Tasks(self.root / 'bounded', keep=2)
        tasks.register('evaluate', lambda target, *args: {'target': target})
        try:
            ids = [finished(tasks, tasks.submit('evaluate', str(i), {})['id'])['id'] for i in range(4)]
            deadline = time.monotonic() + 5
            while len(tasks.list()) > 2 and time.monotonic() < deadline:
                time.sleep(0.005)
            self.assertEqual({j['id'] for j in tasks.list()}, set(ids[2:]))
            self.assertEqual(len(list(tasks.root.glob('*.result.json'))), 2)
        finally:
            tasks.close(wait=True)
        self.assertEqual(len(Tasks(tasks.root, keep=1).list()), 1)
        self.assertEqual(len(list(tasks.root.glob('*.json'))), 2)  # one record + its result

    def test_startup_removes_crash_leftovers(self):
        folder = self.root / 'leftovers'
        folder.mkdir()
        (folder / ('c' * 32 + '.result.json')).write_text('{}')
        (folder / ('d' * 32 + '.tmp')).write_text('{')
        Tasks(folder)
        self.assertEqual(list(folder.iterdir()), [])


class TaskHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.cfg = {'mapping': {'runs_dir': str(root / 'runs')}, 'server': {'venv': '/unused'}}
        self.app = FastAPI()
        self.tasks = tasks_for(self.app, self.cfg)
        self.server = None

    def request(self, method, path, body=None):
        if self.server is None:
            sock = socket.socket()
            sock.bind(('127.0.0.1', 0))
            self.base = 'http://127.0.0.1:' + str(sock.getsockname()[1])
            self.server = uvicorn.Server(uvicorn.Config(self.app, log_level='error'))
            self.thread = threading.Thread(target=self.server.run, kwargs={'sockets': [sock]}, daemon=True)
            self.thread.start()
            for _ in range(100):
                if self.server.started:
                    break
                time.sleep(.01)
            self.assertTrue(self.server.started)
        data = json.dumps(body).encode() if body is not None else None
        try:
            response = urlopen(Request(self.base + path, data=data, method=method,
                                      headers={'Content-Type': 'application/json'}), timeout=5)
        except HTTPError as exc:
            response = exc
        with response:
            return self._response(response)

    @staticmethod
    def _response(response):
        raw = response.read().decode()
        return SimpleNamespace(status_code=response.status, text=raw, json=lambda: json.loads(raw))

    def tearDown(self):
        if self.server:
            self.server.should_exit = True
            self.thread.join(5)
            self.assertFalse(self.thread.is_alive())
        self.tasks.close(wait=True)
        self.tmp.cleanup()

    def test_evaluation_acknowledges_without_waiting_and_is_findable_after_refresh(self):
        run = Path(self.cfg['mapping']['runs_dir']) / 'run-1'
        run.mkdir(parents=True)
        (run / 'run.json').write_text('{}')
        evaluation = register_evaluation_routes(self.app, self.cfg, None)
        release, entered = threading.Event(), threading.Event()
        def evaluate(run_id, force=False, progress=lambda phase: None):
            progress('evaluating')
            entered.set()
            release.wait(5)
            return {'id': run_id, 'force': force}
        with patch.object(evaluation, 'evaluate', side_effect=evaluate):
            try:
                response = self.request('POST', '/api/evaluation/runs/run-1/evaluate?background=true&force=true')
                self.assertEqual(response.status_code, 200, response.text)
                ident = response.json()['id']
                self.assertTrue(entered.wait(2))
                listed = self.request('GET', '/api/tasks?kind=evaluate&target=run-1').json()['tasks']
                self.assertEqual(listed[0]['id'], ident)
                self.assertEqual(listed[0]['phase'], 'evaluating')
                # A page reload does not start another computation, even when force differs.
                duplicate = self.request('POST', '/api/evaluation/runs/run-1/evaluate?background=true').json()
                self.assertEqual(duplicate['id'], ident)
            finally:
                release.set()
            self.assertEqual(finished(self.tasks, ident)['result'], {'id': 'run-1', 'force': True})

    def test_projection_uses_same_registry_and_rejects_bad_parameters_before_submission(self):
        maps = Path(self.tmp.name) / 'maps'
        maps.mkdir()
        service = register_regrid_routes(self.app, SimpleNamespace(root=maps, _locate=lambda name: ('folder', maps)), self.cfg)
        with patch.object(service, 'preview', return_value={'token': 'b' * 32, 'parent': 'map-a'}) as worker:
            bad = self.request('POST', '/api/maps/map-a/regrid?background=true', {'res': -1})
            self.assertEqual(bad.status_code, 400)
            self.assertEqual(self.tasks.list(), [])
            response = self.request('POST', '/api/maps/map-a/regrid?background=true', {'res': .1})
            self.assertEqual(response.status_code, 200, response.text)
            ident = response.json()['id']
            self.assertEqual(finished(self.tasks, ident)['result']['parent'], 'map-a')
            self.assertEqual(self.request('GET', '/api/tasks').json()['tasks'][0]['kind'], 'regrid')
            self.assertEqual(worker.call_count, 1)

    def test_abort_stops_regrid_group_before_releasing_preview(self):
        root = Path(self.tmp.name)
        (root / 'map.pcd').touch()
        catalog = SimpleNamespace(root=root, _locate=lambda _: ('folder', root))
        service = register_regrid_routes(self.app, catalog, self.cfg)
        service.python = sys.executable
        worker = root / 'slow.py'
        # The leader exits on TERM, but its child ignores TERM and keeps stderr open.
        worker.write_text('''
import os, signal, time
from pathlib import Path
if os.fork() == 0:
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    Path(__file__).with_suffix('.ready').write_text(str(os.getpid()))
time.sleep(15)
''')
        with patch('robot_console.map_regrid.WORKER', worker):
            job = self.tasks.submit('regrid', 'map', {})
            try:
                child = worker_ready(worker.with_suffix('.ready'))
                with self.assertRaises(HTTPException) as busy:
                    service.preview('map', {})
                self.assertEqual(busy.exception.status_code, 409)
            finally:
                self.tasks.interrupt_all()
            self.assertEqual(finished(self.tasks, job['id'])['state'], 'interrupted')
        self.assertEqual(list(service.stage.iterdir()), [])
        self.assertFalse(service.lock.locked())
        self.assertFalse(self.tasks._procs)
        # An orphan zombie may briefly await reaping by PID 1.
        try:
            self.assertEqual(Path(f'/proc/{child}/stat').read_text().split()[2], 'Z')
        except FileNotFoundError:
            pass

    def test_evo_abort_leaves_cache_intact_and_does_not_start_gt(self):
        root = Path(self.tmp.name)
        run = Path(self.cfg['mapping']['runs_dir']) / 'run'
        run.mkdir(parents=True)
        (run / 'run.json').write_text('{"type": "playback", "gt_source": "bag"}')
        for name in ('est.tum', 'gt.tum', 'ref.tum'):
            (run / name).write_text('data')
        previous = run / 'eval_ref.json'
        previous.write_text('{}')
        service = register_evaluation_routes(self.app, self.cfg, None)
        service.python = sys.executable
        worker = root / 'evo.py'
        worker.write_text('''
import json, os, sys, time
from pathlib import Path
job = json.loads(Path(sys.argv[1]).read_text())
Path(job['out']).write_text(json.dumps(job))
Path(__file__).with_suffix('.ready').write_text(str(os.getpid()))
time.sleep(15)
''')
        with patch('robot_console.evaluation.WORKER', worker), patch.object(
                service, '_worker', wraps=service._worker) as calls:
            job = self.tasks.submit('evaluate', 'run', {'force': True})
            try:
                pid = worker_ready(worker.with_suffix('.ready'))
                self.assertTrue(service.lock.locked())
                self.assertEqual(os.getpgid(pid), pid)
            finally:
                self.tasks.close(interrupt=True)
            self.assertEqual(finished(self.tasks, job['id'])['state'], 'interrupted')
            self.assertEqual(calls.call_count, 1)
        with self.assertRaises(ChildProcessError):
            os.waitpid(pid, os.WNOHANG)
        self.assertEqual(previous.read_text(), '{}')
        self.assertFalse(list(run.glob('*error.json')))
        self.assertFalse(list(run.glob('.eval_job_*')))
        self.assertFalse(list(run.glob('.evo-*')))
        self.assertFalse(self.tasks._procs)

    def test_abort_between_worker_failure_and_cache_commit_allows_retry(self):
        run = Path(self.cfg['mapping']['runs_dir']) / 'run'
        run.mkdir(parents=True)
        (run / 'run.json').write_text('{}')
        (run / 'est.tum').write_text('estimate')
        (run / 'gt.tum').write_text('ground truth')
        service = register_evaluation_routes(self.app, self.cfg, None)
        entered, release = threading.Event(), threading.Event()

        def failure(*args):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('test did not release worker')
            raise EvalError('evaluation_failed', 500, reason='bad trajectory')

        with patch.object(service, '_worker', side_effect=failure) as worker:
            job = self.tasks.submit('evaluate', 'run', {})
            try:
                self.assertTrue(entered.wait(2))
                self.tasks.interrupt_all()
            finally:
                release.set()
            self.assertEqual(finished(self.tasks, job['id'])['state'], 'interrupted')
            self.assertFalse((run / 'eval_error.json').exists())
            retry = self.tasks.retry(job['id'])
            self.assertEqual(finished(self.tasks, retry['id'])['state'], 'failed')
            self.assertEqual(worker.call_count, 2)
            self.assertEqual(service._cached(run, 'eval_error.json')['reason'], 'bad trajectory')

    def test_delete_routes_return_the_remaining_list(self):
        self.tasks.register('evaluate', lambda target, *args: {'target': target})
        first, second = (finished(self.tasks, self.tasks.submit('evaluate', t, {})['id']) for t in ('a', 'b'))
        one = self.request('DELETE', f"/api/tasks/{first['id']}")
        self.assertEqual(one.status_code, 200, one.text)
        self.assertEqual([j['id'] for j in one.json()['tasks']], [second['id']])
        self.assertEqual(self.request('DELETE', f"/api/tasks/{first['id']}").status_code, 404)
        cleared = self.request('DELETE', '/api/tasks').json()
        self.assertEqual((cleared['removed'], cleared['failed'], cleared['tasks']), (1, 0, []))
