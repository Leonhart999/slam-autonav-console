"""Real local MJPEG and Unix sockets; no ROS nodes or real devices."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import os
from pathlib import Path
import tempfile
import threading
import time
from unittest import TestCase
from PIL import Image

from fanmao_camera.hub import CameraHub
from fanmao_camera.server import CameraServer
from fanmao_camera.client import LocalConnection, capture

image = BytesIO()
Image.new('RGB', (8, 8), 'blue').save(image, format='JPEG')
JPEG = image.getvalue()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass

    def do_GET(self):
        if self.path.startswith('/control'):
            self.send_response(getattr(self.server, 'control_code', 200)); self.end_headers(); return
        self.server.streams += 1
        self.send_response(200)
        self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
        self.end_headers()
        try:
            while not self.server.stop.is_set():
                if self.server.frames:
                    self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+JPEG[:1])
                    self.wfile.write(JPEG[1:]+b'\r\n')
                time.sleep(.03)
        except (OSError, ValueError): pass


@contextmanager
def fixture():
    with tempfile.TemporaryDirectory(prefix='fm-camera-') as directory:
        upstream = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        upstream.streams, upstream.frames, upstream.stop = 0, True, threading.Event()
        thread = threading.Thread(target=upstream.serve_forever, daemon=True); thread.start()
        hub = CameraHub(upstream.server_port, upstream.server_port, allow_loopback=True)
        path = Path(directory)/'camera.sock'
        broker = CameraServer(path, hub)
        try: yield upstream, hub, path
        finally:
            upstream.stop.set(); broker.close(); upstream.shutdown(); upstream.server_close(); thread.join()


class CameraTests(TestCase):
    def test_preview_and_fresh_capture_share_connection_without_ui_ack(self):
        with fixture() as (upstream, hub, path):
            client = LocalConnection(path)
            client.request('GET', '/stream?ip=127.0.0.1')
            preview = client.getresponse()
            self.assertEqual(preview.status, 200)
            preview.read(8)  # Preview consumer deliberately stops reading/acknowledging.
            self.assertEqual(capture('127.0.0.1', path), JPEG)
            self.assertEqual(upstream.streams, 1)
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(RuntimeError, '正在使用'):
                with hub.lease('192.168.1.99'): pass
            client.close()

    def test_capture_without_preview_and_stale_frame_rejection(self):
        with fixture() as (_, hub, path):
            self.assertEqual(capture('127.0.0.1', path), JPEG)
            with hub.lease('127.0.0.1'):
                hub.frame()
                with self.assertRaises(TimeoutError):
                    hub.frame(since=time.monotonic()+100, timeout=.1)

    def test_duplicate_broker_does_not_unlink_live_socket(self):
        with fixture() as (_, hub, path):
            with self.assertRaisesRegex(RuntimeError, '重复启动'):
                CameraServer(path, hub)
            self.assertTrue(path.exists())
            self.assertEqual(capture('127.0.0.1', path), JPEG)


    def test_orientation_failure_never_opens_upstream_stream(self):
        with fixture() as (upstream, hub, path):
            upstream.control_code = 500
            with self.assertRaisesRegex(RuntimeError, '方向设置失败'):
                with hub.lease('127.0.0.1'):
                    hub.frame()
            self.assertEqual(upstream.streams, 0)
