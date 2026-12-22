import http.client
import socket
from urllib.parse import urlencode
from fanmao_bringup.paths import camera_socket


class LocalConnection(http.client.HTTPConnection):
    def __init__(self, path=None, timeout=7):
        super().__init__('localhost', timeout=timeout)
        self.path = str(path or camera_socket())

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


def capture(ip, path=None):
    connection = LocalConnection(path)
    try:
        connection.request('GET', '/capture?' + urlencode({'ip': ip}))
        response = connection.getresponse()
        body = response.read(1024 * 1024 + 1)
        if response.status != 200:
            raise RuntimeError('摄像头抓拍失败，请检查设备连接和新鲜图像')
        if len(body) > 1024 * 1024 or not body.startswith(b'\xff\xd8') or not body.endswith(b'\xff\xd9'):
            raise ValueError('抓拍图像格式或大小无效')
        return body
    finally:
        connection.close()
