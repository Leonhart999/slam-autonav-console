from concurrent.futures import ThreadPoolExecutor
import threading
import time
from fanmao_camera.client import capture
from fanmao_inspection.upload import PhotoStore, UploadWorker, load_config


class PhotoActions:
    def __init__(self):
        self.store = PhotoStore()
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix='inspection-photo')
        self.upload_error = ''
        try:
            self.upload = UploadWorker(self.store, load_config())
        except Exception as exc:
            self.upload_error = f'上传配置不可用（{type(exc).__name__}），照片仅保存在本地'
            self.upload = UploadWorker(self.store)
        self.cancelled = threading.Event()

    def submit(self, ip, task, station, cycle, index):
        identity = f'{task["id"]}:{cycle}:{index}'
        metadata = dict(taskId=task['id'], mapPath=task['mapPath'], mapRevision=task.get('mapRevision'),
                        station=station, cycle=cycle, index=index, robotPose=task.get('capturePose'))
        cancelled = threading.Event()

        def work():
            if cancelled.is_set() or self.cancelled.is_set():
                raise RuntimeError('拍照已取消')
            existing = self.store.get(identity)
            if existing:
                return existing
            jpeg = capture(ip)
            if cancelled.is_set() or self.cancelled.is_set():
                raise RuntimeError('拍照已取消')
            return self.store.save(identity, jpeg, dict(metadata, capturedAt=time.time()*1000))

        return self.worker.submit(work), cancelled

    def close(self):
        self.cancelled.set()
        self.worker.shutdown(wait=True, cancel_futures=True)
        self.upload.close()
