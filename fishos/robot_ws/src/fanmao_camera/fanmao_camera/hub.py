"""One upstream MJPEG connection shared by previews and fresh-frame captures."""
from contextlib import contextmanager
from io import BytesIO
import http.client
import ipaddress
import threading
import time

from PIL import Image


class CameraHub:
    def __init__(self, stream_port=81, control_port=80, allow_loopback=False):
        self.stream_port, self.control_port = stream_port, control_port
        self.allow_loopback = allow_loopback
        self.condition = threading.Condition(threading.RLock())
        self.users = 0
        self.ip = None
        self.thread = None
        self.connection = None
        self.closed = False
        self.generation = self.sequence = 0
        self.jpeg = None
        self.at = 0.
        self.error = ''

    @contextmanager
    def lease(self, ip):
        address = ipaddress.IPv4Address(ip)
        if address.is_multicast or address.is_unspecified or address.is_reserved or (address.is_loopback and not self.allow_loopback):
            raise ValueError('摄像头地址无效')
        with self.condition:
            if self.closed:
                raise RuntimeError('摄像头服务已关闭')
            if self.users and self.ip != ip:
                raise RuntimeError('另一摄像头正在使用，请先结束预览或拍照')
            if self.users == 0:
                self.ip = ip
                self.jpeg, self.at, self.error = None, 0., ''
                self.generation += 1
                generation = self.generation
                self.thread = threading.Thread(target=self._receive, args=(ip, generation), daemon=True)
                self.thread.start()
            self.users += 1
        try:
            yield self
        finally:
            with self.condition:
                self.users -= 1
                if not self.users:
                    self.generation += 1
                    if self.connection:
                        self.connection.close()
                    self.condition.notify_all()

    def frame(self, after=0, since=0., timeout=5):
        deadline = time.monotonic() + timeout
        with self.condition:
            while not (self.jpeg and self.sequence > after and self.at >= since):
                if self.closed or self.error:
                    raise RuntimeError(self.error or '摄像头服务已关闭')
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError('未收到新的摄像头图像')
                self.condition.wait(min(remaining, .25))
            if time.monotonic() - self.at > 1.:
                raise TimeoutError('摄像头图像已过期')
            return self.sequence, self.jpeg, self.at

    def capture(self, ip):
        since = time.monotonic()
        with self.lease(ip):
            _, jpeg, _ = self.frame(since=since)
            with Image.open(BytesIO(jpeg)) as img:
                if img.format != 'JPEG' or img.width * img.height > 16000000:
                    raise ValueError('摄像头图像尺寸或格式异常')
                img.verify()
            return jpeg

    def _receive(self, ip, generation):
        connection = None
        try:
            connection = http.client.HTTPConnection(ip, self.control_port, timeout=2)
            connection.request('GET', '/control?var=vflip&val=0')
            response = connection.getresponse()
            if response.status != 200:
                raise RuntimeError(f'摄像头方向设置失败（HTTP {response.status}）')
            response.read(65536)
            connection.close()
            connection = http.client.HTTPConnection(ip, self.stream_port, timeout=3)
            with self.condition:
                if generation != self.generation or self.closed:
                    return
                self.connection = connection
            connection.request('GET', '/stream')
            response = connection.getresponse()
            if response.status != 200 or not response.getheader('Content-Type', '').lower().startswith('multipart/x-mixed-replace'):
                raise RuntimeError(f'摄像头未返回 MJPEG 视频流（HTTP {response.status}）')
            buffer = b''
            while not self.closed and generation == self.generation:
                chunk = response.read1(8192)
                if not chunk:
                    raise RuntimeError('摄像头视频连接已结束')
                buffer += chunk
                if len(buffer) > 1024 * 1024:
                    raise ValueError('摄像头单帧超过 1 MiB')
                while True:
                    start = buffer.find(b'\xff\xd8')
                    if start < 0:
                        buffer = buffer[-1:]
                        break
                    buffer = buffer[start:]
                    end = buffer.find(b'\xff\xd9', 2)
                    if end < 0:
                        break
                    jpeg, buffer = buffer[:end+2], buffer[end+2:]
                    with self.condition:
                        if generation != self.generation:
                            return
                        self.sequence += 1
                        self.jpeg, self.at = jpeg, time.monotonic()
                        self.condition.notify_all()
        except Exception as exc:
            with self.condition:
                if generation == self.generation:
                    self.error = str(exc)
                    self.condition.notify_all()
        finally:
            if connection:
                connection.close()

    def close(self):
        with self.condition:
            self.closed = True
            self.generation += 1
            if self.connection:
                self.connection.close()
            self.condition.notify_all()
        if self.thread:
            self.thread.join(timeout=4)
