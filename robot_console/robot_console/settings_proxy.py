"""设置页独立的 HTTP、HTTPS 和 SOCKS 传输，不改全局 opener。"""
import base64
import http.client
import io
import socket
import ssl
import urllib.request
from urllib.parse import unquote, urlsplit


def socks_socket(proxy, host, port, timeout):
    """Open a SOCKS5 stream. With socks5h the proxy resolves the destination name."""
    sock = socket.create_connection((proxy.hostname, proxy.port or 1080), timeout)
    try:
        with sock.makefile('rb', buffering=0) as stream:
            def read(n):
                result = bytearray()
                while len(result) < n:
                    chunk = stream.read(n - len(result))
                    if not chunk:
                        raise OSError('Proxy disconnected')
                    result.extend(chunk)
                return bytes(result)

            method = b'\x02' if proxy.username is not None else b'\x00'
            sock.sendall(b'\x05\x01' + method)
            if read(2) != b'\x05' + method:
                raise OSError('Proxy negotiation failed')
            if method == b'\x02':
                user, password = (unquote(s or '').encode() for s in (proxy.username, proxy.password))
                sock.sendall(b'\x01' + bytes([len(user)]) + user + bytes([len(password)]) + password)
                if read(2) != b'\x01\x00':
                    raise OSError('Proxy authentication failed')
            if proxy.scheme == 'socks5h':
                name = host.encode('idna')
                address = b'\x03' + bytes([len(name)]) + name
            else:
                family, _, _, _, addr = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0]
                address = (b'\x01' if family == socket.AF_INET else b'\x04') + socket.inet_pton(family, addr[0])
            sock.sendall(b'\x05\x01\x00' + address + port.to_bytes(2, 'big'))
            reply = read(4)
            if reply[:3] != b'\x05\x00\x00':
                raise OSError('Proxy connection failed')
            size = read(1)[0] if reply[3] == 3 else {1: 4, 4: 16}.get(reply[3])
            if size is None:
                raise OSError('Invalid proxy reply')
            read(size + 2)
        return sock
    except BaseException:
        sock.close()
        raise


class TunnelTLS(io.RawIOBase):
    """HTTP client's socket interface for TLS to an origin inside TLS to an HTTPS proxy."""
    def __init__(self, transport, host):
        self.transport = transport
        self.incoming, self.outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
        self.tls = ssl.create_default_context().wrap_bio(self.incoming, self.outgoing, server_hostname=host)
        self.transferred = False
        self.exchange(self.tls.do_handshake)

    def exchange(self, operation, *args):
        while True:
            try:
                return operation(*args)
            except ssl.SSLWantReadError:
                pass
            finally:
                if self.outgoing.pending:
                    self.transport.sendall(self.outgoing.read())
            packet = self.transport.recv(65536)
            if packet:
                self.incoming.write(packet)
            else:
                self.incoming.write_eof()

    def sendall(self, data):
        remaining = memoryview(data)
        while remaining:
            remaining = remaining[self.exchange(self.tls.write, remaining):]

    def readable(self):
        return True

    def readinto(self, buffer):
        try:
            return self.exchange(self.tls.read, len(buffer), buffer)
        except ssl.SSLZeroReturnError:
            return 0

    def makefile(self, mode):
        # urllib closes the connection after receiving headers. Its response owns the stream.
        self.transferred = True
        return io.BufferedReader(self)

    def close(self):
        if self.transferred:
            self.transferred = False
        else:
            self.transport.close()
            super().close()


class ProxyTransport(urllib.request.HTTPHandler, urllib.request.HTTPSHandler):
    """Handle SOCKS and TLS-to-proxy without changing the process-wide urllib opener."""
    def __init__(self, proxy, environment):
        super().__init__()
        self.proxy, self.environment = proxy, environment

    def http_open(self, req):
        secure = req.type == 'https'
        connection = http.client.HTTPSConnection if secure else http.client.HTTPConnection
        address = self.proxy
        if not address and not urllib.request.proxy_bypass(req.host):
            address = self.environment.get(req.type) or self.environment.get('all')
        if not address:
            return self.do_open(connection, req)
        proxy = urlsplit(address if '://' in address else 'http://' + address)
        if proxy.scheme in ('socks5', 'socks5h'):
            def via_socks(*args, **kwargs):
                conn = connection(*args, **kwargs)
                conn._create_connection = lambda dest, timeout, source: socks_socket(proxy, *dest, timeout)
                return conn
            return self.do_open(via_socks, req)
        if proxy.scheme not in ('http', 'https'):
            raise OSError('Unsupported proxy scheme')
        tls_proxy = proxy.scheme == 'https'
        proxy_port = proxy.port or (443 if tls_proxy else 80)
        auth = {}
        if proxy.username is not None:
            credentials = (unquote(proxy.username) + ':' + unquote(proxy.password or '')).encode()
            auth['Proxy-Authorization'] = 'Basic ' + base64.b64encode(credentials).decode('ascii')
        if not secure:
            req.set_proxy(proxy.netloc.rsplit('@', 1)[-1], 'http')
            for key, value in auth.items():
                req.add_unredirected_header(key, value)
            forward = http.client.HTTPSConnection if tls_proxy else http.client.HTTPConnection
            return self.do_open(lambda host, **kw: forward(proxy.hostname, proxy_port, **kw), req)

        def via_tunnel(host, **kwargs):
            origin = http.client.HTTPSConnection(host, **kwargs)
            if not tls_proxy:
                conn = http.client.HTTPSConnection(proxy.hostname, proxy_port, **kwargs)
                conn.set_tunnel(origin.host, origin.port, headers=auth)
                return conn

            def connect():
                outer = http.client.HTTPSConnection(proxy.hostname, proxy_port, **kwargs)
                outer.connect()
                try:
                    tunnel = http.client.HTTPConnection(proxy.hostname, proxy_port, **kwargs)
                    tunnel.set_tunnel(origin.host, origin.port, headers=auth)
                    tunnel.sock = outer.sock
                    tunnel._tunnel()
                    origin.sock = TunnelTLS(outer.sock, origin.host)
                except BaseException:
                    outer.close()
                    raise
            origin.connect = connect
            return origin
        return self.do_open(via_tunnel, req)

    https_open = http_open


class WebRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme not in ('http', 'https'):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def urlopen(url, proxy, timeout):
    req = urllib.request.Request(url, headers={'User-Agent': 'robot_console'})
    environment = {} if proxy else urllib.request.getproxies()
    opener = urllib.request.build_opener(WebRedirect(), urllib.request.ProxyHandler({}),
                                         ProxyTransport(proxy, environment))
    return opener.open(req, timeout=timeout)
