"""Durable photo outbox. No endpoint means local-only storage; never guesses a server."""
from contextlib import contextmanager
import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import sqlite3
import threading
import time
from urllib.parse import urlsplit


class PhotoStore:
    def __init__(self, root=None):
        self.root = Path(root or os.environ.get('FANMAO_DATA_DIR', str(Path.home()/'.local/share/fanmao'))) / 'inspection'
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.database = self.root/'photos.sqlite3'
        with self.connect() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS photos (
                id TEXT PRIMARY KEY, path TEXT NOT NULL, metadata TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0,
                next_at REAL NOT NULL DEFAULT 0, error TEXT NOT NULL DEFAULT '')''')
        os.chmod(self.database, 0o600)

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.database, timeout=5)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def get(self, identity):
        with self.connect() as db:
            row = db.execute('SELECT path, status FROM photos WHERE id=?', (identity,)).fetchone()
        return dict(id=identity, path=row[0], uploadStatus=row[1]) if row else None

    def save(self, identity, jpeg, metadata):
        found = self.get(identity)
        if found:
            return found
        # Identity is hashed, never interpreted as a client-supplied file path.
        target = self.root/(hashlib.sha256(identity.encode()).hexdigest()+'.jpg')
        import tempfile
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.root, delete=False) as output:
                temporary = Path(output.name)
                output.write(jpeg); output.flush(); os.fsync(output.fileno())
            os.replace(temporary, target)
            directory_fd = os.open(self.root, os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
            with self.connect() as db:
                db.execute('INSERT OR IGNORE INTO photos(id,path,metadata) VALUES(?,?,?)',
                           (identity, str(target), json.dumps(metadata, ensure_ascii=False, allow_nan=False)))
        finally:
            if temporary:
                temporary.unlink(missing_ok=True)
        return self.get(identity)

    def records(self):
        with self.connect() as db:
            return [dict(id=r[0], path=r[1], uploadStatus=r[2], attempts=r[3], error=r[4])
                    for r in db.execute('SELECT id,path,status,attempts,error FROM photos ORDER BY rowid DESC LIMIT 100')]


class UploadWorker:
    def __init__(self, store, config=None):
        self.store, self.config = store, config
        self.closed = threading.Event()
        self.thread = None
        if config:
            url = urlsplit(config['endpoint'])
            if (url.scheme != 'https' and not (url.scheme == 'http' and config.get('allow_http') is True)) or not url.hostname or url.username or url.password or url.fragment:
                raise ValueError('上传地址必须为 HTTPS；本地测试 HTTP 需显式 allow_http')
            self.url = url
            self.thread = threading.Thread(target=self.run, daemon=True, name='inspection-upload')
            self.thread.start()

    def once(self):
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute("SELECT id,path,metadata,attempts FROM photos WHERE status='pending' AND next_at<=? ORDER BY rowid LIMIT 1", (time.time(),)).fetchone()
            if not row:
                return False
            # Lease makes crash recovery automatic and prevents concurrent upload workers.
            db.execute('UPDATE photos SET next_at=? WHERE id=?', (time.time()+60, row[0]))
        identity, path, metadata, attempts = row
        connection = None
        try:
            jpeg = Path(path).read_bytes()
            if len(jpeg) > 1024*1024:
                raise ValueError('照片超过上传大小限制')
            body = json.dumps(dict(id=identity, metadata=json.loads(metadata),
                                   sha256=hashlib.sha256(jpeg).hexdigest(),
                                   contentType='image/jpeg', imageBase64=base64.b64encode(jpeg).decode())).encode()
            headers = {'Content-Type': 'application/json', 'Idempotency-Key': identity}
            token = os.environ.get(self.config.get('token_env', 'FANMAO_UPLOAD_TOKEN'), '')
            if token:
                headers['Authorization'] = 'Bearer '+token
            factory = http.client.HTTPSConnection if self.url.scheme == 'https' else http.client.HTTPConnection
            connection = factory(self.url.hostname, self.url.port, timeout=10)
            connection.request('POST', (self.url.path or '/') + ('?'+self.url.query if self.url.query else ''), body, headers)
            response = connection.getresponse()
            if not 200 <= response.status < 300:
                raise RuntimeError(f'上传 HTTP {response.status}')
            with self.store.connect() as db:
                db.execute("UPDATE photos SET status='uploaded', attempts=?, error='' WHERE id=?", (attempts+1, identity))
        except Exception as exc:
            with self.store.connect() as db:
                db.execute('UPDATE photos SET attempts=?,status=?,next_at=?,error=? WHERE id=?',
                           (attempts+1, 'failed' if attempts+1 >= 8 else 'pending',
                            time.time()+min(300, 2**(attempts+1)), type(exc).__name__ + (f': {exc}' if isinstance(exc, (RuntimeError, ValueError)) else ''), identity))
        finally:
            if connection:
                connection.close()
        return True

    def run(self):
        while not self.closed.is_set():
            try:
                self.once()
            except Exception:
                # Storage errors cannot take down control or discard the queued photo.
                pass
            self.closed.wait(1)

    def close(self):
        self.closed.set()
        if self.thread:
            self.thread.join(timeout=12)


def load_config():
    path = os.environ.get('FANMAO_UPLOAD_CONFIG')
    return json.loads(Path(path).read_text()) if path else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['list', 'retry'])
    parser.add_argument('--id')
    args = parser.parse_args()
    store = PhotoStore()
    if args.command == 'retry':
        if not args.id:
            parser.error('retry requires --id')
        with store.connect() as db:
            db.execute("UPDATE photos SET status='pending', attempts=0,next_at=0,error='' WHERE id=? AND status='failed'", (args.id,))
    print(json.dumps(store.records(), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
