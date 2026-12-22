"""实车控制 HTTP 接口（/api/robot/*）。

业务逻辑全部在 fishos.py（复用 fishos-main 的桥接进程和离线工具）；这里只做参数白名单、
HTTP 错误转换，并把 fishos 返回的数据交给网页。
"""
from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from .fishos import FishosError


def call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except FishosError as exc:
        raise HTTPException(exc.status, detail={'code': exc.code, 'params': {'message': exc.message}}) from exc


def _body(value, name='请求内容'):
    if not isinstance(value, dict):
        raise HTTPException(400, detail={'code': 'fishos_error', 'params': {'message': f'{name}格式无效'}})
    return value


def register_robot_routes(app, control):
    bridge = control.bridge

    # ---------------- 状态与进程 ----------------

    @app.get('/api/robot/state')
    def robot_state():
        return control.snapshot()

    @app.post('/api/robot/bridge/start')
    def robot_bridge_start():
        return call(control.start_bridge)

    @app.post('/api/robot/bridge/stop')
    def robot_bridge_stop():
        return call(control.stop_bridge)

    @app.post('/api/robot/connect')
    def robot_connect():
        # 先启动/复用一个常驻 micro-ROS Agent，让 fishos 桥接复用外部 Agent：
        # 底盘会话在多次连接/断开之间保持，不会因每次重启 Agent 而丢失里程计。
        control.ensure_agent()
        call(bridge.connect)
        # 每次连接都顺带做一次后台局域网摄像头扫描（通常 2–3 s 完成），
        # 即使摄像头换了 IP 或 UDP 广播被拦截，也能自动刷新缓存地址。
        control.start_camera_scan()
        return {'ok': True}

    @app.post('/api/robot/disconnect')
    def robot_disconnect():
        control.camera.stop()
        call(bridge.disconnect)
        return {'ok': True}

    @app.post('/api/robot/devices/discover')
    def robot_discover():
        call(bridge.discover)
        # 除了 fishos 自己的 UDP 广播/已有连接识别外，同时做一次局域网 /status 扫描，
        # 避免广播被防火墙拦截或 /status 首次超时导致摄像头/雷达地址发现失败。
        control.start_camera_scan()
        return {'ok': True}

    # ---------------- 遥控 ----------------

    @app.post('/api/robot/arm')
    def robot_arm():
        return {'session': call(bridge.arm)}

    @app.post('/api/robot/drive')
    def robot_drive(command: dict):
        return {'accepted': call(bridge.drive, command)}

    @app.post('/api/robot/stop')
    def robot_stop():
        call(bridge.stop_and_confirm)
        return {'ok': True}

    # ---------------- 建图 ----------------

    @app.get('/api/robot/map')
    def robot_map():
        return {'map': control.current_map()}

    @app.post('/api/robot/mapping/start')
    def robot_mapping_start(body: dict | None = None):
        discard = bool((body or {}).get('discard_unsaved', False))
        call(bridge.start_mapping, discard)
        return {'ok': True}

    @app.post('/api/robot/mapping/stop')
    def robot_mapping_stop():
        call(bridge.stop_mapping)
        return {'ok': True}

    @app.post('/api/robot/mapping/save')
    def robot_mapping_save(body: dict):
        return {'saved': call(bridge.save_map, _body(body).get('name'))}

    # ---------------- 前视摄像头（fishos fanmao_camera.node 本地 socket 代理） ----------------

    @app.get('/api/robot/camera/state')
    def robot_camera_state():
        return control.camera.state()

    @app.post('/api/robot/camera/start')
    def robot_camera_start(body: dict | None = None):
        data = body if isinstance(body, dict) else {}
        ip = data.get('ip')
        if not ip:
            config = control.snapshot_state()['state'].get('config') or {}
            ip = config.get('cameraIp') or ''
        call(control.camera.start, ip)
        return control.camera.state()

    @app.post('/api/robot/camera/stop')
    def robot_camera_stop():
        control.camera.stop()
        return control.camera.state()

    @app.get('/api/robot/camera/stream')
    def robot_camera_stream(session: int | None = None):
        current = control.camera.state()
        if session is not None and session != current['session']:
            raise HTTPException(409, detail={'code': 'fishos_error',
                                            'params': {'message': '摄像头预览会话已更新，请重新连接'}})
        if current['status'] not in ('connecting', 'live'):
            raise HTTPException(409, detail={'code': 'fishos_error',
                                            'params': {'message': current['message'] or '摄像头预览未开启'}})
        return StreamingResponse(control.camera.frames(current['session']),
                                 media_type='multipart/x-mixed-replace; boundary=frame',
                                 headers={'Cache-Control': 'no-store'})

    # ---------------- 区域文件 ----------------

    @app.get('/api/robot/regions/maps')
    def robot_region_maps():
        return call(control.list_maps)

    @app.post('/api/robot/regions/allow')
    def robot_region_allow(body: dict):
        return {'path': call(control.allow_map, _body(body).get('path'))}

    @app.post('/api/robot/regions/load')
    def robot_region_load(body: dict):
        path = call(control.require_allowed, _body(body).get('path'))
        return call(control.load_regions, path)

    @app.post('/api/robot/regions/save')
    def robot_region_save(body: dict):
        return call(control.save_regions, _body(body))

    # ---------------- 定位与导航 ----------------

    @app.post('/api/robot/navigation/start')
    def robot_navigation_start(body: dict):
        data = _body(body)
        path = call(control.require_allowed, data.get('path'))
        call(bridge.start_navigation, path, data.get('mapRevision'),
             bool(data.get('autoLocalize', False)))
        return {'ok': True}

    @app.post('/api/robot/navigation/auto-localize')
    def robot_auto_localize():
        call(bridge.auto_localize)
        return {'ok': True}

    @app.post('/api/robot/navigation/initial-pose')
    def robot_initial_pose(body: dict):
        call(bridge.initial_pose, _body(body).get('pose'))
        return {'ok': True}

    @app.post('/api/robot/navigation/confirm')
    def robot_confirm():
        call(bridge.confirm_localization)
        return {'ok': True}

    @app.post('/api/robot/navigation/goal')
    def robot_goal(body: dict):
        goal = _body(body)
        call(control.require_allowed, goal.get('path'))
        goal_id = call(bridge.send_goal, goal)
        return {'id': goal_id}

    @app.post('/api/robot/navigation/pause')
    def robot_pause():
        call(bridge.pause_route)
        return {'ok': True}

    @app.post('/api/robot/navigation/resume')
    def robot_resume():
        call(bridge.resume_route)
        return {'ok': True}

    @app.post('/api/robot/navigation/route-action')
    def robot_route_action(body: dict):
        call(bridge.route_action, _body(body).get('action'))
        return {'ok': True}

    @app.post('/api/robot/navigation/cancel')
    def robot_cancel():
        call(bridge.cancel_navigation)
        return {'ok': True}

    @app.post('/api/robot/navigation/stop')
    def robot_nav_stop():
        call(bridge.stop_navigation)
        return {'ok': True}

    # ---------------- 诊断、底盘参数 ----------------

    @app.get('/api/robot/incidents/{incident_id}')
    def robot_incident(incident_id: str):
        return call(bridge.get_incident, incident_id)

    @app.post('/api/robot/chassis-config/read')
    def robot_chassis_read(body: dict):
        return call(bridge.read_chassis_parameter, _body(body).get('key'))

    @app.post('/api/robot/chassis-config/write')
    def robot_chassis_write(body: dict):
        data = _body(body)
        return call(bridge.write_chassis_parameter, data.get('key'), data.get('value'))

    # ---------------- 运行监视（fishos fanmao_device.monitor，只读） ----------------

    @app.post('/api/robot/monitor/snapshot')
    def robot_monitor_snapshot(body: dict | None = None):
        data = body if isinstance(body, dict) else {}
        return call(control.monitor.read, data.get('selection'), bool(data.get('refresh', False)))

    @app.post('/api/robot/monitor/stop')
    def robot_monitor_stop():
        control.monitor.stop()
        return {'ok': True}

    # ---------------- 运行环境 ----------------

    @app.get('/api/robot/environment')
    def robot_environment():
        return call(control.environment.check)

    @app.get('/api/robot/environment/state')
    def robot_environment_state():
        return call(control.environment.state)

    @app.post('/api/robot/environment/install')
    def robot_environment_install():
        return call(control.environment.install)

    # ---------------- 地图与路线备份 ----------------

    @app.post('/api/robot/backup/export')
    def robot_backup_export(body: dict):
        data = _body(body)
        return call(control.backup_export, data.get('paths'), data.get('routes', []),
                    data.get('destination'))

    @app.post('/api/robot/backup/preview')
    def robot_backup_preview(body: dict):
        return call(control.backup_inspect, _body(body).get('path'))

    @app.post('/api/robot/backup/restore')
    def robot_backup_restore(body: dict):
        return call(control.backup_restore, _body(body).get('token'))
