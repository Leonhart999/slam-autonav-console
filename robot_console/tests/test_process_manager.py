"""process_manager.py: a console stop records duration, the signal stage it ended at and the exit code.

Pure Python, starts only `sleep` / `bash` child processes.
"""
from concurrent.futures import TimeoutError
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.process_manager import ProcessManager

LOG = SimpleNamespace(warn=lambda *a: None, info=lambda *a: None)


class StopRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='console-procs-test-')
        stacks = {
            'sleeper': {'cmd': ['sleep', '30']},
            # bash itself exits on SIGINT only after its foreground child; the child (sleep) gets SIGINT too
            'shell': {'cmd': ['bash', '-c', 'sleep 30']},
        }
        self.procs = ProcessManager(stacks, self.tmp.name, SimpleNamespace(get_logger=lambda: LOG))

    def tearDown(self):
        self.procs.stop_all()
        self.tmp.cleanup()

    def test_failed_before_stop_still_signals_and_reaps(self):
        s = self.procs.get('sleeper')
        s.before_stop = {'service': '/save'}
        self.procs._node.call_trigger = Mock(side_effect=RuntimeError('service down'))
        self.procs.start('sleeper')
        info = self.procs.stop('sleeper')
        self.assertEqual(info['state'], 'exited')
        self.assertIsNotNone(s.proc.poll())
        self.assertEqual(info['last_stop']['stage'], 'sigint')
        self.assertEqual(info['messages'], [{'code': 'service_failed', 'params': {
            'service': '/save', 'text': 'service down'}}])

    def test_reused_leader_pid_is_not_ours(self):
        self.procs.start('sleeper')
        s = self.procs.get('sleeper')
        s.proc.terminate()
        s.proc.wait(timeout=5)
        with patch('robot_console.process_manager._group_alive', return_value=True), \
                patch('robot_console.process_manager.os.getpgid', return_value=s.proc.pid), \
                patch('robot_console.process_manager._signal_group') as signal_group:
            self.assertEqual(self.procs.stop('sleeper')['state'], 'exited')
            signal_group.assert_not_called()
            # Even a later leaderless group must not revive a retired generation.
            with patch('robot_console.process_manager.os.getpgid', side_effect=ProcessLookupError):
                self.assertEqual(s.state(), 'exited')

    def test_shutdown_joins_ui_request_with_glim_budget_and_warns_on_timeout(self):
        entered, release = threading.Event(), threading.Event()
        def trigger(*args):
            entered.set()
            self.assertTrue(release.wait(5))
            return {'code': 'service_ok', 'params': {}}
        s = self.procs.get('sleeper')
        s.stop_timeout = 90
        s.before_stop = {'service': '/save'}
        self.procs._node.call_trigger = Mock(side_effect=trigger)
        self.procs.start('sleeper')
        try:
            self.assertEqual(self.procs.request_stop('sleeper')['state'], 'stopping')
            self.assertTrue(entered.wait(5))
            done = s.stop_future
            self.assertEqual(self.procs.request_stop('sleeper')['state'], 'stopping')
            self.assertIs(s.stop_future, done)
            with patch.object(done, 'result', side_effect=TimeoutError) as wait, \
                    patch.object(LOG, 'warn') as warn:
                self.procs.stop_all()
                self.assertGreater(wait.call_args.kwargs['timeout'], 90)
                self.assertIn('timed out', warn.call_args.args[0])
                self.assertEqual(json.loads(Path(self.procs._state_path).read_text())['sleeper']['pgid'], s.proc.pid)
                self.assertEqual(s.state(), 'stopping')
        finally:
            release.set()
        self.assertEqual(done.result(5)['state'], 'exited')
        self.procs._node.call_trigger.assert_called_once()
        self.assertEqual(json.loads(Path(self.procs._state_path).read_text()), {})
        generation = s.generation
        self.procs.start('sleeper')
        info = self.procs.request_stop('sleeper', expected_generation=generation)
        self.assertEqual(info['state'], 'running')
        self.assertIsNone(s.stop_future)

    def test_sigint_stop_is_recorded(self):
        self.procs.start('sleeper')
        info = self.procs.get('sleeper').info()
        self.assertIsNone(info['last_stop'])
        time.sleep(0.2)
        info = self.procs.stop('sleeper')
        self.assertEqual(info['state'], 'exited')
        ls = info['last_stop']
        self.assertEqual(ls['stage'], 'sigint')
        self.assertEqual(ls['exit_code'], -2)
        self.assertLess(ls['duration'], 5)
        self.assertEqual(info['messages'], [])

    def test_restart_clears_the_record(self):
        self.procs.start('shell')
        time.sleep(0.2)
        self.assertEqual(self.procs.stop('shell')['last_stop']['stage'], 'sigint')
        self.procs.start('shell')
        self.assertIsNone(self.procs.get('shell').info()['last_stop'])

    def test_status_lists_last_stop_for_every_stack(self):
        self.assertTrue(all('last_stop' in s for s in self.procs.status()))

    def test_log_tail_reads_only_the_end_of_a_large_log(self):
        path = Path(self.tmp.name) / 'large.log'
        path.write_bytes(b'old log line\n' * 100000 + '末尾一\n末尾二\n未结束'.encode())
        self.procs.get('sleeper').log_path = str(path)
        reads = []
        real_open = open
        class Reader:
            def __enter__(self):
                self.file = real_open(path, 'rb')
                return self
            def __exit__(self, *args):
                self.file.close()
            def seek(self, *args):
                return self.file.seek(*args)
            def read(self, size):
                data = self.file.read(size)
                reads.append(len(data))
                return data
        with patch('robot_console.process_manager.open', return_value=Reader()):
            self.assertEqual(self.procs.log_tail('sleeper', 3), '末尾一\n末尾二\n未结束')
        self.assertLess(sum(reads), 32768)

    def test_log_tail_handles_empty_short_and_terminated_logs(self):
        path = Path(self.tmp.name) / 'small.log'
        self.procs.get('sleeper').log_path = str(path)
        for raw, expected in [(b'', ''), (b'one', 'one'), (b'one\ntwo\n', 'two\n')]:
            path.write_bytes(raw)
            self.assertEqual(self.procs.log_tail('sleeper', 1), expected)


if __name__ == '__main__':
    unittest.main()
