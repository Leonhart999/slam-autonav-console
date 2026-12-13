"""建图和导航共用的批次准入。此处的锁不保护归档，也不等待 ROS。"""
import threading
import time
from contextlib import contextmanager


class Aborted(Exception):
    pass


class RunFailed(Exception):
    def __init__(self, error_code, **params):
        super().__init__(error_code)
        self.code, self.params = error_code, params


class BatchGate:
    def __init__(self):
        self._lock = threading.Lock()
        self._owner = None
        self._manual = 0
        self._stops = 0
        self._closed = False

    def running(self):
        with self._lock:
            return self._owner is not None

    @property
    def active_id(self):
        with self._lock:
            if self._owner is not None:
                return (self._owner.batch or {}).get('id', 'batch')
            return None

    @contextmanager
    def manual(self, error):
        # 短锁只保护登记，不能在持锁期间等进程、ROS 或磁盘操作。
        with self._lock:
            if self._closed or self._stops:
                raise error(409, 'console_restarting' if self._closed else 'navigation_estop')
            if self._owner is not None:
                raise error(409, 'batch_running', id=(self._owner.batch or {}).get('id', 'batch'))
            self._manual += 1
        try:
            yield
        finally:
            with self._lock:
                self._manual -= 1

    @contextmanager
    def stopping(self, reason, *, closing=False):
        # 并发急停必须全部结束后才能接收新批次。重启/关机不再开放。
        with self._lock:
            self._stops += 1
            self._closed |= closing
            if self._owner is not None:
                self._signal(self._owner, reason)
        try:
            yield
        finally:
            with self._lock:
                self._stops -= 1

    def _signal(self, runner, reason):
        runner.abort_reason = reason
        runner.abort_evt.set()

    def abort(self, runner, reason):
        with self._lock:
            if self._owner is not runner:
                return False
            self._signal(runner, reason)
            return True

    @contextmanager
    def reserve(self, runner, error):
        # 先登记再读地图或写 batch.json；这期间也能中断，不能由 start 清掉取消标志。
        with self._lock:
            if self._closed or self._stops:
                raise error('console_restarting' if self._closed else 'navigation_estop', 409)
            if self._owner is not None:
                raise error('batch_running', 409, id=(self._owner.batch or {}).get('id', 'batch'))
            if self._manual:
                raise error('batch_busy', 409, names='manual control')
            runner.abort_reason = None
            runner.abort_evt.clear()
            self._owner = runner
        try:
            yield
        except BaseException:
            self._release(runner)
            raise

    def launch(self, runner, error):
        def work():
            try:
                runner._main()
            finally:
                self._release(runner)

        try:
            runner._write()
            with self._lock:
                if runner.abort_evt.is_set():
                    raise Aborted()
                runner.thread = threading.Thread(target=work, daemon=True)
                runner.thread.start()
        except (Aborted, OSError, RuntimeError) as exc:
            cancelled = isinstance(exc, Aborted)
            runner.batch.update(state='canceled' if cancelled else 'failed',
                                reason=runner.abort_reason or str(exc), ended=time.strftime('%Y-%m-%d %H:%M:%S'),
                                ended_wall=time.time())
            runner.live['phase'] = 'done'
            try:
                runner._write()
            except OSError as write_error:
                raise error('batch_failed', 500, reason=str(write_error)) from exc
            if cancelled:
                raise error('navigation_estop', 409) from exc
            raise error('batch_failed', 500, reason=str(exc)) from exc

    def _release(self, runner):
        with self._lock:
            if self._owner is runner:
                self._owner = None


def checkpoint(event, delay=0):
    if event.is_set() or (delay and event.wait(delay)):
        raise Aborted()
