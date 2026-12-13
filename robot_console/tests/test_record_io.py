"""Slow disks must not block ROS; epochs, export and GLIM replacements stay ordered."""
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.record_io import replace_est_files
from robot_console.runs import RunRecorder
from test_runs import Log, pose


class EstimateReplacementTests(unittest.TestCase):
    def test_failed_write_keeps_the_canonical_estimate(self):
        def failed_trajectory():
            yield '1 2 0 0 0 0 0 1\n'
            raise OSError('disk is full')

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = '1 0 0 0 0 0 0 1\n'
            (root / 'est.tum').write_text(original)
            (root / 'run.json').write_text('{}')
            with self.assertRaisesRegex(OSError, 'disk is full'):
                replace_est_files(directory, failed_trajectory(), {'est_source': 'GLIM'})
            self.assertEqual((root / 'est.tum').read_text(), original)
            self.assertEqual((root / 'run.json').read_text(), '{}')
            self.assertFalse((root / 'est_online.tum').exists())
            self.assertFalse(list(root.glob('*.tmp')))


class BackgroundRecordingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.log = Log()
        self.rec = RunRecorder(str(self.root), self.log, background=True)

    def tearDown(self):
        self.rec.end()
        self.rec.shutdown()
        self.tmp.cleanup()

    def start(self):
        self.rec.begin({'frame': 'camera_init'})
        self.rec.est(0, pose(0))
        self.rec.gt(0, pose(0))
        self.rec.est(1, pose(1))
        return self.rec.run_id

    def test_stalled_disk_does_not_block_pose_recording_and_shutdown_drains(self):
        entered, resume, recorded = threading.Event(), threading.Event(), threading.Event()
        def stall():
            entered.set()
            resume.wait(3)
        self.rec._io.submit('', stall)
        self.assertTrue(entered.wait(2))
        def record():
            self.start()
            for i in range(2, 102):
                self.rec.est(i, pose(i))
            self.rec.end()
            recorded.set()
        producer = threading.Thread(target=record)
        producer.start()
        try:
            self.assertTrue(recorded.wait(1), 'recording waited for the stalled disk')
        finally:
            resume.set()
            producer.join(3)
        self.rec.shutdown()
        folders = list(self.root.glob('map_*'))
        self.assertEqual(len(folders), 1)
        self.assertEqual(len((folders[0] / 'est.tum').read_text().splitlines()), 102)
        self.assertIsNotNone(json.loads((folders[0] / 'run.json').read_text())['ended'])

    def test_current_run_map_link_reports_metadata_write_error(self):
        run = self.start()
        self.rec.flush()
        # A directory at the temporary metadata path makes just this write fail.
        (self.root / run / 'run.json.tmp').mkdir()
        result = self.rec.add_map('candidate', run)
        with self.assertRaises(IsADirectoryError):
            result.result(timeout=3)

        (self.root / run / 'run.json.tmp').rmdir()
        self.rec.add_map('candidate', run).result(timeout=3)
        self.rec.end()
        self.rec.add_map('candidate', run).result(timeout=3)
        self.assertEqual(json.loads((self.root / run / 'run.json').read_text())['maps'], ['candidate'])

    def test_cancelled_job_releases_backlog_and_writer_continues(self):
        io = self.rec._io
        io.max_bytes = 1
        entered, resume, called = threading.Event(), threading.Event(), threading.Event()

        def stall():
            entered.set()
            resume.wait(3)

        running = io.submit('', stall)
        try:
            self.assertTrue(entered.wait(2))
            self.assertFalse(running.cancel())
            pending = io.submit('', called.set, size=1)
            self.assertTrue(pending.cancel())
        finally:
            resume.set()
        io.submit('', lambda: None).result(timeout=3)
        self.assertFalse(called.is_set())
        self.assertEqual(io.submit('', lambda: 42, size=1).result(timeout=3), 42)
        self.assertFalse(self.log.warnings)

    def test_failed_current_replacement_does_not_publish_glim_metadata(self):
        run = self.start()
        self.rec.flush()
        folder = self.root / run
        online = (folder / 'est.tum').read_text()
        (folder / 'est.tum.tmp').mkdir()
        changed = self.rec.replace_est(run, ['optimized\n'], 'GLIM', {'glim_submaps': 3})
        with self.assertRaises(IsADirectoryError):
            changed.result(timeout=3)
        self.rec.end()
        self.rec.flush()
        info = json.loads((folder / 'run.json').read_text())
        self.assertEqual((folder / 'est.tum').read_text(), online)
        self.assertFalse((folder / 'est_online.tum').exists())
        self.assertNotIn('est_online', info['files'])
        self.assertNotIn('est_source', info)
        self.assertNotIn('glim_submaps', info)
        self.assertIn('recording_error', info)

    def test_queued_end_keeps_confirmed_replacement_only_on_its_own_run(self):
        run = self.start()
        resume = threading.Event()
        self.rec._io.submit('', resume.wait, 3)
        try:
            changed = self.rec.replace_est(run, ['optimized\n'], 'GLIM', {'glim_submaps': 3})
            linked = self.rec.add_map('candidate', run)
            self.rec.end()
            other = self.start()
        finally:
            resume.set()
        self.assertTrue(changed.result(timeout=3))
        linked.result(timeout=3)
        self.rec.flush()
        info = json.loads((self.root / run / 'run.json').read_text())
        self.assertTrue(info['ended'])
        self.assertEqual(info['est_source'], 'GLIM')
        self.assertEqual(info['glim_submaps'], 3)
        self.assertIn('est_online', info['files'])
        self.assertEqual(info['maps'], ['candidate'])
        self.assertNotIn('est_source', json.loads((self.root / other / 'run.json').read_text()))

    def test_export_captures_only_preceding_samples(self):
        run = self.start()
        self.rec.update(force=True, length=1)
        export = self.rec.export(str(self.root / 'snapshot'))
        self.rec.est(2, pose(2))
        export.result(timeout=3)
        self.rec.end()
        self.rec.flush()
        self.assertEqual(len((self.root / 'snapshot' / 'est.tum').read_text().splitlines()), 2)
        self.assertEqual(len((self.root / run / 'est.tum').read_text().splitlines()), 3)

    def test_reset_and_glim_replacement_do_not_mix_runs(self):
        first = self.start()
        self.rec.end()
        second = self.start()
        self.assertNotEqual(first, second)
        changed = self.rec.replace_est(second, ['5 8 0 0 0 0 0 1\n'], 'GLIM')
        self.assertTrue(changed.result(timeout=3))
        self.rec.est(3, pose(3))
        self.rec.end()
        self.rec.flush()
        self.assertEqual((self.root / second / 'est.tum').read_text(), '5 8 0 0 0 0 0 1\n')
        self.assertEqual(len((self.root / second / 'est_online.tum').read_text().splitlines()), 2)
        self.assertEqual(len((self.root / first / 'est.tum').read_text().splitlines()), 2)
        self.assertEqual(json.loads((self.root / second / 'run.json').read_text())['est_source'], 'GLIM')

    def test_backlog_limit_marks_incomplete_recording_and_refuses_export(self):
        self.rec._io.max_bytes = 1
        run = self.start()
        self.rec.update(force=True)
        export = self.rec.export(str(self.root / 'snapshot'))
        with self.assertRaises(OSError):
            export.result(timeout=3)
        self.rec.end()
        self.rec.flush()
        self.assertIn('recording_error', json.loads((self.root / run / 'run.json').read_text()))
        self.assertTrue(self.log.warnings)
