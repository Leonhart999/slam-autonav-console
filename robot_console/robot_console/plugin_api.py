"""插件调用控制台 REST 接口的进程内客户端。"""
import asyncio
import json
import os
import posixpath
import uuid
from urllib.parse import unquote, urlencode, urlsplit


# ---------------- in-process API client ----------------

class ApiCallError(Exception):
    """A console REST call made by a plugin failed. status = HTTP status, detail = the {code, params} body."""

    def __init__(self, status, detail):
        super().__init__(f'{status}: {detail}')
        self.status = status
        self.detail = detail


async def asgi_request(app, method, path, json_body=None, params=None, content=None, content_type=None):
    """Call an ASGI app in this process like an HTTP client would. Returns (status, parsed JSON or text).
    content/content_type send a raw body (bytes) instead of JSON."""
    parts = urlsplit(path)
    query = parts.query
    if params:
        query = (query + '&' if query else '') + urlencode(params, doseq=True)
    if content is not None:
        body = bytes(content)
    else:
        body = b'' if json_body is None else json.dumps(json_body).encode()
    headers = [(b'host', b'console'), (b'accept', b'application/json')]
    if content is not None:
        headers += [(b'content-type', (content_type or 'application/octet-stream').encode()),
                    (b'content-length', str(len(body)).encode())]
    elif json_body is not None:
        headers += [(b'content-type', b'application/json'), (b'content-length', str(len(body)).encode())]
    scope = {'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1', 'method': method.upper(),
             'scheme': 'http', 'path': unquote(parts.path), 'raw_path': parts.path.encode(), 'root_path': '',
             'query_string': query.encode(), 'headers': headers, 'client': ('127.0.0.1', 0),
             'server': ('console', 80), 'state': {}}
    done = asyncio.Event()
    sent = False
    response = {'status': 500, 'body': []}

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {'type': 'http.request', 'body': body, 'more_body': False}
        await done.wait()
        return {'type': 'http.disconnect'}

    async def send(message):
        if message['type'] == 'http.response.start':
            response['status'] = message['status']
        elif message['type'] == 'http.response.body':
            response['body'].append(message.get('body', b''))
            if not message.get('more_body'):
                done.set()

    try:
        await app(scope, receive, send)
    finally:
        done.set()
    raw = b''.join(response['body'])
    try:
        value = json.loads(raw) if raw else None
    except ValueError:
        value = raw.decode('utf-8', 'replace')
    return response['status'], value


def multipart_body(fields=None, files=None):
    """(body, content type) of a multipart/form-data request. fields: {name: text}; files: {name: (filename,
    bytes or a file path)}."""
    boundary = uuid.uuid4().hex
    chunks = []
    for name, value in (fields or {}).items():
        chunks += [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
                   str(value).encode(), b'\r\n']
    for name, (filename, payload) in (files or {}).items():
        if isinstance(payload, (str, os.PathLike)):
            with open(payload, 'rb') as f:
                payload = f.read()
        safe = str(filename).replace('"', '').replace('\r', '').replace('\n', '')
        chunks += [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{safe}"\r\n'
                   'Content-Type: application/octet-stream\r\n\r\n'.encode(), bytes(payload), b'\r\n']
    chunks.append(f'--{boundary}--\r\n'.encode())
    return b''.join(chunks), f'multipart/form-data; boundary={boundary}'


class ConsoleApi:
    """Calls the console's own REST routes inside the process (ASGI), the way the web page would.

    The REST routes are the stable interface between plugins and the console. Plugin management routes
    (/api/plugins...) are refused, so a plugin cannot change other plugins or their settings."""

    def __init__(self, get_app):
        self._get_app = get_app

    async def request(self, method, path, json_body=None, params=None, files=None, data=None, content=None,
                      content_type=None):
        """files/data: a multipart form ({name: (filename, bytes or path)} / {name: text}); content: a raw body
        (bytes, with content_type). Without them the body is json_body as JSON."""
        parts = urlsplit(path)
        clean = posixpath.normpath(unquote(parts.path))
        if parts.scheme or parts.netloc or not clean.startswith('/api/'):
            raise ValueError(f'not a console API path: {path}')
        if clean == '/api/plugins' or clean.startswith('/api/plugins/'):
            raise PermissionError('plugins cannot call the plugin management API')
        if files is not None or data is not None:
            content, content_type = multipart_body(data, files)
        status, value = await asgi_request(self._get_app(), method, path, json_body, params, content, content_type)
        if status >= 400:
            detail = value.get('detail') if isinstance(value, dict) else value
            raise ApiCallError(status, detail)
        return value

    async def get(self, path, params=None):
        return await self.request('GET', path, params=params)

    async def post(self, path, json_body=None, params=None, **kwargs):
        return await self.request('POST', path, json_body, params, **kwargs)

    async def put(self, path, json_body=None, params=None, **kwargs):
        return await self.request('PUT', path, json_body, params, **kwargs)

    async def delete(self, path, params=None):
        return await self.request('DELETE', path, params=params)
