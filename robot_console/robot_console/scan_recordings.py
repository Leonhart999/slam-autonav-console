"""在地图保存和回放停止之间交接原始扫描的使用权。"""
import os
import threading


class ScanRecordings:
    def __init__(self):
        self._lock = threading.Lock()
        self._pending = {}
        self._retained = set()

    def capture(self, save_source):
        # 与停止后的清理互斥，避免拿到路径后、登记前被删除。每个地图库只允许一次保存。
        with self._lock:
            source = save_source()
            folder = source.get('info', {}).get('input_recording')
            if folder:
                self._pending[folder] = None
            return source

    def stopped(self, folder, discard):
        with self._lock:
            if folder in self._pending:
                self._pending[folder] = discard
            elif folder not in self._retained and not os.path.isfile(os.path.join(folder, 'used_by_maps.txt')):
                discard()

    def release(self, source, published_name=None):
        folder = source.get('info', {}).get('input_recording')
        if not folder:
            return
        with self._lock:
            discard = self._pending.pop(folder, None)
            marker = os.path.join(folder, 'used_by_maps.txt')
            if published_name:
                try:
                    with open(marker, 'a', encoding='utf-8') as stream:
                        stream.write(published_name + '\n')
                except OSError:
                    # 地图已经可见，标记失败时宁可保留原始扫描，也不能删除其引用的数据。
                    self._retained.add(folder)
                    raise
            elif discard and folder not in self._retained and not os.path.isfile(marker):
                discard()
