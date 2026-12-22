"""Desktop-owned localization/Nav2 session and one cancellable navigation action.

All ROS work is nonblocking on the bridge executor. File IO and process teardown
run in a worker. Velocity is emitted only by the existing guarded Nav2 pipeline.
"""
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import copy
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import threading
import time
import uuid

from action_msgs.msg import GoalStatusArray
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from lifecycle_msgs.srv import GetState
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Path as NavPath
from sensor_msgs.msg import LaserScan
from rcl_interfaces.msg import Log
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from std_msgs.msg import Bool
from std_srvs.srv import Empty, SetBool
from tf2_ros import TransformException

from fanmao_navigation.mapping import CONFLICT_NODES
from fanmao_navigation.policy import MIN_CLEARANCE
from fanmao_navigation.region_store import load_document, load_map, finite, validate_regions
from fanmao_navigation.map_geometry import check_target, map_signature, map_xy, yaw
from fanmao_navigation.geometry import contains
from fanmao_bringup.process_recovery import recover_abandoned

TERMINAL = {'succeeded', 'cancelled', 'failed', 'timed_out', 'interrupted'}
LIFECYCLE = ('map_server', 'amcl', 'controller_server', 'planner_server', 'behavior_server',
             'bt_navigator', 'keepout_filter_mask_server', 'keepout_costmap_filter_info_server',
             'speed_filter_mask_server', 'speed_costmap_filter_info_server')


def checked_pose(value):
    if not isinstance(value, dict) or not all(finite(value.get(k)) for k in ('x', 'y', 'yaw')):
        raise ValueError('位置或朝向无效')
    return {k: float(value[k]) for k in ('x', 'y', 'yaw')}


def read_session(path, revision):
    path, grid, _, actual = load_map(path)
    if actual != revision:
        raise ValueError('地图文件已变化，请重新选择地图')
    if hasattr(grid, 'check_data'):
        raise ValueError('旧版地图的未知格阈值不正确，不能用于导航；请重新导出或修正地图，并重新核对区域')
    return path, grid, actual, map_signature(grid)


def resolve_target(params, path, revision):
    _, grid, _, _ = read_session(path, revision)
    if params.get('path') != str(path) or params.get('mapRevision') != revision:
        raise ValueError('目标地图与当前导航会话不一致')
    name = params.get('regionName')
    region_id = params.get('regionId')
    if name is not None or region_id is not None:
        document = load_document(path)
        if params.get('revision') != document['revision']:
            raise ValueError('区域文件已变化，请重新加载目标')
        region = next((r for r in document['regions'] if (r['id'] == region_id if region_id else r['name'] == name)), None)
        if not region or not region['target']:
            raise ValueError('区域不存在或尚未设置停车点')
        validate_regions([region], grid)
        if region.get('kind', 'work') != 'work':
            raise ValueError('巡航目标必须是作业区或停车区')
        return region['name'], checked_pose(region['target'])
    target = checked_pose(params.get('target'))
    check_target(grid, target['x'], target['y'])
    return '临时目标', target


def resolve_route(params, path, revision):
    waypoints = params.get('waypoints')
    if not isinstance(waypoints, list) or not 2 <= len(waypoints) <= 20:
        raise ValueError('巡航路线需要 2～20 个有效目标点')
    resolved = []
    for index, waypoint in enumerate(waypoints, 1):
        if not isinstance(waypoint, dict):
            raise ValueError(f'第 {index} 个巡航目标格式无效')
        item = dict(waypoint, path=str(path), mapRevision=revision,
                    revision=params.get('revision'))
        name, pose = resolve_target(item, path, revision)
        heading = waypoint.get('yaw')
        if heading is not None:
            if not finite(heading) or abs(heading) > math.pi:
                raise ValueError(f'第 {index} 个巡航目标朝向须为 -180～180 度')
            pose = dict(pose, yaw=float(heading))
        dwell = waypoint.get('dwell', 0)
        if not finite(dwell) or not 0 <= dwell <= 300:
            raise ValueError(f'第 {index} 个巡航目标停留时间须为 0～300 秒')
        capture = waypoint.get('capture', False)
        if type(capture) is not bool:
            raise ValueError('到点拍照开关无效')
        resolved.append(dict(name=name, regionId=waypoint.get('regionId'), target=pose, dwell=float(dwell), capture=capture))
    return resolved


def check_route_version(path, revision, region_revision):
    document = load_document(path)
    if document['revision'] != region_revision or document['mapRevision'] != revision:
        raise ValueError('地图或停车点已变化，请结束任务并重新确认路线')


def write_filter_masks(path, revision):
    """Materialize saved zones as map-aligned Nav2 occupancy filter masks."""
    path, grid, _, actual = load_map(path)
    if actual != revision:
        raise ValueError('地图已变化，无法生成区域过滤掩码')
    document = load_document(path)
    if document['mapRevision'] != revision:
        raise ValueError('区域文件地图版本不匹配，请重新加载区域')
    zones = validate_regions(document['regions'], grid)
    identity = hashlib.sha256((actual + document['revision']).encode()).hexdigest()[:20]
    output = Path.home()/'.cache/fanmao/costmap-filters'/identity
    output.mkdir(parents=True, exist_ok=True)
    width, height, res = grid.info.width, grid.info.height, grid.info.resolution
    keepout = bytearray(width * height)
    speed = bytearray(width * height)
    ox, oy = grid.info.origin.position.x, grid.info.origin.position.y
    angle = yaw(grid.info.origin.orientation)
    c, s = math.cos(angle), math.sin(angle)
    polygons = [data for data in zones.values() if data.get('kind') in ('keepout', 'speed')]
    # Expand zone masks by the measured chassis half-diagonal plus 2 cm
    # clearance, so costmap filtering accounts for the whole 20 x 20 cm base.
    zone_margin = math.sqrt(.1**2 + .1**2) + .02
    for zone in polygons:
        local = [map_xy(grid, x, y) for x, y in zone['polygon']]
        min_col = max(0, math.floor((min(point[0] for point in local)-zone_margin)/res))
        max_col = min(width-1, math.floor((max(point[0] for point in local)+zone_margin)/res))
        min_row = max(0, math.floor((min(point[1] for point in local)-zone_margin)/res))
        max_row = min(height-1, math.floor((max(point[1] for point in local)+zone_margin)/res))
        for row in range(min_row, max_row+1):
            my = (row + .5) * res
            for col in range(min_col, max_col+1):
                mx = (col + .5) * res
                wx, wy = ox + c*mx - s*my, oy + s*mx + c*my
                inside = contains(zone['polygon'], wx, wy)
                if not inside:
                    for a, b in zip(zone['polygon'], zone['polygon'][1:]+zone['polygon'][:1]):
                        dx, dy = b[0]-a[0], b[1]-a[1]
                        length2 = dx*dx+dy*dy
                        t = max(0.0, min(1.0, ((wx-a[0])*dx+(wy-a[1])*dy)/length2))
                        if (wx-(a[0]+t*dx))**2+(wy-(a[1]+t*dy))**2 <= zone_margin**2:
                            inside = True
                            break
                if not inside: continue
                index = row*width + col
                if zone['kind'] == 'keepout':
                    keepout[index] = 100
                elif not keepout[index]:
                    limit = int(zone.get('speedPercent', 50))
                    speed[index] = min(speed[index], limit) if speed[index] else limit
    def save_mask(name, values):
        pgm = output/f'{name}.pgm'
        # PGM scanlines run from the top row; OccupancyGrid data runs bottom-up.
        pixels = bytes(255-round(value*2.55) for row in range(height-1, -1, -1)
                       for value in values[row*width:(row+1)*width])
        temporary = pgm.with_suffix('.pgm.tmp')
        temporary.write_bytes(f'P5\n{width} {height}\n255\n'.encode() + pixels)
        temporary.replace(pgm)
        yaml_path = output/f'{name}.yaml'
        origin = grid.info.origin.position
        origin_yaw = yaw(grid.info.origin.orientation)
        yaml_path.write_text(
            f'image: {name}.pgm\nmode: scale\nresolution: {res:.12g}\n'
            f'origin: [{origin.x:.12g}, {origin.y:.12g}, {origin_yaw:.12g}]\n'
            # Unlike the room map, mask cells encode percentages directly.
            # Trinary thresholds would stretch 50% into 72% in scale mode.
            'negate: 0\noccupied_thresh: 1.0\nfree_thresh: 0.0\n', encoding='utf-8')
        return str(yaml_path)
    return save_mask('keepout-mask', keepout), save_mask('speed-mask', speed), document['revision']


from fanmao_navigation.visualization import NavigationVisualization, bounded_path
from fanmao_inspection.route import RouteExecution


class Navigation(RouteExecution):
    check_route_version = staticmethod(check_route_version)
    def __init__(self, node, root):
        self.node, self.root = node, root
        self.visualization = NavigationVisualization()
        self.status, self.error = 'idle', ''
        self.path = self.grid = self.revision = self.signature = None
        self.map_matches = False
        self.started_wall = self.stage_at = 0.0
        self.confirmed = False
        self.seed_at = 0.0
        self.reset_auto()
        self.pose = self.amcl = None
        self.amcl_at = 0.0
        self.amcl_error = ''
        self.localization_scan_at = self.navigation_scan_at = 0.0
        self.failure_reason = ''
        self.waiting = False
        self.wait_goals = set()
        self.scans = deque(maxlen=12)
        self.scan_points, self.plan = [], []
        self.view_at = self.graph_at = self.heartbeat_at = self.desktop_at = self.nomotion_at = 0.0
        self.guard_at, self.guard_enabled = 0.0, False
        self.active_goals = set()
        self.task = None
        self.route_goals = []
        self.route_index = 0
        self.route_repeat = 1
        self.route_cycle = 0
        self.route_dwell_until = 0.0
        self.route_dwell_remaining = 0.0
        self.route_pause_pending = False
        self.filter_revision = None
        self.deadline = 0.0
        self.cancel_at = 0.0
        self.cancel_outcome = 'cancelled'
        self.lock = None
        self.session_lock = None
        self.prepared_session = None
        self.recovery_cancel = threading.Event()
        self.recovery_deadline = 0.0
        self.goal_future = self.goal_handle = self.result_future = self.cancel_future = None
        self.enable_future = self.disable_future = None
        self.cancel_sent = False
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix='navigation-files')
        self.job = self.stopping = None
        self.writes = []
        self.lifecycle = {name: (0, 0.0) for name in LIFECYCLE}
        self.life_pending = {}
        self.life_clients = {name: node.create_client(GetState, f'/{name}/get_state') for name in LIFECYCLE}
        self.guard = node.create_client(SetBool, '/fishos/navigation_enable')
        self.global_localize = node.create_client(Empty, '/reinitialize_global_localization')
        self.nomotion = node.create_client(Empty, '/request_nomotion_update')
        self.nomotion_future = None
        self.initial = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 1)
        self.heartbeat = node.create_publisher(Bool, '/fishos/navigation_heartbeat', 1)
        self.action = ActionClient(node, NavigateToPose, '/navigate_to_pose')
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        node.create_subscription(OccupancyGrid, '/map', self.on_map, qos)
        node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', self.on_amcl, 1)
        node.create_subscription(LaserScan, '/fishos/scan_localization',
                                 lambda m: self.on_ready_scan('localization_scan_at', m), qos_profile_sensor_data)
        node.create_subscription(LaserScan, '/fishos/scan_navigation',
                                 lambda m: self.on_ready_scan('navigation_scan_at', m), qos_profile_sensor_data)
        node.create_subscription(Log, '/rosout', self.on_ros_log, 100)
        node.create_subscription(GoalStatusArray, '/wait/_action/status', self.on_wait, qos)
        node.create_subscription(Bool, '/fishos/navigation_enabled', self.on_guard, 1)
        node.create_subscription(GoalStatusArray, '/navigate_to_pose/_action/status', self.on_status, qos)
        node.create_subscription(NavPath, '/plan', self.on_plan, 1)
        node.create_subscription(NavPath, '/lookahead_collision_arc', self.on_local_path, qos_profile_sensor_data)
        self.history_path = Path(os.environ.get('FANMAO_TASKS_FILE', str(Path.home()/'.local/share/fanmao'/f"navigation-{os.environ.get('ROS_DOMAIN_ID', '0')}.json")))
        self.history, self.history_error = [], ''
        try:
            if self.history_path.exists():
                data = json.loads(self.history_path.read_text())
                if not isinstance(data, list) or len(data) > 50 or any(not isinstance(t, dict) for t in data):
                    raise ValueError('历史记录格式无效')
                self.history = data
                for item in self.history:
                    if item.get('status') not in TERMINAL:
                        item.update(status='interrupted', message='客户端上次退出时任务未结束；不会自动恢复', endedAt=time.time()*1000)
        except Exception as exc:
            self.history_error = f'历史记录无法读取，原文件保留：{exc}'

    @property
    def active(self):
        return self.status != 'idle'

    @property
    def task_active(self):
        return self.task is not None and self.task['status'] not in TERMINAL

    def log_history(self):
        if not self.task: return
        self.history = [copy.deepcopy(self.task)] + [t for t in self.history if t.get('id') != self.task['id']]
        self.history = self.history[:50]
        if self.history_error: return
        self.writes.append(self.worker.submit(self.write_history, copy.deepcopy(self.history)))

    def write_history(self, data):
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile('w', dir=self.history_path.parent, delete=False) as output:
                temporary = Path(output.name)
                json.dump(data, output, ensure_ascii=False, allow_nan=False)
                output.flush(); os.fsync(output.fileno())
            os.replace(temporary, self.history_path)
        finally:
            if temporary: temporary.unlink(missing_ok=True)

    def on_map(self, msg):
        if self.signature and self.active and self.status != 'preparing':
            self.map_matches = map_signature(msg) == self.signature

    def on_amcl(self, msg):
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec/1e9
        if self.status == 'idle' or stamp < max(self.started_wall, self.seed_at) or msg.header.frame_id != 'map': return
        p, q, covariance = msg.pose.pose.position, msg.pose.pose.orientation, msg.pose.covariance
        # ROS covariance is a numpy array, unlike JSON input numbers.
        # AMCL's variance subtraction can produce -1e-14 at convergence.
        # Accept round-off only, never a genuinely negative/high/nonfinite value.
        if not all(math.isfinite(v) for v in (p.x, p.y, *covariance)) or not all(-1e-10 <= covariance[i] <= .25 for i in (0, 7, 35)):
            self.amcl = None
            self.amcl_error = 'AMCL 定位协方差无效或不确定度过大，请重新核对定位'
            return
        try: heading = yaw(q)
        except ValueError: self.amcl = None; return
        self.amcl = dict(x=p.x, y=p.y, yaw=heading)
        self.amcl_at = stamp
        self.amcl_error = ''
        if self.status == 'localizing' and self.auto_status in ('searching', 'review'):
            if self.auto_samples:
                last = self.auto_samples[-1]
                angle = math.atan2(math.sin(heading-last[3]), math.cos(heading-last[3]))
                if math.hypot(p.x-last[1], p.y-last[2]) > .20 or abs(angle) > .20:
                    self.auto_samples.clear()
                    if self.auto_status == 'review': self.auto_deadline = time.monotonic()+30
                    self.auto_status = 'searching'
            if not self.auto_samples or stamp > self.auto_samples[-1][0]:
                self.auto_samples.append((stamp, p.x, p.y, heading))

    def on_guard(self, msg):
        self.guard_enabled, self.guard_at = msg.data, time.monotonic()

    def on_ready_scan(self, field, msg):
        if any(math.isfinite(r) and msg.range_min <= r <= msg.range_max for r in msg.ranges):
            setattr(self, field, msg.header.stamp.sec+msg.header.stamp.nanosec/1e9)

    def on_ros_log(self, msg):
        # Humble exposes Log.WARN as a byte constant, but received level is int.
        if not self.task_active or msg.level < 30:
            return
        stamp = msg.stamp.sec+msg.stamp.nanosec/1e9
        if stamp < self.task['startedAt']/1000 or msg.name not in ('planner_server', 'controller_server', 'bt_navigator'):
            return
        text = msg.msg.lower()
        if 'transform' in text or ' tf ' in text:
            self.failure_reason = '导航坐标变换不可用或超时，请检查定位与设备时间同步'
        elif msg.name == 'planner_server' and any(word in text for word in ('failed', 'outside', 'occupied', 'no valid')):
            self.failure_reason = '无法规划可行路线；目标或通道可能被障碍占用，请移开障碍或更换目标'
            self.plan = []
            self.task['distance'] = None
        elif msg.name == 'controller_server' and any(word in text for word in ('no valid', 'failed', 'patience exceeded')):
            self.failure_reason = '局部避障无法继续或小车未能前进，请检查附近障碍与底盘响应'

    def on_wait(self, msg):
        if not self.task_active or self.task['status'] not in ('sending', 'running'):
            return
        active = []
        for item in msg.status_list:
            stamp = item.goal_info.stamp.sec+item.goal_info.stamp.nanosec/1e9
            if item.status == 2 and stamp >= self.task['startedAt']/1000:
                active.append(bytes(item.goal_info.goal_id.uuid))
        if active:
            self.waiting = True
            self.plan = []
            self.task['distance'] = None
            self.wait_goals.update(active)
            self.task['recoveries'] = max(self.task['recoveries'], len(self.wait_goals))
            self.task['message'] = f'路线暂时受阻，停车等待 3 秒后重新规划（第 {len(self.wait_goals)}/3 次）'
        elif self.waiting:
            self.waiting = False
            self.task['message'] = '等待结束，正在重新规划路线'

    def on_status(self, msg):
        self.active_goals = {bytes(item.goal_info.goal_id.uuid) for item in msg.status_list if item.status in (1, 2, 3)}

    def on_plan(self, msg):
        stamp = msg.header.stamp.sec+msg.header.stamp.nanosec/1e9
        if self.task_active and msg.header.frame_id == 'map' and stamp >= self.task['startedAt']/1000:
            points = [[p.pose.position.x, p.pose.position.y] for p in msg.poses]
            if all(all(finite(v) for v in p) for p in points):
                self.plan = bounded_path(points)
                self.visualization.plan(self.plan, time.time())
                if self.plan and self.task['status'] == 'running':
                    self.waiting = False
                    self.task['message'] = '正在导航'

    def on_local_path(self, msg):
        # RPP publishes its collision-check prediction in the costmap frame (odom).
        # Transform at the message timestamp, never overlay odom/base XY as map XY.
        stamp = msg.header.stamp.sec+msg.header.stamp.nanosec/1e9
        if (not self.task_active or self.task['status'] != 'running' or self.waiting
                or not 0 <= time.time()-stamp <= 1. or stamp < self.task['startedAt']/1000):
            return
        points = bounded_path([[p.pose.position.x, p.pose.position.y] for p in msg.poses], 160)
        if not points or not msg.header.frame_id:
            self.visualization.local([], stamp)
            return
        if msg.header.frame_id != 'map':
            try:
                tf = self.node.mapping.buffer.lookup_transform('map', msg.header.frame_id, Time.from_msg(msg.header.stamp))
                t, angle = tf.transform.translation, yaw(tf.transform.rotation)
                c, s = math.cos(angle), math.sin(angle)
                points = [[t.x+c*x-s*y, t.y+s*x+c*y] for x, y in points]
            except (TransformException, ValueError):
                self.visualization.local([], stamp)
                return
        self.visualization.local(points, stamp)

    def sensor_error(self):
        if not self.node.connected: return '请先连接设备'
        if not self.node.sensor_state('odom')['fresh'] or not self.node.sensor_state('scan')['fresh']:
            return '里程计或雷达数据缺失、无效或过期'
        return ''

    def localization_error(self):
        error = self.sensor_error()
        if error: return error
        if not self.map_matches: return '等待已加载地图与所选地图指纹一致'
        if self.auto_status not in ('idle', 'review'): return self.auto_message
        if not self.seed_at: return '请在地图上设置小车实际初始位置和朝向'
        if not self.amcl or not -0.1 <= time.time()-self.amcl_at <= 3:
            if self.amcl_error: return self.amcl_error
            if not -0.1 <= time.time()-self.localization_scan_at <= .6:
                return '定位雷达未就绪或已过期，请检查雷达至里程计的坐标变换'
            return '等待可信且新鲜的 AMCL 定位数据；定位尚未持续更新'
        if not self.pose or not self.scan_points: return '等待地图坐标变换与激光叠加就绪'
        return ''

    def ready_error(self):
        if self.status != 'ready': return '导航环境尚未就绪'
        error = self.localization_error()
        if error: return error
        if not -0.1 <= time.time()-self.navigation_scan_at <= .6:
            return '导航雷达数据未就绪或已过期，请检查地图至雷达的坐标变换'
        if not self.confirmed: return '请核对激光与地图对齐，并确认定位'
        if self.node.nearest is None or self.node.nearest < MIN_CLEARANCE:
            return f'雷达近点小于 {MIN_CLEARANCE:.2f} m，请检查周围障碍'
        if any(value != 3 or time.monotonic()-at > 4 for value, at in self.lifecycle.values()):
            return '定位或导航节点未激活/无响应'
        for topic in ('/keepout_filter_mask', '/keepout_costmap_filter_info',
                      '/speed_filter_mask', '/speed_costmap_filter_info'):
            if self.node.count_publishers(topic) < 1 or self.node.count_subscribers(topic) < 1:
                return f'Nav2 区域过滤器尚未就绪：{topic}，速度输出保持锁定'
        if time.monotonic()-self.guard_at > 0.6 or not self.guard.service_is_ready(): return '速度守护服务无响应'
        if not self.action.server_is_ready(): return '导航 Action 不可用'
        if any(p.node_name != 'fishos_velocity_guard' or p.node_namespace != '/' for p in self.node.get_publishers_info_by_topic('/cmd_vel')):
            return '发现其他速度控制程序，请先退出'
        if any(p.node_name != self.node.get_name() for p in self.node.get_publishers_info_by_topic('/fishos/navigation_heartbeat')):
            return '存在其他导航客户端'
        return ''

    def start(self, params):
        if self.active or self.stopping: raise ValueError('请先关闭当前导航环境')
        if time.monotonic()-self.node.connected_at < 2: raise ValueError('请等待设备发现完成')
        if self.node.mapping.active or self.node.mapping.child: raise ValueError('请先结束 SLAM 建图')
        error = self.sensor_error()
        if error: raise ValueError(error)
        if not self.node.pose or abs(self.node.pose['linear']) > .01 or abs(self.node.pose['angular']) > .03:
            raise ValueError('请先停车，再启动定位')
        lock_path = Path.home()/'.cache/fishos'/f"navigation-session-{os.environ.get('ROS_DOMAIN_ID', '0')}.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock = lock_path.open('a')
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            lock.close()
            raise ValueError('另一个客户端正在管理定位导航环境，请在该客户端关闭后重试')
        self.session_lock = lock
        self.prepared_session = None
        self.recovery_cancel = threading.Event()
        self.node.stop('切换到定位导航，遥控已锁定')
        self.status, self.error, self.confirmed = 'preparing', '', False
        self.map_matches, self.pose, self.amcl, self.seed_at = False, None, None, 0.0
        self.filter_revision = None
        self.reset_auto('waiting' if params.get('autoLocalize') is True else 'idle')
        self.scan_points, self.plan = [], []
        self.visualization.reset()
        self.lifecycle = {name: (0, 0.0) for name in LIFECYCLE}
        self.node.log('正在检查导航环境，自动清理本项目遗留的定位导航进程')
        self.job = ('start', self.worker.submit(self.prepare_session, params.get('path'), params.get('mapRevision'), self.recovery_cancel))

    def prepare_session(self, path, revision, cancelled):
        result = read_session(path, revision)
        cleaned = recover_abandoned(self.root, os.environ.get('ROS_DOMAIN_ID', '0'), cancelled.is_set)
        if cleaned: self.node.log('已自动清理遗留进程：' + ', '.join(cleaned))
        if cancelled.is_set(): raise ValueError('导航启动已取消')
        keepout_mask, speed_mask, region_revision = write_filter_masks(path, revision)
        return (*result, keepout_mask, speed_mask, region_revision)

    def startup_conflicts(self):
        names = [f'{ns.rstrip("/")}/{name}' for name, ns in self.node.get_node_names_and_namespaces() if name in CONFLICT_NODES]
        names += self.node.conflicts()
        names += [f'{p.node_namespace.rstrip("/")}/{p.node_name}（发布 /map）' for p in self.node.get_publishers_info_by_topic('/map')]
        return sorted(set(names))

    def poll_prepared_session(self, now):
        if self.status != 'preparing' or self.prepared_session is None: return
        conflicts = self.startup_conflicts()
        if conflicts:
            if now >= self.recovery_deadline:
                self.prepared_session = None
                self.status, self.error = 'error', '仍有其他程序占用定位导航环境：' + ', '.join(conflicts) + '。已保留这些节点，请在原程序退出后关闭本导航环境并重试。'
            return
        error = self.sensor_error()
        if not error and (not self.node.pose or abs(self.node.pose['linear']) > .01 or abs(self.node.pose['angular']) > .03):
            error = '请先停车，再启动定位'
        if error:
            self.prepared_session = None
            self.status, self.error = 'error', error
            return
        (self.path, self.grid, self.revision, self.signature, self.keepout_mask,
         self.speed_mask, self.filter_revision) = self.prepared_session
        self.prepared_session = None
        self.status, self.started_wall, self.stage_at = 'starting_localization', time.time(), now
        self.node.mapping.buffer.clear()
        try:
            self.node.start_service('localization', ['bash', str(self.root/'scripts/start-localization.sh'), str(self.path), 'rviz:=false'])
        except Exception as exc:
            self.status, self.error = 'error', f'定位启动失败：{exc}'

    def reset_auto(self, status='idle'):
        self.auto_status = status
        self.auto_message = '等待定位服务和传感器就绪，小车保持静止' if status == 'waiting' else ''
        self.auto_deadline = self.auto_quiet_since = 0.0
        self.auto_future = None
        self.auto_samples = deque(maxlen=6)

    def auto_localize(self):
        if self.status != 'localizing' or self.task_active:
            raise ValueError('仅在定位阶段可以重试自动定位；请先关闭已有导航环境')
        if self.auto_status in ('waiting', 'requesting', 'searching'):
            raise ValueError('自动定位正在进行，请等待结果或手动标注')
        self.reset_auto('waiting')
        self.confirmed, self.seed_at, self.amcl, self.pose = False, 0.0, None, None
        self.scan_points = []

    def auto_readiness(self, now):
        error = self.sensor_error()
        if error: return error
        if not self.map_matches: return '等待加载正确地图'
        if not all(state == 3 and now-at < 4 for state, at in
                   (self.lifecycle[n] for n in ('map_server', 'amcl'))):
            return '等待地图与 AMCL 服务激活'
        pose = self.node.pose
        if (not pose or not all(math.isfinite(pose[k]) for k in ('linear', 'angular'))
                or abs(pose['linear']) > .01 or abs(pose['angular']) > .02):
            return '请保持小车静止'
        names = {name for name, _ in self.node.get_node_names_and_namespaces()}
        if names & {'controller_server', 'planner_server', 'bt_navigator', 'behavior_server', 'fishos_velocity_guard',
                    'cartographer_node', 'slam_toolbox'} or any(
                self.node.count_publishers(topic) for topic in ('/cmd_vel', '/fishos/cmd_vel_nav')):
            return '检测到建图、导航或速度控制程序，请先退出'
        if not self.scans: return '等待激光数据'
        try:
            transform = self.node.mapping.buffer.lookup_transform('odom', self.scans[-1].header.frame_id, Time())
            stamp = transform.header.stamp
            if not -.1 <= time.time()-(stamp.sec+stamp.nanosec/1e9) < .6:
                return '等待新鲜的雷达至里程计坐标变换'
        except TransformException:
            return '等待雷达至里程计坐标变换'
        return ''

    def poll_auto(self, now):
        if self.status != 'localizing' or self.auto_status in ('idle', 'failed'): return
        if not self.auto_deadline: self.auto_deadline = now+30
        if self.auto_status == 'waiting':
            reason = self.auto_readiness(now)
            if reason:
                self.auto_quiet_since = 0.0
                self.auto_message = reason
            else:
                if not self.auto_quiet_since: self.auto_quiet_since = now
                self.auto_message = '小车静止，等待全局定位服务'
                if now-self.auto_quiet_since >= 1 and self.global_localize.service_is_ready():
                    self.confirmed, self.seed_at, self.amcl, self.pose = False, 0.0, None, None
                    self.scan_points, self.auto_samples = [], deque(maxlen=6)
                    try:
                        self.auto_future = self.global_localize.call_async(Empty.Request())
                    except Exception as exc:
                        self.status, self.error = 'error', f'自动定位请求异常，请关闭导航环境后重试：{exc}'
                        self.auto_status, self.auto_message = 'failed', self.error
                        return
                    self.auto_status, self.auto_deadline = 'requesting', now+5
                    self.auto_message = '正在请求全局定位，小车不会自动运动'
                    self.node.log(self.auto_message)
                    return
        elif self.auto_status == 'requesting':
            if self.auto_future.done():
                try:
                    if self.auto_future.result() is None: raise ValueError('服务未返回结果')
                except Exception as exc:
                    self.status, self.error = 'error', f'自动定位响应异常，请关闭导航环境后重试：{exc}'
                    self.auto_status, self.auto_message = 'failed', self.error
                    return
                self.auto_future = None
                self.seed_at, self.amcl, self.pose = time.time(), None, None
                self.auto_status, self.auto_deadline = 'searching', now+30
                self.auto_message = '正在估计位置；结果仍需核对，可改为手动标注'
                return
            if now >= self.auto_deadline:
                # The server may still reset AMCL later. Never let a manual seed or
                # retry race an unacknowledged reset; closing kills the owned server.
                self.status, self.error = 'error', '自动定位服务响应超时，请关闭导航环境后重试'
                self.auto_status, self.auto_message = 'failed', self.error
                return
        else:
            reason = self.auto_readiness(now)
            samples = self.auto_samples
            stable = (not reason and self.amcl and -.1 <= time.time()-self.amcl_at < 3
                      and self.pose and self.scan_points and len(samples) >= 3
                      and samples[-1][0]-samples[0][0] >= 1
                      and all(math.hypot(p[1]-samples[0][1], p[2]-samples[0][2]) <= .20
                              and abs(math.atan2(math.sin(p[3]-samples[0][3]),
                                                math.cos(p[3]-samples[0][3]))) <= .20 for p in samples))
            if stable:
                self.auto_status = 'review'
                self.auto_message = '已得到位置估计，待核对小车朝向及激光与墙面是否对齐'
                return
            if self.auto_status == 'review':
                self.auto_status, self.auto_deadline = 'searching', now+30
            if reason or not self.amcl:
                self.auto_samples.clear()
            self.auto_message = reason or '位置估计尚不稳定，可等待或手动设置初始位置'
        if now >= self.auto_deadline:
            self.auto_status = 'failed'
            self.auto_message = '自动定位未能确定位置，可重试或手动设置初始位置'
            self.seed_at, self.amcl, self.pose = 0.0, None, None
            self.scan_points = []
            self.node.log(self.auto_message)

    def initial_pose(self, value):
        if self.status not in ('localizing', 'ready') or self.task_active: raise ValueError('请等待定位启动，并先结束导航任务')
        if self.auto_status in ('waiting', 'requesting'): raise ValueError('请等待自动定位初始化完成后再手动标注')
        error = self.sensor_error()
        if error: raise ValueError(error)
        if not self.node.pose or abs(self.node.pose['linear']) > .01 or abs(self.node.pose['angular']) > .03: raise ValueError('请先停车再设置初始位置')
        pose = checked_pose(value)
        check_target(self.grid, pose['x'], pose['y'], label='初始位置')
        if self.initial.get_subscription_count() < 1: raise ValueError('定位服务尚未接收初始位置')
        self.reset_auto()
        self.visualization.reset()
        self.plan = []
        self.confirmed, self.amcl, self.seed_at = False, None, time.time()
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id, msg.header.stamp = 'map', self.node.get_clock().now().to_msg()
        msg.pose.pose.position.x, msg.pose.pose.position.y = pose['x'], pose['y']
        msg.pose.pose.orientation.z, msg.pose.pose.orientation.w = math.sin(pose['yaw']/2), math.cos(pose['yaw']/2)
        msg.pose.covariance[0] = msg.pose.covariance[7] = .15**2
        msg.pose.covariance[35] = .20**2
        self.initial.publish(msg)
        self.node.log('已发送初始位置，请核对激光与地图对齐')

    def confirm(self):
        if self.status not in ('localizing', 'ready') or self.task_active: raise ValueError('当前不能确认定位')
        error = self.localization_error()
        if error: raise ValueError(error)
        if not self.node.pose or abs(self.node.pose['linear']) > .01 or abs(self.node.pose['angular']) > .03:
            raise ValueError('请先停车再确认定位')
        self.confirmed = True
        if self.status == 'localizing':
            self.status, self.stage_at = 'starting_navigation', time.monotonic()
            self.node.start_service('navigation', ['bash', str(self.root/'scripts/start-navigation.sh'), 'rviz:=false',
                                                   f'keepout_mask:={self.keepout_mask}', f'speed_mask:={self.speed_mask}'])
        self.node.log('用户已确认地图、激光和现场位置一致')

    def submit(self, params):
        if self.task_active or self.job: raise ValueError('已有任务正在处理，请先取消并等待结束')
        if abs(time.time()*1000-params.get('sentAt', 0)) > 1000: raise ValueError('导航请求已过期，请重新下发')
        error = self.ready_error()
        if error: raise ValueError(error)
        if params.get('revision') != self.filter_revision:
            raise ValueError('区域文件在导航启动后已变化；请关闭并重新启动导航环境，使禁行区和限速区更新')
        if self.guard_enabled or self.active_goals: raise ValueError('已有其他导航任务或速度输出已启用，请先在原客户端停止')
        timeout = params.get('timeout', 180)
        if not finite(timeout) or not 10 <= timeout <= 1800: raise ValueError('任务超时应为 10～1800 秒')
        route = 'waypoints' in params
        total_timeout = params.get('totalTimeout', 3600) if route else timeout
        if not finite(total_timeout) or not 10 <= total_timeout <= 86400:
            raise ValueError('巡航总时限须为 10～86400 秒')
        repeat = params.get('repeat', 1)
        route_name = params.get('routeName', '')
        route_id = params.get('routeId', '')
        if not isinstance(route_id, str) or len(route_id) > 100:
            raise ValueError('巡航路线标识无效')
        if route and (not isinstance(route_name, str) or len(route_name) > 48
                      or any(ord(char) < 32 for char in route_name)):
            raise ValueError('巡航路线名称无效')
        if route and (type(repeat) is not int or not 1 <= repeat <= 100):
            raise ValueError('巡航重复次数须为 1～100 次')
        lock_path = Path.home()/'.cache/fishos'/f"navigation-{os.environ.get('ROS_DOMAIN_ID','0')}.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = lock_path.open('a')
        try: fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close(); self.lock = None
            raise ValueError('其他客户端正在执行导航任务')
        self.route_goals, self.route_index, self.route_cycle, self.route_dwell_until = [], 0, 0, 0.0
        self.route_repeat = int(repeat) if route else 1
        self.route_pause_pending = self.route_in_dwell = False
        self.route_dwell_remaining = 0.0
        self.route_clock_at = time.monotonic()
        self.station_deadline = self.route_clock_at + timeout
        self.station_started = self.route_clock_at
        self.route_attempt = 0
        self.route_revision = params.get('revision')
        self.cancel_photo()
        self.task = dict(mapRevision=self.revision, id=uuid.uuid4().hex, name=params.get('routeName') or params.get('regionName') or '临时目标', mapPath=str(self.path),
                         status='preparing', target=None, timeout=timeout, startedAt=time.time()*1000,
                         endedAt=None, distance=None, elapsed=0., recoveries=0, message='正在验证地图与目标',
                         routeLength=len(params.get('waypoints', [])) if route else 0,
                         waypointIndex=0, routeCycle=0, routeRepeat=self.route_repeat,
                         routeName=route_name, routeId=route_id, totalTimeout=total_timeout, pausedSeconds=0.,
                         stations=[], stationResults=[], dwellRemaining=0.)
        self.visualization.reset(self.task['id'])
        self.deadline = time.monotonic()+total_timeout
        self.goal_future = self.goal_handle = self.result_future = self.cancel_future = None
        self.enable_future = self.disable_future = None
        self.cancel_sent = False
        self.plan = []
        self.failure_reason, self.waiting, self.wait_goals = '', False, set()
        self.job = ('route' if route else 'goal',
                    self.worker.submit(resolve_route if route else resolve_target,
                                       copy.deepcopy(params), self.path, self.revision))
        self.log_history()
        return self.task['id']

    def enable_route(self):
        self.task.update(status='enabling', message='正在启用导航输出')
        self.enable_future = self.guard.call_async(SetBool.Request(data=True))
        self.log_history()


    def disable(self):
        if self.guard.service_is_ready() and (self.disable_future is None or self.disable_future.done()):
            self.disable_future = self.guard.call_async(SetBool.Request(data=False))

    def cancel(self, reason='用户取消导航', outcome='cancelled'):
        if not self.task_active: return
        self.cancel_photo()
        if self.task['status'] != 'cancelling':
            self.cancel_at, self.cancel_outcome = time.monotonic(), outcome
            self.task.update(status='cancelling', message=reason)
            self.log_history()
        self.disable()

    def finish(self, outcome, message):
        if not self.task_active: return
        self.cancel_photo()
        if outcome == 'route_blocked':
            self.block_route(message)
            return
        self.disable()
        if outcome == 'succeeded':
            # Nav2 feedback is remaining path length and may be older than the
            # arrival result. Store geometric error to the requested target.
            pose, target = self.pose, self.task.get('target')
            self.task['distance'] = (math.hypot(pose['x']-target['x'], pose['y']-target['y'])
                                     if isinstance(pose, dict) and isinstance(target, dict)
                                     and all(finite(p.get(k)) for p in (pose, target) for k in ('x', 'y'))
                                     else None)
        if self.task.get('stationResults') and self.task['stationResults'][-1]['outcome'] == 'skipped':
            self.task['distance'] = None
        self.task.update(status=outcome, message=message, endedAt=time.time()*1000,
                         elapsed=(time.time()*1000-self.task['startedAt'])/1000)
        self.log_history()
        if self.lock: self.lock.close(); self.lock = None
        self.node.log(message)











    def send_route_waypoint(self):
        goal = self.route_goals[self.route_index]
        self.failure_reason, self.waiting, self.wait_goals = '', False, set()
        self.cancel_sent = False
        self.cancel_future = self.result_future = None
        self.route_attempt += 1
        self.task.update(name=self.task['routeName'] or '巡航路线',
                         target=goal['target'], waypointIndex=self.route_index + 1,
                         routeCycle=self.route_cycle + 1, status='sending', distance=None,
                         message=f"正在前往 {self.route_index + 1}/{len(self.route_goals)} · {goal['name']}")
        pose = PoseStamped()
        pose.header.frame_id, pose.header.stamp = 'map', self.node.get_clock().now().to_msg()
        target = goal['target']
        pose.pose.position.x, pose.pose.position.y = target['x'], target['y']
        pose.pose.orientation.z, pose.pose.orientation.w = math.sin(target['yaw']/2), math.cos(target['yaw']/2)
        identity, attempt = self.task['id'], self.route_attempt
        self.goal_future = self.action.send_goal_async(
            NavigateToPose.Goal(pose=pose), feedback_callback=lambda m: self.feedback(identity, m)
            if self.route_attempt == attempt else None)
        self.log_history()



    def stop(self):
        if self.stopping: return
        self.recovery_cancel.set()
        self.prepared_session = None
        self.cancel('关闭导航环境', 'cancelled')
        self.confirmed = False
        self.status = 'stopping'
        self.reset_auto()
        self.seed_at = 0.0
        children = [self.node.children[n] for n in ('navigation', 'localization') if n in self.node.children]
        self.stopping = self.worker.submit(self.node.terminate_processes, children)

    def disconnected(self):
        self.visualization.reset()
        self.recovery_cancel.set()
        self.prepared_session = None
        if self.session_lock: self.session_lock.close(); self.session_lock = None
        self.finish('interrupted', '设备或客户端已断开，任务不会自动恢复')
        self.reset_auto()
        self.seed_at = 0.0
        self.status, self.confirmed, self.pose, self.amcl = 'idle', False, None, None
        self.amcl_error = ''
        self.localization_scan_at = self.navigation_scan_at = 0.0
        self.scan_points, self.plan = [], []
        self.goal_future = self.goal_handle = self.result_future = None

    def feedback(self, identity, msg):
        if not self.task_active or self.task['id'] != identity or self.task['status'] != 'running': return
        f = msg.feedback
        if self.plan and finite(f.distance_remaining): self.task['distance'] = max(0., f.distance_remaining)
        self.task['recoveries'] = max(self.task['recoveries'], f.number_of_recoveries)

    def reap_late_requests(self):
        """Drain replies that arrived after the cancellation deadline."""
        if self.task_active: return
        if self.enable_future and self.enable_future.done():
            self.enable_future = None
            self.disable()
        if self.goal_future and self.goal_future.done():
            future, self.goal_future = self.goal_future, None
            self.disable()
            try:
                handle = future.result()
                if handle.accepted: handle.cancel_goal_async()
            except Exception as exc:
                self.node.log(f'迟到的导航响应：{exc}')

    def poll_view(self, now):
        self.pose, self.scan_points = None, []
        if not self.active or not self.seed_at or self.sensor_error(): return
        try:
            tf = self.node.mapping.buffer.lookup_transform('map', 'base_footprint', Time())
            stamp = tf.header.stamp.sec+tf.header.stamp.nanosec/1e9
            if not -1.5 <= time.time()-stamp <= 1.5 or stamp < self.seed_at: return
            t, q = tf.transform.translation, tf.transform.rotation
            self.pose = dict(x=t.x, y=t.y, yaw=yaw(q))
            # The newest scan can arrive before its odometry TF. Use the newest
            # transformable scan within the same freshness limit, never latest TF
            # for an old scan (which would misalign the overlay while moving).
            for scan in reversed(self.scans):
                stamp = scan.header.stamp.sec+scan.header.stamp.nanosec/1e9
                if not 0 <= time.time()-stamp <= .6 or stamp < self.seed_at: continue
                try:
                    tf = self.node.mapping.buffer.lookup_transform('map', scan.header.frame_id, Time.from_msg(scan.header.stamp))
                except TransformException: continue
                t, angle = tf.transform.translation, yaw(tf.transform.rotation)
                self.scan_points = [[t.x+r*math.cos(angle+scan.angle_min+i*scan.angle_increment),
                                     t.y+r*math.sin(angle+scan.angle_min+i*scan.angle_increment)]
                                    for i in range(0, len(scan.ranges), max(1, len(scan.ranges)//240))
                                    if math.isfinite(r := scan.ranges[i]) and scan.range_min <= r <= scan.range_max]
                break
        except (TransformException, ValueError): pass

    def poll_lifecycle(self, now):
        for name, (future, sent) in list(self.life_pending.items()):
            if future.done():
                try: self.lifecycle[name] = (future.result().current_state.id, now)
                except Exception: self.lifecycle[name] = (0, now)
                del self.life_pending[name]
            elif now-sent > 3:
                self.life_clients[name].remove_pending_request(future)
                del self.life_pending[name]
                self.lifecycle[name] = (0, now)
        if now-self.graph_at < 1: return
        self.graph_at = now
        for name, client in self.life_clients.items():
            if name not in self.life_pending and client.service_is_ready():
                self.life_pending[name] = (client.call_async(GetState.Request()), now)

    def poll(self):
        now = time.monotonic()
        for future in self.writes[:]:
            if future.done():
                self.writes.remove(future)
                try: future.result()
                except Exception as exc: self.history_error = f'任务历史写入失败：{exc}'
        if self.job and self.job[1].done():
            kind, future = self.job
            self.job = None
            try:
                value = future.result()
                if kind == 'start' and self.status == 'preparing':
                    self.prepared_session = value
                    self.recovery_deadline = now + 8
                elif kind in ('route_retry', 'route_skip', 'route_resume') and self.task_active and self.task['status'] in ('paused', 'route_blocked'):
                    self.complete_route_check(kind)
                elif kind in ('goal', 'route') and self.task_active and self.task['status'] == 'preparing':
                    error = self.ready_error()
                    if error: raise ValueError(error)
                    if now-self.desktop_at > .6: raise ValueError('桌面控制心跳中断')
                    if kind == 'route':
                        self.route_goals = value
                        self.route_index = self.route_cycle = 0
                        goal = self.route_goals[0]
                        self.task.update(name=self.task['routeName'] or '巡航路线', stations=copy.deepcopy(value), target=goal['target'],
                                         status='enabling', message='巡航路线已校验，正在启用导航输出',
                                         waypointIndex=1, routeCycle=1)
                    else:
                        self.task.update(name=value[0], target=value[1], status='enabling', message='正在启用导航输出')
                    self.enable_future = self.guard.call_async(SetBool.Request(data=True))
            except Exception as exc:
                if kind in ('goal', 'route'): self.finish('failed', str(exc))
                elif kind in ('route_retry', 'route_skip', 'route_resume'):
                    if self.task_active:
                        self.task.update(routeChecking=False, message=str(exc))
                        self.log_history()
                elif self.status not in ('idle', 'stopping'): self.status, self.error = 'error', str(exc)
        self.poll_prepared_session(now)
        if self.stopping and self.stopping.done():
            try: self.stopping.result()
            except Exception as exc: self.error = str(exc)
            self.stopping = None
            for name in ('localization', 'navigation'): self.node.children.pop(name, None)
            self.finish('cancelled', '导航环境已关闭，任务已停止')
            self.disconnected()
        if self.status in ('idle', 'stopping', 'preparing'): return
        self.poll_lifecycle(now)
        if now-self.view_at >= .2:
            self.view_at = now
            self.poll_view(now)
        if self.seed_at and now-self.nomotion_at > 1 and self.nomotion.service_is_ready() and (self.nomotion_future is None or self.nomotion_future.done()):
            self.nomotion_at = now
            self.nomotion_future = self.nomotion.call_async(Empty.Request())
        for name in ('localization', 'navigation'):
            child = self.node.children.get(name)
            if child and child.poll() is not None and self.status != 'error':
                self.status, self.error = 'error', f'{name} 进程退出，请关闭导航环境后重试'
        if self.status in ('starting_localization', 'starting_navigation') and now-self.stage_at > 65:
            self.status, self.error = 'error', '导航环境启动超时，请查看日志并关闭后重试'
        if self.status == 'starting_localization' and self.map_matches and all(self.lifecycle[n][0] == 3 for n in ('map_server', 'amcl')):
            self.status = 'localizing'
        self.poll_auto(now)
        if self.status == 'starting_navigation' and all(s == 3 and now-at < 4 for s, at in self.lifecycle.values()) and self.action.server_is_ready() and now-self.guard_at < .6:
            self.status = 'ready'
        if self.confirmed and self.localization_error(): self.confirmed = False
        if not self.task_active:
            self.reap_late_requests()
            return
        self.task['elapsed'] = (time.time()*1000-self.task['startedAt'])/1000
        phase = self.task['status']
        if self.route_goals:
            self.update_route_clock(now)
            if phase == 'dwell':
                self.task['dwellRemaining'] = max(0., self.route_dwell_until-now)
        if phase != 'cancelling':
            error = self.ready_error()
            if now-self.desktop_at > .6: error = '桌面心跳中断，已请求锁定停车'
            if now >= self.deadline: self.cancel('导航任务超时，已请求停止', 'timed_out')
            elif error: self.confirmed = False; self.cancel(error, 'failed')
            elif self.route_goals and phase in ('sending', 'running') and now >= self.station_deadline:
                self.cancel('本站导航超时，请重试、跳过本站或结束巡航', 'route_blocked')
            elif phase == 'running' and not self.guard_enabled: self.cancel('速度守护已锁定，导航中止', 'failed')
        phase = self.task['status']
        if phase in ('enabling', 'sending', 'running') and now-self.heartbeat_at > .2:
            self.heartbeat_at = now
            self.heartbeat.publish(Bool(data=True))
        if self.enable_future and self.enable_future.done():
            future, self.enable_future = self.enable_future, None
            try:
                response = future.result()
                if not self.task_active or self.task['status'] not in ('enabling', 'pausing'): self.disable()
                elif not response.success: self.cancel(response.message, 'failed')
                elif self.route_pause_pending:
                    self.disable()
                    self.task.update(status='paused', message='巡航已暂停')
                    self.log_history()
                elif self.route_goals:
                    self.send_route_waypoint()
                else:
                    pose = PoseStamped()
                    pose.header.frame_id, pose.header.stamp = 'map', self.node.get_clock().now().to_msg()
                    target = self.task['target']
                    pose.pose.position.x, pose.pose.position.y = target['x'], target['y']
                    pose.pose.orientation.z, pose.pose.orientation.w = math.sin(target['yaw']/2), math.cos(target['yaw']/2)
                    identity = self.task['id']
                    self.goal_future = self.action.send_goal_async(NavigateToPose.Goal(pose=pose), feedback_callback=lambda m: self.feedback(identity, m))
                    self.task.update(status='sending', message='等待导航接收目标')
            except Exception as exc: self.cancel(str(exc), 'failed')
        if self.goal_future and self.goal_future.done():
            future, self.goal_future = self.goal_future, None
            try:
                handle = future.result()
                if not self.task_active:
                    # A late acknowledgement after the cancellation deadline
                    # must never resurrect a terminal task or re-enable output.
                    self.disable()
                    if handle.accepted: handle.cancel_goal_async()
                elif not handle.accepted and self.task['status'] == 'cancelling':
                    self.finish(self.cancel_outcome, self.task['message'])
                elif not handle.accepted and self.route_pause_pending:
                    self.task.update(status='paused', message='Nav2 未接收当前目标，巡航已暂停')
                    self.disable()
                    self.log_history()
                elif not handle.accepted:
                    if self.route_goals: self.block_route('导航目标被拒绝')
                    else: self.finish('failed', '导航目标被拒绝')
                else:
                    self.goal_handle, self.result_future = handle, handle.get_result_async()
                    if self.route_pause_pending:
                        if not self.cancel_sent:
                            self.cancel_sent = True
                            self.cancel_future = handle.cancel_goal_async()
                    elif self.task['status'] != 'cancelling':
                        self.task.update(status='running', message=self.task['message'] if self.waiting else '正在导航')
            except Exception as exc: self.cancel(str(exc), 'failed')
        if self.result_future and self.result_future.done() and self.task_active:
            try:
                code = self.result_future.result().status
                if self.task['status'] == 'cancelling': self.finish(self.cancel_outcome, self.task['message'])
                elif code == 5 and self.route_pause_pending:
                    self.route_pause_pending = False
                    self.goal_handle = self.result_future = self.cancel_future = None
                    self.cancel_sent = False
                    self.disable()
                    self.task.update(status='paused', message='Nav2 已停止当前目标，巡航已暂停；继续后将重新规划当前站点')
                    self.plan = []
                    self.log_history()
                elif code == 4:
                    if self.route_goals:
                        self.route_arrived(now)
                    else:
                        self.poll_view(now)
                        self.finish('succeeded', '已到达目标停车点')
                elif code == 5: self.finish('cancelled', '导航已取消')
                else:
                    reason = self.failure_reason or f'导航服务中止了任务（状态码 {code}），请查看定位与导航日志'
                    if self.task['recoveries']:
                        reason = f'已重试 {self.task["recoveries"]} 次仍未完成：{reason}'
                    if self.route_goals: self.block_route(reason)
                    else: self.finish('failed', reason)
            except Exception as exc: self.finish('failed', str(exc))
        if self.task_active and self.route_goals and self.task['status'] == 'dwell' and now >= self.route_dwell_until:
            error = self.ready_error()
            if error:
                self.cancel(error, 'failed')
            else:
                if not self.guard_enabled and not self.active_goals and self.complete_station_photo(now):
                    self.advance_route()
        if self.task_active and self.task['status'] == 'cancelling':
            if self.goal_handle and not self.cancel_sent:
                self.cancel_sent = True
                self.cancel_future = self.goal_handle.cancel_goal_async()
            if not self.goal_handle and self.goal_future is None and self.enable_future is None and self.job is None and now-self.guard_at < .6 and not self.guard_enabled:
                self.finish(self.cancel_outcome, self.task['message'])
            elif now-self.cancel_at > 8:
                self.status, self.error = 'error', '未收到导航停止确认；速度心跳已撤销，请检查小车并关闭导航环境'
                self.finish('failed', self.error)

    def state(self):
        local_error = self.localization_error() if self.active else '请先启动定位'
        if self.active:
            self.visualization.observe(self.task, self.pose if not local_error else None, time.monotonic(), time.time())
        return dict(status=self.status, error=self.error, autoStatus=self.auto_status, autoMessage=self.auto_message, mapPath=str(self.path) if self.path else None,
                    mapRevision=self.revision, filterRevision=self.filter_revision,
                    confirmed=self.confirmed, pose=self.pose,
                    scanPoints=self.scan_points, path=self.plan,
                    visualization=self.visualization.state(time.time(), self.task_active and self.task['status'] == 'running' and not self.waiting and not local_error),
                    canConfirm=self.status in ('localizing', 'ready') and not self.task_active and not local_error,
                    localizationReason=local_error, canNavigate=not self.task_active and not self.ready_error(),
                    blockReason=self.ready_error(), task=self.task, history=self.history, historyError=self.history_error)

    def close(self):
        self.recovery_cancel.set()
        if self.session_lock: self.session_lock.close(); self.session_lock = None
        if self.lock: self.lock.close(); self.lock = None
        self.worker.shutdown(wait=True, cancel_futures=False)
