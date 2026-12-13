"""手动操作准入、控制台重启和退出。所有状态只属于当前应用实例。"""
import threading

from .nav_mission import NavMissionEstopError


class ControlError(Exception):
    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


def require_stack(procs, name):
    stack = procs.get(name)
    if stack is None:
        raise ControlError(404, 'stack_not_found', name=name)
    return stack


class ConsoleControl:
    def __init__(self, batches, mission, stops, library, boot_id, on_restart):
        self.batches = batches
        self.mission = mission
        self.stops = stops
        self.library = library
        self.boot_id = boot_id
        self.on_restart = on_restart
        self.restarting = threading.Event()
        # 地图保存与重启检查必须共用同一把锁。
        self.restart_lock = threading.Lock()
        self._shutdown_done = False
        self._shutdown_lock = threading.Lock()

    def manual(self):
        return self.batches.manual(ControlError)

    def require_manual(self):
        active = self.batches.active_id
        if active is not None:
            raise ControlError(409, 'batch_running', id=active)
        if self.restarting.is_set():
            raise ControlError(409, 'console_restarting')

    def admit(self, epoch=None):
        self.require_manual()
        try:
            return self.mission.admit(epoch)
        except NavMissionEstopError:
            raise ControlError(409, 'navigation_estop')

    def estop(self):
        return self.stops.stop('estop')

    def interrupt(self, interrupt_tasks, cancel_plugins):
        if self.restarting.is_set():
            raise ControlError(409, 'console_restarting')
        return self.stops.stop('interrupt', interrupt_tasks=interrupt_tasks, cancel_plugins=cancel_plugins)

    def restart(self):
        if self.on_restart is None:
            raise ControlError(501, 'restart_unsupported')
        with self.restart_lock:
            if self.restarting.is_set():
                raise ControlError(409, 'console_restarting')
            save = self.library.status()
            if save['state'] == 'running':
                raise ControlError(409, 'save_busy', name=save.get('name'))
            self.restarting.set()
        try:
            result = self.stops.stop('restart', closing=True)
        finally:
            # 即使归档或 ROS 调用出错，也不能把服务留在只拒绝启动的状态。
            try:
                threading.Timer(0.15, self.on_restart).start()
            except RuntimeError:
                self.on_restart()
        return {'restarting': True, 'boot_id': self.boot_id, **result}

    def prepare_shutdown(self, node, batch, nav_batch, simulation, reason='estop'):
        """Drain aborted batches, navigation sim jobs, and any active map save before stop_all()."""
        with self._shutdown_lock:
            if self._shutdown_done:
                return
            self._shutdown_done = True
        try:
            self.stops.stop(reason, closing=True)
        except Exception as exc:
            node.get_logger().warn(f'Emergency stop during shutdown: {exc!r}')
        for _b in (batch, nav_batch):
            t = getattr(_b, 'thread', None)
            if t is not None and t.is_alive():
                t.join(timeout=35)
        t = simulation.thread
        if t is not None and t.is_alive():
            t.join(timeout=20)
        if hasattr(self.library, 'wait_idle'):
            self.library.wait_idle(timeout=None)
