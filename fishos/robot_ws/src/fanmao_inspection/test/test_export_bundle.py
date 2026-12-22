import copy
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from PIL import Image
from fanmao_inspection.export_bundle import export, scrub
from fanmao_inspection.upload import PhotoStore


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = patch.dict(os.environ, FANMAO_DATA_DIR=str(self.root),
                              FANMAO_TASKS_FILE=str(self.root/'tasks.json'),
                              FANMAO_INCIDENTS_FILE=str(self.root/'incidents.json'))
        self.env.start()
        self.config = patch('fanmao_inspection.export_bundle.load_config', return_value=None)
        self.config.start()
        self.task = dict(id='task', name='<script>巡检</script>', status='failed', mapPath='/maps/地图.yaml',
                         startedAt=1000, endedAt=2000, elapsed=1, recoveries=1, distance=.3,
                         target=dict(x=1, y=2, yaw=0), message='部分站点失败',
                         stations=[dict(name='A', target=dict(x=1, y=2, yaw=0))], routeRepeat=2,
                         stationResults=[dict(cycle=1, index=1, name='=HYPERLINK("evil")', outcome='succeeded',
                                              elapsed=.2, endedAt=1500, message='已保存', photo=dict(id='task:1:1')),
                                         dict(cycle=2, index=1, name='A', outcome='skipped', elapsed=.1, endedAt=1800, message='跳过')])
        (self.root/'tasks.json').write_text(json.dumps([self.task]))
        self.store = PhotoStore()
        image = io.BytesIO()
        Image.new('RGB', (16, 12)).save(image, format='JPEG')
        self.photo = self.store.save('task:1:1', image.getvalue(), dict(taskId='task', cycle=1, index=1, capturedAt=1400, robotPose=dict(x=1, y=2, yaw=0)))

    def tearDown(self):
        self.config.stop()
        self.env.stop()
        self.tmp.cleanup()

    def report(self, **payload):
        return export(dict(method='report', taskId='task', destination=str(self.root/'report.zip'), **payload))

    def test_offline_report_photos_unicode_html_csv_and_hashes(self):
        before = (self.store.database.read_bytes(), (self.root/'tasks.json').read_bytes())
        result = self.report()
        self.assertEqual(result['warnings'], [])
        with ZipFile(result['path']) as archive:
            data = json.loads(archive.read('report.json'))
            self.assertEqual(data['task']['status'], 'failed')
            self.assertEqual(data['records'][0]['uploadStatus'], 'local_only')
            self.assertEqual(data['records'][0]['robotPose']['x'], 1)
            self.assertEqual(data['summary']['outcomes']['skipped'], 1)
            document = archive.read('report.html').decode()
            self.assertIn('&lt;script&gt;', document)
            self.assertNotIn('<script>', document)
            self.assertIn('photos/station-0001.jpg', document)
            rows = list(csv.reader(io.StringIO(archive.read('stations.csv').decode('utf-8-sig'))))
            self.assertTrue(rows[1][2].startswith("'="))
            for entry in json.loads(archive.read('manifest.json'))['files']:
                self.assertEqual(hashlib.sha256(archive.read(entry['path'])).hexdigest(), entry['sha256'])
        self.assertEqual(before, (self.store.database.read_bytes(), (self.root/'tasks.json').read_bytes()))

    def test_missing_photo_has_warning_and_no_success_claim(self):
        Path(self.photo['path']).unlink()
        result = self.report()
        self.assertEqual(len(result['warnings']), 1)
        with ZipFile(result['path']) as archive:
            data = json.loads(archive.read('report.json'))
            self.assertIsNone(data['records'][0]['photo'])
            self.assertEqual(data['task']['status'], 'failed')

    def test_reject_photo_redirect_symlink_and_foreign_task(self):
        for bad_path in ('/etc/passwd', self.photo['path']):
            with self.store.connect() as db:
                db.execute('UPDATE photos SET path=? WHERE id=?', (bad_path, 'task:1:1'))
            if bad_path == self.photo['path']:
                Path(bad_path).unlink()
                Path(bad_path).symlink_to('/etc/passwd')
            result = self.report()
            with ZipFile(result['path']) as archive:
                self.assertNotIn('photos/station-0001.jpg', archive.namelist())
            self.assertIn('路径无效', result['warnings'][0])
        task = copy.deepcopy(self.task)
        task['stationResults'][0]['photo']['id'] = 'foreign:1:1'
        self.assertIn('不匹配', self.report(task=task)['warnings'][0])

    def test_uploaded_status_uses_database_not_stale_task(self):
        with self.store.connect() as db:
            db.execute("UPDATE photos SET status='uploaded'")
        result = self.report()
        with ZipFile(result['path']) as archive:
            self.assertEqual(json.loads(archive.read('report.json'))['records'][0]['uploadStatus'], 'uploaded')

    def test_active_or_unknown_task_rejected_preserves_existing_file(self):
        destination = self.root/'report.zip'
        destination.write_bytes(b'existing')
        task = dict(self.task, status='running')
        with self.assertRaises(ValueError): self.report(task=task)
        with self.assertRaises(ValueError):
            export(dict(method='report', taskId='unknown', destination=str(destination)))
        self.assertEqual(destination.read_bytes(), b'existing')

    def test_corrupt_history_and_unknown_method(self):
        (self.root/'tasks.json').write_text('{}')
        with self.assertRaises(ValueError): self.report()
        with self.assertRaises(ValueError): export(dict(method='shell'))

    def test_single_point_without_photo_database(self):
        task = dict(self.task, stationResults=[], stations=[], status='succeeded')
        result = self.report(task=task)
        with ZipFile(result['path']) as archive:
            self.assertIn('单点导航任务', archive.read('report.html').decode())

    def test_diagnostics_offline_corrupt_incident_redaction_and_whitelist(self):
        (self.root/'incidents.json').write_text('broken')
        result = export(dict(method='diagnostic', destination=str(self.root/'diagnostic.zip'),
                             state={'connected': False, 'arbitrary': 'omit-me', 'logs': [{'time': 'now', 'message': 'token=private-value https://user:pass@example.org/a?access=abc Bearer xyz Basic dXNlcjpwYXNz'}]},
                             environment={'password': 'hidden', 'appVersion': '0.3.0'}))
        self.assertTrue(result['warnings'])
        with ZipFile(result['path']) as archive:
            all_text = '\n'.join(archive.read(n).decode() for n in archive.namelist())
            for secret in ('private-value', 'user:pass', 'access=abc', 'Bearer xyz', 'dXNlcjpwYXNz', 'hidden', 'omit-me'):
                self.assertNotIn(secret, all_text)
            self.assertFalse(json.loads(archive.read('state.json'))['connected'])
        self.assertEqual((self.root/'incidents.json').read_text(), 'broken')

    def test_diagnostics_keeps_historical_snapshot(self):
        (self.root/'incidents.json').write_text(json.dumps([{'id': 'failure', 'snapshot': {'nearest': .1}}]))
        result = export(dict(method='diagnostic', destination=str(self.root/'d.zip'), state={}))
        with ZipFile(result['path']) as archive:
            self.assertEqual(json.loads(archive.read('incidents.json'))[0]['snapshot']['nearest'], .1)

    def test_atomic_write_failure_preserves_destination_and_removes_temporary(self):
        path = self.root/'report.zip'
        path.write_bytes(b'existing')
        before = set(self.root.iterdir())
        with patch('fanmao_inspection.export_bundle.ZipFile.writestr', side_effect=OSError('disk full')):
            with self.assertRaises(OSError): self.report()
        self.assertEqual(path.read_bytes(), b'existing')
        self.assertEqual(set(self.root.iterdir()), before)

    def test_nonfinite_and_invalid_destination(self):
        self.assertIsNone(scrub(float('nan')))
        with self.assertRaises(ValueError):
            export(dict(method='diagnostic', destination=str(self.root/'d.txt'), state={}))


if __name__ == '__main__': unittest.main()
