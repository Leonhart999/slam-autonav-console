"""导航和仿真页面的 HTTP 接口。"""
from fastapi.responses import FileResponse, Response

from .console_control import ControlError
from .control_routes import call, http_error


def format_sim_error(exc):
    # 旧版导航页面直接显示 sim.error，异步准入失败也要保留原有的 HTTP 异常文本。
    return repr(http_error(exc) if isinstance(exc, ControlError) else exc)


def register_navigation_routes(app, nav, simulation, goals):
    @app.get('/api/navigation/maps')
    def navigation_maps():
        return nav.nav_maps.list()

    @app.get('/api/navigation/maps/{name}/grid.png')
    def navigation_grid(name: str):
        return Response(call(nav.nav_maps.png, name), media_type='image/png', headers={'Cache-Control': 'no-store'})

    @app.get('/api/navigation/maps/{name}/cloud')
    def navigation_cloud(name: str):
        data = call(nav.cloud, name)
        return Response(data, media_type='application/octet-stream', headers={'Cache-Control': 'no-store'})

    @app.get('/api/navigation/maps/{name}/solid')
    def navigation_solid(name: str):
        return call(nav.solid, name)

    # Mesh files and their textures (Collada files reference textures by relative path, so the URL
    # keeps the model's own directory layout). Only known file types inside sim_robot/models are served.
    @app.get('/api/navigation/solid/{model}/{path:path}')
    def navigation_solid_asset(model: str, path: str):
        p = call(nav.solid_asset, model, path)
        media = {'.dae': 'model/vnd.collada+xml', '.stl': 'model/stl', '.png': 'image/png'}.get(p.suffix.lower(),
                                                                                                'image/jpeg')
        return FileResponse(p, media_type=media)

    @app.get('/api/navigation/variants')
    def navigation_variants():
        return {'variants': sorted(nav.variants()), 'default': nav.default_variant}

    @app.post('/api/navigation/start')
    def navigation_start(name: str, variant: str | None = None, localizer: str = 'amcl'):
        return call(nav.start, name, variant, localizer)

    @app.post('/api/navigation/stop')
    def navigation_stop():
        return call(nav.stop)

    @app.post('/api/navigation/sim/start')
    def navigation_sim_start(name: str):
        return call(simulation.start, name)

    @app.post('/api/navigation/sim/stop')
    def navigation_sim_stop():
        return call(simulation.stop)

    @app.post('/api/navigation/sim/restart')
    def navigation_sim_restart(name: str):
        return call(simulation.restart, name)

    @app.post('/api/navigation/initial_pose')
    def navigation_initial_pose(x: float, y: float, yaw: float, expected_map: str | None = None,
                                expected_instance: str | None = None):
        return call(nav.initial_pose, x, y, yaw, expected_map, expected_instance)

    @app.post('/api/navigation/goal')
    def navigation_goal(x: float, y: float, yaw: float, expected_map: str | None = None,
                        expected_instance: str | None = None):
        return call(nav.goal, x, y, yaw, expected_map, expected_instance)

    @app.post('/api/navigation/mission')
    def navigation_mission(body: dict, expected_map: str | None = None, expected_instance: str | None = None):
        return call(nav.mission, body, expected_map, expected_instance)

    @app.get('/api/navigation/maps/{name}/goals')
    def navigation_goals_get(name: str):
        return call(goals.load, name)

    @app.put('/api/navigation/maps/{name}/goals')
    def navigation_goals_put(name: str, body: dict):
        return call(goals.save, name, body)

    @app.get('/api/navigation/costmap/{key}.png')
    def navigation_costmap(key: str):
        data, headers = call(nav.costmap, key)
        return Response(data, media_type='image/png', headers=headers)

    @app.post('/api/navigation/speed')
    def navigation_speed(scale: float):
        return call(nav.set_speed, scale)

    @app.post('/api/navigation/cancel')
    def navigation_cancel():
        return call(nav.cancel)

    @app.get('/api/navigation/status')
    def navigation_status():
        return call(nav.status)
