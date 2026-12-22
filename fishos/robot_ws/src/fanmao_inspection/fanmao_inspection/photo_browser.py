"""Offline, read-only inspection photo access by stored identity."""
import base64
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image
from fanmao_inspection.upload import PhotoStore, load_config


def request(payload):
    store = PhotoStore()
    method = payload.get('method')
    if method == 'task':
        task_id = payload.get('taskId')
        if not isinstance(task_id, str) or not 1 <= len(task_id) <= 128:
            raise ValueError('无效的任务标识')
        prefix = task_id + ':'
        with store.connect() as db:
            rows = db.execute('SELECT id,metadata,status,attempts,error FROM photos WHERE substr(id,1,?)=? ORDER BY rowid',
                              (len(prefix), prefix)).fetchall()
        photos = []
        for identity, metadata, status, attempts, error in rows:
            metadata = json.loads(metadata)
            if metadata.get('taskId') != task_id:
                continue
            station = metadata.get('station') or {}
            photos.append(dict(id=identity, name=station.get('name', '未命名站点'),
                               cycle=metadata.get('cycle', 1), index=metadata.get('index', 1),
                               capturedAt=metadata.get('capturedAt'), uploadStatus=status,
                               attempts=attempts, error=error))
        try:
            upload_mode = 'configured' if load_config() else 'local_only'
        except Exception:
            upload_mode = 'error'
        return dict(photos=photos, uploadMode=upload_mode)
    if method not in ('read', 'reveal'):
        raise ValueError('未知的照片操作')
    identity = payload.get('id')
    if not isinstance(identity, str) or not 1 <= len(identity) <= 192:
        raise ValueError('无效的照片标识')
    record = store.get(identity)
    if not record:
        raise ValueError('照片记录不存在')
    expected = store.root / (hashlib.sha256(identity.encode()).hexdigest() + '.jpg')
    path = Path(record['path'])
    # Resolve both the recorded path and hashed filename; symlinks cannot escape
    # the storage root or redirect a valid identity to another local file.
    if path.is_symlink() or path.absolute() != expected.absolute() or path.resolve().parent != store.root.resolve():
        raise ValueError('照片路径无效')
    if not path.is_file():
        raise ValueError('照片文件已丢失或被移动')
    if method == 'reveal':
        return str(path.resolve())
    with path.open('rb') as stream:
        jpeg = stream.read(1024 * 1024 + 1)
    if len(jpeg) > 1024 * 1024:
        raise ValueError('照片超过查看大小限制')
    with Image.open(io.BytesIO(jpeg)) as image:
        if image.format != 'JPEG' or image.width * image.height > 16_000_000:
            raise ValueError('照片格式无效')
        image.verify()
    return 'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode()


def main():
    try:
        payload = json.loads(sys.stdin.read(4097))
        result = dict(result=request(payload))
    except Exception as exc:
        result = dict(error=str(exc))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
