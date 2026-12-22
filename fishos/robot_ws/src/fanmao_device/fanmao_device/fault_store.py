"""Persist bounded navigation-failure snapshots for local diagnosis."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import tempfile
import threading


class FaultStore:
    LIMIT = 30

    def __init__(self):
        default_root = Path(os.environ.get('XDG_STATE_HOME', str(Path.home()/'.local/share')))
        self.path = Path(os.environ.get('FANMAO_INCIDENTS_FILE', str(default_root/'fanmao'/'incidents.json')))
        self.lock = threading.Lock()
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix='fault-store')
        self.items, self.error = [], ''
        try:
            if self.path.exists():
                data = json.loads(self.path.read_text())
                if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
                    raise ValueError('故障记录格式无效')
                self.items = data[:self.LIMIT]
        except Exception as exc:
            self.error = f'故障记录无法读取，原文件已保留：{exc}'

    def add(self, incident):
        with self.lock:
            self.items = [incident] + [item for item in self.items if item.get('id') != incident['id']]
            self.items = self.items[:self.LIMIT]
            snapshot = json.loads(json.dumps(self.items, ensure_ascii=False, allow_nan=False))
        if not self.error:
            self.worker.submit(self._write, snapshot)

    def summaries(self):
        with self.lock:
            return [{key: item.get(key) for key in ('id', 'time', 'task')}
                    for item in self.items]

    def get(self, identifier):
        with self.lock:
            for item in self.items:
                if item.get('id') == identifier:
                    return item
        raise ValueError('没有找到这条故障记录')

    def _write(self, items):
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile('w', dir=self.path.parent, delete=False) as output:
                temporary = Path(output.name)
                os.chmod(temporary, 0o600)
                json.dump(items, output, ensure_ascii=False, allow_nan=False)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, self.path)
        except Exception as exc:
            self.error = f'故障记录写入失败：{exc}'
        finally:
            if temporary:
                temporary.unlink(missing_ok=True)

    def close(self):
        self.worker.shutdown(wait=True, cancel_futures=False)
