"""网页服务器：REST 接口（命令）+ WebSocket（持续推送状态）+ 前端静态文件。"""
import asyncio
from functools import partial
import json
import os
import time
import uuid

import psutil
from ament_index_python.packages import get_package_share_directory
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from .console_control import ConsoleControl
from .display_paths import shown
from .control_routes import call, playback_admission, register_control_routes
from .mapping_service import MappingService
from .nav_goals import NavigationGoals, map_meta, parse_goals
from .nav_mission import NavMission, map_origin
from .nav_routes import format_sim_error, register_navigation_routes
from .nav_runtime import NavigationRuntime
from .nav_service import NavigationService
from .nav_speed import write_console_params
from .simulation_service import SimulationService
from .stack_service import StackService
from .scene_import import SceneLibrary
from .upload_routes import register_import_routes
from .map_catalog import register_map_routes
from .evaluation import register_evaluation_routes
from .batch import register_batch_routes
from .experiments import BatchGate
from .stopping import StopCoordinator
from .nav_batch import register_nav_batch_routes
from .run_trash import register_run_trash_routes
from .map_edit import register_map_edit_routes
from .playback import register_playback_routes
from .bag_files import register_bag_file_routes
from .sensor_profiles import register_sensor_profile_routes
from .slam_config import register_slam_config_routes
from .open_folder import register_open_folder_routes
from .settings import register_settings_routes
from .map_scene import register_map_scene_routes
from .stream_cache import SharedSnapshot
from .plugins import register_plugin_routes
from .fishos import FishosControl
from .robot_routes import register_robot_routes
from .mower_service import MowerService
from .mower_routes import register_mower_routes
from .warehouse_service import WarehouseService
from .warehouse_routes import register_warehouse_routes
from .quadruped_service import QuadrupedService
from .quadruped_routes import register_quadruped_routes

STREAMS = {'mapping', 'robot'}  # 网页可以订阅的数据流；不订阅就不发（监控页不需要点云/实车状态）
STREAM_PERIOD = 0.2         # 订阅的数据流多久推送一次（s）


class WebFiles(StaticFiles):
    """Built web page. index.html must be revalidated on every load: it names the hashed JS/CSS bundles, and a
    cached copy kept the old page (without new panels) after the console was updated and restarted."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.media_type == 'text/html' or response.headers.get('content-type', '').startswith('text/html'):
            response.headers['Cache-Control'] = 'no-cache'
        return response


def console_status(node, procs, control, paths_shown):
    snap = node.snapshot()
    snap['type'] = 'status'
    snap['time'] = time.time()
    snap['boot_id'] = control.boot_id
    snap['restarting'] = control.restarting.is_set()
    snap['stacks'] = procs.status()
    snap['resources'] = {'cpu': psutil.cpu_percent(), 'mem': psutil.virtual_memory().percent}
    snap['paths'] = paths_shown
    return snap


def register_streams(app, status, period, mapping, mapping_snapshot, teleop, robot=None):
    # ---------------- WebSocket ----------------

    # 每个网页连接两个任务：send_loop 定时发数据，ws 本身接收网页发来的消息。网页消息：
    #   {"type": "subscribe", "streams": ["mapping"]}：订阅数据流。每次订阅 mapping 都会从头重发整张地图
    #     （网页发现数据对不上时也用它来重新同步）
    #   {"type": "teleop", "v": 0.3, "w": 0.0}：遥控速度，网页按住摇杆时 10 Hz 发送；连接断开时立即停车
    # 订阅 robot 时：每次循环推一条 {"type":"robot", state, process, ...}（fishos 设备桥接的状态），
    # 地图变化（或刚订阅）时推 {"type":"robot_map", map}。

    shared_status = SharedSnapshot(status, period)
    shared_mapping = SharedSnapshot(mapping_snapshot, STREAM_PERIOD)

    async def send_loop(sock, client):
        next_status = 0.0
        try:
            while True:
                if time.monotonic() >= next_status:
                    next_status = time.monotonic() + period
                    # snapshot 里有 ROS 图查询和加锁，放到线程池里做，不卡住事件循环
                    await sock.send_json(await shared_status.get())
                if 'mapping' in client['streams']:
                    await sock.send_json(await shared_mapping.get())
                    for f in await asyncio.to_thread(mapping.pull, client['cursor']):
                        if isinstance(f, bytes):
                            await sock.send_bytes(f)
                        else:
                            await sock.send_json(f)
                if 'robot' in client['streams'] and robot is not None:
                    snap = await asyncio.to_thread(robot.snapshot_state)
                    await sock.send_json({'type': 'robot', **snap})
                    seq = await asyncio.to_thread(robot.map_seq)
                    if seq != client['map_seq']:
                        client['map_seq'] = seq
                        await sock.send_json({'type': 'robot_map',
                                              'map': await asyncio.to_thread(robot.current_map)})
                await asyncio.sleep(STREAM_PERIOD)
        except (WebSocketDisconnect, RuntimeError):
            pass                       # 浏览器关闭或刷新页面

    @app.websocket('/ws')
    async def ws(sock: WebSocket):
        await sock.accept()
        client = {'streams': set(), 'cursor': {}, 'map_seq': 0}
        sender = asyncio.create_task(send_loop(sock, client))
        try:
            while True:
                try:
                    msg = json.loads(await sock.receive_text())
                except ValueError:
                    continue           # 不是 JSON，忽略
                if isinstance(msg, dict) and msg.get('type') == 'subscribe':
                    streams = msg.get('streams')
                    client['streams'] = STREAMS & set(streams if isinstance(streams, list) else [])
                    client['cursor'] = {}
                    if 'robot' in client['streams']:
                        client['map_seq'] = -1     # 重新订阅时重发当前地图（或 null）
                elif isinstance(msg, dict) and msg.get('type') == 'teleop':
                    # 被拒绝（锁定、航点运行中）时不回复，网页从建图状态里的 teleop 字段看到原因
                    teleop.command(msg.get('v'), msg.get('w'), owner=id(client))
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            teleop.release(id(client))
            sender.cancel()
            try:
                await sender
            except asyncio.CancelledError:
                pass


def create_app(cfg, node, procs, mapping, teleop, library, nav_maps, navdata, playback, slam_configs=None,
               plugins=None, on_restart=None, boot_id=None, robot_control=None):
    app = FastAPI(title='robot_console')
    boot_id = boot_id or uuid.uuid4().hex[:12]
    period = 1.0 / float(cfg['server'].get('status_rate', 2.0))
    psutil.cpu_percent()            # 第一次调用只是开始计时，返回值无意义

    # 实车控制（fishos-main 适配层）：只在网页调用 /api/robot/* 时才启动子进程
    if robot_control is None:
        robot_control = FishosControl(cfg)
    register_robot_routes(app, robot_control)
    app.state.robot_control = robot_control

    # Data folders shown on the pages (they come from the configuration, so the page must not hard-code them)
    paths_shown = {'maps': shown(cfg['mapping']['maps_dir']), 'runs': shown(cfg['mapping']['runs_dir']),
                   'results': shown(cfg['evaluation']['results_dir'])}

    # ---------------- 场景预设 ----------------

    presets = cfg['presets']
    scenes = SceneLibrary(os.path.expanduser(cfg['mapping'].get('scenes_dir', '~/console_scenes')), presets)
    scenes.load()
    register_import_routes(app, cfg, library, scenes, presets, procs)
    register_map_routes(app, cfg, nav_maps.solids, library, procs)
    evaluation = register_evaluation_routes(app, cfg, mapping)
    batches = BatchGate()
    batch = register_batch_routes(app, cfg, node, procs, mapping, library, evaluation, gate=batches)
    register_run_trash_routes(app, cfg, mapping, batches)

    nav_cfg = cfg.get('navigation') or {}
    nav_name = nav_cfg.get('stack', 'navigation')
    # ---- Missions (3b): every goal, single or a waypoint list, runs as a mission with a run record
    mission = NavMission(node, navdata, {**nav_cfg, 'runs_dir': cfg['mapping'].get('runs_dir', '~/runs'),
                                         'gt_topic': cfg['mapping'].get('gt_topic')},
                         batch_aborted=lambda: nav_batch.abort_evt.is_set())
    stops = StopCoordinator(mission, teleop, navdata, node, procs, batches)
    control = ConsoleControl(batches, mission, stops, library, boot_id, on_restart)
    status = partial(console_status, node, procs, control, paths_shown)

    # 割草机器人仿真（界面左侧「割草仿真」分组）：独立 ROS_DOMAIN_ID 的桥接 + 测试任务调度
    mower = MowerService(cfg, procs, control, node.get_logger())
    app.state.mower = mower

    # 仓储移动机器人仿真（界面左侧「仓储仿真」分组）：独立 ROS_DOMAIN_ID=94，按需启动桥接避免内存 OOM
    warehouse = WarehouseService(cfg, procs, control, node.get_logger())
    app.state.warehouse = warehouse

    # 四足机器狗仿真（界面左侧「四足仿真」分组）：独立 ROS_DOMAIN_ID=95，按需启动桥接避免内存 OOM
    quadruped = QuadrupedService(cfg, procs, control, node.get_logger())
    app.state.quadruped = quadruped

    register_map_edit_routes(app, cfg)
    for sim_stack in playback.sim_stacks:
        procs.set_exclusive((sim_stack, playback.stack))

    register_playback_routes(app, playback, procs, admission=partial(playback_admission, control))
    register_bag_file_routes(app, cfg, playback)
    sensor_profiles = register_sensor_profile_routes(app, cfg, playback)

    maps = MappingService(cfg, node, procs, mapping, teleop, library, playback, control, sensor_profiles, slam_configs)
    if slam_configs is not None:
        register_slam_config_routes(app, slam_configs, partial(call, maps.slam_preset), maps.measure_sensor)
    register_open_folder_routes(app, cfg)
    register_settings_routes(app, cfg, plugins)
    stacks = StackService(procs, control, maps, playback, nav_name, navdata)
    def _extra_estop():
        mower.emergency_stop()
        warehouse.emergency_stop()
        quadruped.emergency_stop()

    register_control_routes(app, control, status, stacks, maps, teleop, plugins, robot=robot_control,
                            extra_estop=_extra_estop)
    register_mower_routes(app, mower)
    register_warehouse_routes(app, warehouse)
    register_quadruped_routes(app, quadruped)

    # ---------------- 导航（3a：选地图、启停、只读可视化） ----------------

    register_map_scene_routes(app, cfg, nav_maps, scenes, presets, procs, nav_name)

    # ---- Speed multiplier (see nav_speed.py): Nav2 runs with a derived params file whose limits are the top
    # speed, and the console publishes /speed_limit = 1x speed x multiplier (continuously, see NavigationData).
    cap_w = float(nav_cfg.get('max_w_cap', 2.5))
    scale_lo, scale_hi = [float(v) for v in nav_cfg.get('speed_scale_range', [0.5, 4.0])]
    nav_params_src = os.path.expanduser(nav_cfg.get('params_file') or os.path.join(
        get_package_share_directory('lidar_nav'), 'config', 'nav2_params_sim.yaml'))
    # ---- Nav2 parameter variants (3b): nav2_params_<variant>.yaml in lidar_nav/config, generated by
    # tools/make_nav2_params.py (e.g. amcl_both). The page may only pick from this list.
    variants_dir = os.path.join(get_package_share_directory('lidar_nav'), 'config')

    runtime = NavigationRuntime(procs, nav_name, mission, navdata, nav_params_src,
                                cfg['server']['log_dir'], scale_hi, cap_w, write_console_params)
    simulation = SimulationService(procs, control, maps, playback, nav_name, nav_maps, format_error=format_sim_error)
    goals = NavigationGoals(nav_maps, simulation, cfg['mapping'].get('runs_dir', '~/runs'),
                            float(nav_cfg.get('goal_timeout', 240.0)), map_origin)
    nav = NavigationService(nav_cfg, nav_maps, navdata, stacks=stacks, control=control, simulation=simulation,
                            goals=goals, runtime=runtime, variants_dir=variants_dir, scale_lo=scale_lo)
    register_navigation_routes(app, nav, simulation, goals)

    # 仅在旧批次接口处适配其所需的回调；手动导航与批次共享校验、速度和门控。
    playback_name = (cfg.get('playback') or {}).get('stack', 'playback')
    nav_batch = register_nav_batch_routes(app, cfg, node, procs, nav_maps, navdata, mission, {
        'nav_name': nav_name,
        'sim_name': maps.sim_name,
        'variants': nav.variants,
        'default_variant': nav.default_variant,
        'scale_range': (scale_lo, scale_hi),
        'goal_timeout': goals.goal_timeout,
        'parse_goals': partial(call, parse_goals),
        'map_meta': map_meta,
        'speed_fn': nav.speed_scale,
        'other_busy': partial(stacks.nav_batch_other_busy, playback_name),
    }, gate=batches)
    app.state.prepare_shutdown = partial(control.prepare_shutdown, node, batch, nav_batch, simulation)
    register_streams(app, status, period, mapping, maps.snapshot, teleop, robot=robot_control)

    # ---------------- 插件 ----------------
    # After every core route (a plugin's in-process API calls reach them) and before the page is mounted at '/'
    if plugins is not None:
        register_plugin_routes(app, plugins)

    # ---------------- 前端页面 ----------------
    # 开发时用 npm run dev（端口 5173）；打包后（npm run build）由这里直接提供页面
    dist = cfg['server']['web_dist']
    if os.path.isdir(dist):
        app.mount('/', WebFiles(directory=dist, html=True), name='web')
    else:
        @app.get('/')
        def no_web():
            return {'message': f'前端还没打包：{dist} 不存在。开发时请访问 http://localhost:5173',
                    'message_en': f'Web UI not built: {dist} not found. For development open http://localhost:5173'}

    return app
