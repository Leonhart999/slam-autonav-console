"""控制台命令和建图的 HTTP 接口；业务异常在接口边界转换。"""
from contextlib import contextmanager
from functools import partial

from fastapi import HTTPException
from fastapi.responses import FileResponse

from .console_control import ControlError
from .navigation import NavigationError
from .playback import PlaybackError


def http_error(exc):
    """接口错误：只返回错误代码和参数，文字由网页按当前语言生成（见 web/src/locales）。"""
    if isinstance(exc, NavigationError):
        status = 404 if exc.code == 'map_not_found' else 400
    else:
        status = exc.status
    return HTTPException(status, detail={'code': exc.code, 'params': exc.params})


def call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except (ControlError, NavigationError, PlaybackError) as exc:
        raise http_error(exc) from exc


@contextmanager
def playback_admission(control):
    try:
        epoch = control.admit()
        with control.manual():
            yield partial(control.admit, epoch)
    except ControlError as exc:
        raise http_error(exc) from exc


def register_control_routes(app, control, status, stacks, maps, teleop, plugins, robot=None, extra_estop=None):
    @app.get('/api/mapping/presets')
    def get_presets():
        return maps.list_presets()

    # ---------------- REST ----------------

    @app.get('/api/status')
    def get_status():
        return status()

    @app.get('/api/stacks')
    def get_stacks():
        return stacks.procs.status()

    @app.post('/api/stacks/{name}/start')
    def start_stack(name: str, preset: str | None = None, origin: str | None = None, bag: str | None = None,
                    speed: float | None = None):
        return call(stacks.start, name, preset, origin, bag, speed)

    @app.post('/api/stacks/{name}/stop')
    def stop_stack(name: str):
        return call(stacks.stop, name)

    @app.get('/api/stacks/{name}/log')
    def stack_log(name: str, lines: int = 200):
        return call(stacks.log, name, lines)

    def halt_robot():
        # 控制台急停/中断同时锁定实车：fishos 桥接的 stop + navigation.cancel 是幂等的
        if robot is not None:
            try:
                robot.bridge.halt()
            except Exception:
                pass

    @app.post('/api/estop')
    def estop():
        halt_robot()
        if extra_estop is not None:
            try:
                extra_estop()
            except Exception:
                pass
        return call(control.estop)

    @app.post('/api/interrupt')
    def interrupt_all():
        halt_robot()
        tasks = getattr(app.state, 'console_tasks', None)
        return call(control.interrupt, getattr(tasks, 'interrupt_all', None), getattr(plugins, 'cancel_jobs', None))

    @app.post('/api/restart')
    def restart_console():
        return call(control.restart)

    @app.post('/api/teleop/unlock')
    def teleop_unlock():
        teleop.unlock()
        return teleop.status()

    @app.post('/api/mapping/waypoints/speed')
    def mapping_waypoints_speed(speed: float):
        return call(maps.waypoints.set_speed, speed)

    # ---------------- 地图库 ----------------

    @app.post('/api/mapping/save')
    def save_map(name: str):
        return call(maps.save, name)

    @app.get('/api/maps/{name}/preview.png')
    def map_preview(name: str):
        return FileResponse(call(maps.preview_path, name), media_type='image/png')
