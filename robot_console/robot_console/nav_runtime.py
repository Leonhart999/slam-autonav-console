"""把 Nav2 的参数、速度和任务生命周期绑定到具体进程，而不是状态查询。"""
from contextlib import contextmanager
import logging
import os
from pathlib import Path
import threading
import time
import uuid

import yaml

from .nav_speed import speed_limits


LOG = logging.getLogger(__name__)


def variant_name(path):
    stem = Path(path).stem
    return stem.removeprefix('nav2_params_')


class NavigationRuntime:
    def __init__(self, procs, name, mission, data, source, log_dir, scale_hi, cap_w, write_params):
        self.procs = procs
        self.mission = mission
        self.data = data
        self.source = source
        self.log_dir = Path(log_dir)
        self.scale_hi = scale_hi
        self.cap_w = cap_w
        self.write_params = write_params
        self.speed = {'scale': 1.0, 'base_v': None, 'base_w': None, 'error': None}
        try:
            self.speed['base_v'], self.speed['base_w'] = speed_limits(source)
        except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
            self.speed['error'] = f'{source}: {exc!r}'
        self.active = None
        self.params = None
        self.current_source = source
        procs.on_launch(name, self.launch)
        procs.on_stopped(name, self.stopped)

    @contextmanager
    def launch(self, stack, extra):
        # 旧进程可能刚退出，监视线程尚未来得及收尾。
        self._retire()
        source = self.source
        scale = self.speed['scale']
        args = []
        for arg in extra:
            if arg.startswith('params_file:='):
                source = os.path.expanduser(arg.split(':=', 1)[1])
            elif arg.startswith('console_speed_scale:='):
                scale = float(arg.split(':=', 1)[1])
            else:
                args.append(arg)
        path = self.log_dir / f'nav2_params_console_{uuid.uuid4().hex}.yaml'
        try:
            try:
                bv, bw = self.write_params(source, str(path), self.scale_hi, self.cap_w)
                failure = None
            except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
                bv = bw = None
                failure = f'{source}: {exc!r}'
                self._discard(path)
            yield [*args, f'params_file:={source if failure else path}']
        except BaseException:
            self._discard(path)
            raise
        finally:
            self._discard(Path(str(path) + '.tmp'))

        self.active = stack.generation
        self.params = path if not failure else None
        self.current_source = source
        self.speed.update(base_v=bv, base_w=bw, error=failure, scale=scale)
        try:
            self.data.reset(enabled=True)
            self.data.set_speed_limit(None if bv is None else bv * scale)
            threading.Thread(target=self._watch, args=(stack, stack.proc, stack.generation),
                             name='nav-exit', daemon=True).start()
        except Exception:
            # 进程已经创建；监视或 ROS 初始化失败时不能留下无人管理的实例。
            self.procs.request_stop(stack.name, expected_generation=stack.generation)
            raise

    @staticmethod
    def _discard(path):
        try:
            path.unlink(missing_ok=True)
        except OSError:
            LOG.exception('Cannot remove generated navigation parameters: %s', path)

    def _watch(self, stack, proc, generation):
        proc.wait()
        while True:
            with stack.instance_lock:
                if generation != stack.generation or generation != self.active:
                    return
                if not stack.group_alive():
                    self._retire()
                    return
            # 启动器先退出时，其余进程仍持有这份参数和运行记录。
            time.sleep(0.2)

    def stopped(self, stack):
        with stack.instance_lock:
            if self.active == stack.generation:
                self._retire()

    def _retire(self):
        if self.active is None:
            return
        self.active = None
        try:
            self.mission.stop()
        finally:
            if self.params is not None:
                self._discard(self.params)
                self.params = None
            self.data.reset(enabled=False)
            self.data.set_speed_limit(None)

    def variant(self):
        return variant_name(self.current_source), self.current_source
