from concurrent.futures import Future
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import patch

from fanmao_inspection.upload import PhotoStore, UploadWorker
from fanmao_inspection.route import RouteExecution


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.received.append((self.headers['Idempotency-Key'], body))
        self.send_response(self.server.code); self.end_headers()


class UploadTests(TestCase):
    def test_persistence_idempotency_retry_and_success(self):
        with tempfile.TemporaryDirectory() as directory:
            store = PhotoStore(directory)
            first = store.save('task:1:1', b'\xff\xd8test\xff\xd9', {'station': 'A'})
            self.assertEqual(store.save('task:1:1', b'duplicate', {}), first)
            self.assertEqual(Path(first['path']).read_bytes(), b'\xff\xd8test\xff\xd9')
            store = PhotoStore(directory)  # Simulated process restart.
            self.assertEqual(len(store.records()), 1)
            server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
            server.received, server.code = [], 503
            thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
            try:
                config = dict(endpoint=f'http://127.0.0.1:{server.server_port}/photos', allow_http=True)
                with patch.object(UploadWorker, 'run'):
                    worker = UploadWorker(store, config); worker.thread.join()
                worker.once()
                record = store.records()[0]
                self.assertEqual((record['uploadStatus'], record['attempts']), ('pending', 1))
                self.assertFalse(worker.once())
                with store.connect() as db: db.execute('UPDATE photos SET next_at=0')
                server.code = 201
                worker.once()
                self.assertEqual(store.records()[0]['uploadStatus'], 'uploaded')
                self.assertEqual([r[0] for r in server.received], ['task:1:1']*2)
                self.assertEqual(server.received[-1][1]['metadata'], {'station': 'A'})
                worker.close()
            finally:
                server.shutdown(); server.server_close(); thread.join()

    def test_invalid_upload_config_keeps_local_capture_available(self):
        from fanmao_inspection.photos import PhotoActions
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', FANMAO_DATA_DIR=directory), patch('fanmao_inspection.photos.load_config', side_effect=ValueError('bad config')):
            actions = PhotoActions()
            try:
                self.assertIn('仅保存在本地', actions.upload_error)
                self.assertIsNone(actions.upload.thread)
            finally:
                actions.close()

    def test_no_config_never_uploads_and_http_requires_explicit_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            store = PhotoStore(directory)
            worker = UploadWorker(store)
            self.assertIsNone(worker.thread)
            with self.assertRaises(ValueError): UploadWorker(store, {'endpoint': 'http://example.invalid'})
            worker.close()


class PhotoRouteTests(TestCase):
    def test_photo_waits_for_stationary_feedback_and_can_fail_without_advancing(self):
        route = RouteExecution()
        route.route_goals = [dict(capture=True, name='A')]
        route.route_index = route.route_cycle = 0
        route.photo_wait_started = route.route_dwell_until = 0
        route.task = {'id': 'task', 'stationResults': [{}]}
        route.pose = {'x': 0., 'y': 0., 'yaw': 0.}
        future, cancelled = Future(), threading.Event()
        calls, blocked = [], []
        route.node = NS(pose={'linear': .02, 'angular': 0.}, config={'cameraIp': '192.168.1.8'}, address_discovery={},
                        inspection=NS(submit=lambda *a: calls.append(a) or (future, cancelled)))
        route.block_route = blocked.append
        route.log_history = lambda: None
        self.assertFalse(route.complete_station_photo(1))
        self.assertEqual(calls, [])
        route.node.pose['linear'] = 0.
        self.assertFalse(route.complete_station_photo(2))
        self.assertFalse(route.complete_station_photo(2.6))
        self.assertEqual(len(calls), 1)
        future.set_exception(RuntimeError('camera disconnected'))
        self.assertFalse(route.complete_station_photo(3))
        self.assertIn('camera disconnected', blocked[0])

    def test_cancellation_signals_inflight_capture(self):
        route = RouteExecution()
        future, cancelled = Future(), threading.Event()
        route.photo_job = future, cancelled
        route.cancel_photo()
        self.assertTrue(cancelled.is_set())
        self.assertIsNone(route.photo_job)
