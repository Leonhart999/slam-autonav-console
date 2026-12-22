"""Local, user-private IPC for the desktop preview and inspection captures."""
import fcntl
from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import socketserver
import threading
from urllib.parse import parse_qs, urlsplit


class CameraServer(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

    def __init__(self, path, hub):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lock = self.path.with_suffix('.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            raise RuntimeError('该 ROS Domain 已有摄像头服务，不能重复启动')
        self.path.unlink(missing_ok=True)
        self.hub = hub
        super().__init__(str(path), Handler)
        os.chmod(path, 0o600)
        self.thread = threading.Thread(target=self.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.hub.close()
        self.shutdown()
        self.server_close()
        self.thread.join(timeout=2)
        self.path.unlink(missing_ok=True)
        self.lock.close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        sent = False
        try:
            self.connection.settimeout(6)
            url = urlsplit(self.path)
            ip = parse_qs(url.query).get('ip', [''])[0]
            if url.path == '/health':
                self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
            elif url.path == '/capture':
                jpeg = self.server.hub.capture(ip)
                self.send_response(200)
                self.send_header('Content-Type', 'image/jpeg')
                self.send_header('Content-Length', str(len(jpeg)))
                self.end_headers(); sent = True
                self.wfile.write(jpeg)
            elif url.path == '/stream':
                with self.server.hub.lease(ip) as hub:
                    sequence, jpeg, _ = hub.frame()
                    self.send_response(200)
                    self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
                    self.end_headers(); sent = True
                    while True:
                        self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: ' + str(len(jpeg)).encode() + b'\r\n\r\n' + jpeg + b'\r\n')
                        sequence, jpeg, _ = hub.frame(after=sequence)
            else:
                self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            if not sent:
                self.send_response(503); self.end_headers()
                self.wfile.write(json.dumps({'error': str(exc)}, ensure_ascii=False).encode())
