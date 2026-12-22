import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from fanmao_inspection.upload import PhotoStore
from fanmao_inspection.photo_browser import request


class PhotoBrowserTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, FANMAO_DATA_DIR=self.tmp.name)
        self.env.start()
        self.config = patch('fanmao_inspection.photo_browser.load_config', return_value=None)
        self.config.start()
        self.store = PhotoStore()
        image = io.BytesIO()
        Image.new('RGB', (16, 12)).save(image, format='JPEG')
        self.photo = self.store.save('task:1:1', image.getvalue(), dict(taskId='task', station=dict(name='站点一'), cycle=1, index=1, capturedAt=1000))

    def tearDown(self):
        self.config.stop()
        self.env.stop()
        self.tmp.cleanup()

    def test_task_isolation_and_current_upload_status(self):
        self.store.save('task-other:1:1', b'', dict(taskId='task-other'))
        with self.store.connect() as db:
            db.execute("UPDATE photos SET status='uploaded' WHERE id='task:1:1'")
        result = request(dict(method='task', taskId='task'))
        self.assertEqual(result['uploadMode'], 'local_only')
        self.assertEqual(len(result['photos']), 1)
        self.assertEqual(result['photos'][0]['uploadStatus'], 'uploaded')

    def test_read_and_reveal_saved_jpeg(self):
        self.assertTrue(request(dict(method='read', id='task:1:1')).startswith('data:image/jpeg;base64,'))
        self.assertEqual(request(dict(method='reveal', id='task:1:1')), self.photo['path'])

    def test_missing_file(self):
        Path(self.photo['path']).unlink()
        with self.assertRaisesRegex(ValueError, '丢失'):
            request(dict(method='read', id='task:1:1'))

    def test_reject_redirected_path(self):
        with self.store.connect() as db:
            db.execute("UPDATE photos SET path='/etc/passwd' WHERE id='task:1:1'")
        with self.assertRaisesRegex(ValueError, '路径无效'):
            request(dict(method='read', id='task:1:1'))

    def test_reject_symlink_outside_store(self):
        path = Path(self.photo['path'])
        path.unlink()
        path.symlink_to('/etc/passwd')
        with self.assertRaisesRegex(ValueError, '路径无效'):
            request(dict(method='reveal', id='task:1:1'))

    def test_invalid_image(self):
        Path(self.photo['path']).write_bytes(b'not a jpeg')
        with self.assertRaises(Exception):
            request(dict(method='read', id='task:1:1'))

    def test_no_record_and_invalid_input(self):
        for payload in [dict(method='read', id='missing'), dict(method='task', taskId=''), dict(method='other')]:
            with self.assertRaises(ValueError):
                request(payload)
