"""Mutual exclusion is enforced at the process boundary, for web and direct/batch starts alike."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.process_manager import ProcessManager, StackRunning


class ProcessExclusionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.procs = ProcessManager({n: {'cmd': ['sleep', '30']} for n in ('fastlio', 'glim', 'sim')},
                                    self.tmp.name, SimpleNamespace())
        self.procs.set_exclusive(['fastlio', 'glim', 'unknown'])

    def tearDown(self):
        self.procs.stop_all()
        self.tmp.cleanup()

    def test_simultaneous_starts_have_exactly_one_winner(self):
        barrier = threading.Barrier(2)
        def start(name):
            barrier.wait(timeout=5)
            try:
                return ('started', self.procs.start(name)['name'])
            except StackRunning as exc:
                return ('blocked', exc.name)
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(start, ['fastlio', 'glim']))
        winner = next(name for state, name in results if state == 'started')
        self.assertEqual(sorted(state for state, name in results), ['blocked', 'started'])
        self.assertEqual(next(name for state, name in results if state == 'blocked'), winner)
        self.assertEqual(sum(s['state'] == 'running' for s in self.procs.status()), 1)

    def test_conflict_is_checked_before_start_hooks(self):
        self.procs.start('fastlio')
        called = []
        self.procs.on_start('glim', lambda *a: called.append(True))
        with self.assertRaises(StackRunning) as caught:
            self.procs.start('glim')
        self.assertEqual(caught.exception.name, 'fastlio')
        self.assertEqual(called, [])

    def test_other_slam_waits_until_stop_hook_finishes(self):
        entered, release = threading.Event(), threading.Event()
        def stopped(stack):
            entered.set()
            if not release.wait(timeout=5):
                raise RuntimeError('test did not release stop hook')
        self.procs.on_stopped('fastlio', stopped)
        self.procs.start('fastlio')
        with ThreadPoolExecutor(1) as pool:
            stopping = pool.submit(self.procs.stop, 'fastlio')
            try:
                self.assertTrue(entered.wait(timeout=5))
                self.assertEqual(self.procs.get('fastlio').state(), 'stopping')
                with self.assertRaises(StackRunning):
                    self.procs.start('glim')
            finally:
                release.set()
                stopping.result(timeout=5)
        self.assertEqual(self.procs.start('glim')['state'], 'running')

    def test_shutdown_waits_for_an_existing_stop_hook(self):
        entered, release, waiting = threading.Event(), threading.Event(), threading.Event()

        def stopped(stack):
            entered.set()
            if not release.wait(timeout=5):
                raise RuntimeError('test did not release stop hook')

        self.procs.on_stopped('fastlio', stopped)
        self.procs.start('fastlio')
        self.procs.request_stop('fastlio')
        self.assertTrue(entered.wait(5))
        done = self.procs.get('fastlio').stop_future
        result = done.result

        def wait_for_stop(timeout):
            waiting.set()
            return result(timeout=timeout)

        with patch.object(done, 'result', side_effect=wait_for_stop), ThreadPoolExecutor(1) as pool:
            shutdown = pool.submit(self.procs.stop_all)
            try:
                self.assertTrue(waiting.wait(5))
                self.assertFalse(shutdown.done())
            finally:
                release.set()
            shutdown.result(timeout=5)
        self.assertEqual(result()['state'], 'exited')

    def test_surviving_children_keep_ownership_until_the_group_exits(self):
        s = self.procs.get('fastlio')
        self.procs.start('fastlio')
        s.proc.terminate()
        s.proc.wait(timeout=5)
        after, warnings = [], []
        self.procs._node.get_logger = lambda: SimpleNamespace(warn=warnings.append)
        self.procs.on_stopped('fastlio', lambda stack: after.append(stack.name))
        state = Path(self.procs._state_path)
        with patch('robot_console.process_manager._group_alive', return_value=True) as alive, \
                patch('robot_console.process_manager.os.getpgid', side_effect=ProcessLookupError), \
                patch('robot_console.process_manager._signal_group', return_value=[]) as signals:
            info = self.procs.stop('fastlio')
            self.assertEqual(signals.call_args.args[0], s.proc.pid)
            self.assertEqual(info['state'], 'running')
            self.assertEqual(info['messages'][-1]['code'], 'not_exited')
            self.assertTrue(warnings)
            self.assertEqual(after, [])
            self.assertEqual(json.loads(state.read_text())['fastlio']['pgid'], s.proc.pid)
            with self.assertRaises(StackRunning):
                self.procs.start('glim')

            def finish(pgid, finished, *args):
                self.assertFalse(finished())
                alive.return_value = False
                self.assertTrue(finished())
                return []
            signals.side_effect = finish
            self.assertEqual(self.procs.stop('fastlio')['state'], 'exited')
            self.assertEqual(after, ['fastlio'])
            self.assertEqual(json.loads(state.read_text()), {})
        self.assertEqual(self.procs.start('glim')['state'], 'running')

    def test_unconfirmed_orphan_cleanup_keeps_record_and_exclusion(self):
        self.procs._node.get_logger = lambda: SimpleNamespace(warn=lambda *args: None)
        state = Path(self.procs._state_path)
        record = {'fastlio': {'pgid': 99999999, 'cmd': ['sleep', '30']}}
        state.write_text(json.dumps(record))
        with patch('robot_console.process_manager._group_alive', return_value=True), \
                patch('robot_console.process_manager._is_our_group', return_value=True), \
                patch('robot_console.process_manager._signal_group', return_value=[]):
            self.assertEqual(self.procs.cleanup_orphans(), [])
            self.assertEqual(json.loads(state.read_text()), record)
            with self.assertRaises(StackRunning):
                self.procs.start('glim')

    def test_unrelated_stack_can_run_together(self):
        self.procs.start('fastlio')
        self.assertEqual(self.procs.start('sim')['state'], 'running')

    def test_failed_spawn_does_not_occupy_the_group(self):
        with patch('robot_console.process_manager.subprocess.Popen', side_effect=OSError('spawn failed')):
            with self.assertRaises(OSError):
                self.procs.start('fastlio')
        self.assertEqual(self.procs.start('glim')['state'], 'running')
