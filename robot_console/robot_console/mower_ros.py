"""割草机器人 ROS 2 桥接（mower_ros.py）。

在控制台后端进程内创建一个运行在独立 ROS_DOMAIN_ID（默认 93）上的 rclpy 节点，
与 slam-autonav 仿真（domain 0）完全隔离，避免 /odom、/map、/cmd_vel、/battery_state
等话题冲突。桥接节点聚合割草 SIL 的状态 Topic，并对外提供 Service / Action 调用。

rclpy 与 mower_interfaces 只在 start() 中导入：后端测试和没有安装割草工作空间的环境
仍可正常导入本模块，只有真正访问割草接口时才会启动桥接。
"""
import math
import threading
import time
from collections import deque

LOG_TOPICS = (
    '/odom', '/mower/mission_status', '/mower/coverage_status', '/mower/proximity_status',
    '/mower/navigation_status', '/cmd_vel', '/mower/ground_truth', '/battery_state',
)

SERVICE_NAMES = {
    'control_mission': '/mower/control_mission',
    'plan_coverage': '/mower/plan_coverage',
    'set_battery': '/mower/set_battery',
    'manage_obstacle': '/mower/obstacles/manage',
    'reset_obstacles': '/mower/obstacles/reset',
    'reset_simulation': '/mower/reset_simulation',
    'reset_safety': '/mower/reset_safety',
    'set_obstacle': '/mower/sensors/set_obstacle',
    'set_lidar': '/mower/sensors/set_lidar',
    'set_ultrasonic': '/mower/sensors/set_ultrasonic',
    'set_camera': '/mower/sensors/set_camera',
    'set_rtk': '/mower/sensors/set_rtk',
    'set_localization': '/mower/faults/set_localization',
    'set_perception': '/mower/faults/set_perception',
    'set_voice_enabled': '/mower/voice/set_enabled',
    'test_voice': '/mower/voice/test',
    'stop_voice': '/mower/voice/stop',
}


class MowerRosError(Exception):
    """桥接层错误：错误码与参数由网页按当前语言翻译。"""

    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


def _finite(value):
    """JSON 里不能出现 NaN / Infinity（浏览器 JSON.parse 会失败）。"""
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {k: _finite(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_finite(v) for v in value]
    return value


def _yaw_from_quaternion(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def _odom_pose(message):
    pose = message.pose.pose
    return {
        'x': round(float(pose.position.x), 4), 'y': round(float(pose.position.y), 4),
        'yaw': round(_yaw_from_quaternion(pose.orientation), 4),
        'linear': round(float(message.twist.twist.linear.x), 4),
        'angular': round(float(message.twist.twist.angular.z), 4),
    }


def _downsample_path(message, limit=400):
    """把 nav_msgs/Path 变成最多 limit 个 [x, y] 点，供网页 2D 预览。"""
    poses = message.poses
    count = len(poses)
    if count == 0:
        return []
    step = max(1, int(math.ceil(count / float(limit))))
    points = [[round(float(p.pose.position.x), 3), round(float(p.pose.position.y), 3)]
              for p in poses[::step]]
    last = poses[-1].pose.position
    if points[-1] != [round(float(last.x), 3), round(float(last.y), 3)]:
        points.append([round(float(last.x), 3), round(float(last.y), 3)])
    return points


class MowerBridge:
    """Mower SIL 的 ROS 2 桥接节点（运行在独立的 rclpy Context 中）。"""

    def __init__(self, domain_id=93, service_timeout=8.0, logger=None):
        self.domain_id = int(domain_id)
        self.service_timeout = float(service_timeout)
        self._logger = logger
        self._lock = threading.RLock()
        self._started = False
        self._error = None
        self._ctx = None
        self._node = None
        self._executor = None
        self._thread = None
        self._clients = {}
        self._srv_types = {}
        self._pending = {}
        self._action_client = None
        self._bool_pubs = {}
        self._goal_handle = None
        self._goal_result = None
        self._goal_feedback = None
        self._goal_lock = threading.Lock()
        self._goal_stamp = None
        self._goal_result_event = threading.Event()
        self._goal_result_event.set()
        self._state = self._empty_state()
        self._counts = {name: 0 for name in LOG_TOPICS}
        self._prev_counts = {name: 0 for name in LOG_TOPICS}
        self._rates = {name: 0.0 for name in LOG_TOPICS}
        self._ages = {}
        self._nodes = []

    # ---------------- 生命周期 ----------------

    @staticmethod
    def _empty_state():
        return {
            'mission': None, 'navigation': None, 'safety': None, 'proximity': None,
            'coverage': None, 'metrics': None, 'hardware': None, 'voice_status': None,
            'odom': None, 'ground_truth': None, 'battery': None, 'rtk': None,
            'obstacles': [], 'localization_fault': None, 'perception_fault': None,
            'contact': False, 'voice_events': [], 'mission_plan': [], 'coverage_plan': [],
            'grid': None, 'nodes': [], 'ages': {}, 'rates': {}, 'console_mission': None,
        }

    @property
    def started(self):
        return self._started

    def start(self):
        with self._lock:
            if self._started:
                return
            try:
                self._start_locked()
                self._started = True
                self._error = None
            except Exception as exc:       # 缺少 ROS / mower_interfaces、Context 启动失败等
                self._error = str(exc)
                self._shutdown_locked()
                self._log('error', f'割草 ROS 桥接启动失败：{exc}')
                raise MowerRosError(503, 'mower_bridge_unavailable', reason=str(exc))

    def _start_locked(self):
        import rclpy
        from rclpy.action import ActionClient
        from rclpy.context import Context
        from rclpy.executors import SingleThreadedExecutor
        from rclpy.node import Node
        from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
        from geometry_msgs.msg import PoseStamped
        from nav_msgs.msg import OccupancyGrid, Odometry, Path
        from sensor_msgs.msg import BatteryState, NavSatFix
        from std_msgs.msg import Bool
        from std_srvs.srv import SetBool, Trigger
        from mower_interfaces.action import ExecuteMowingMission
        from mower_interfaces.msg import (
            CoverageStatus, DynamicObstacleArray, HardwareStatus, LocalizationFaultStatus,
            MissionMetrics, MissionStatus, NavigationStatus, PerceptionFaultStatus,
            ProximityStatus, SafetyStatus, VoiceEvent, VoiceStatus,
        )
        from mower_interfaces.srv import (
            ControlMission, ManageObstacle, PlanCoverage, SetBattery,
            SetLocalizationFault, SetPerceptionFault,
        )

        context = Context()
        context.init(domain_id=self.domain_id)
        node = Node('mower_console_bridge', context=context)
        self._srv_types = {
            'control_mission': ControlMission, 'plan_coverage': PlanCoverage,
            'set_battery': SetBattery, 'manage_obstacle': ManageObstacle,
            'reset_obstacles': Trigger, 'reset_simulation': Trigger, 'reset_safety': Trigger,
            'set_obstacle': SetBool, 'set_lidar': SetBool, 'set_ultrasonic': SetBool,
            'set_camera': SetBool, 'set_rtk': SetBool,
            'set_localization': SetLocalizationFault, 'set_perception': SetPerceptionFault,
            'set_voice_enabled': SetBool, 'test_voice': Trigger, 'stop_voice': Trigger,
        }
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        sub = node.create_subscription
        sub(MissionStatus, '/mower/mission_status', self._on_mission, 10)
        sub(NavigationStatus, '/mower/navigation_status', self._on_navigation, 10)
        sub(SafetyStatus, '/mower/safety_status', self._on_safety, 10)
        sub(ProximityStatus, '/mower/proximity_status', self._on_proximity, 10)
        sub(CoverageStatus, '/mower/coverage_status', self._on_coverage, 10)
        sub(MissionMetrics, '/mower/mission_metrics', self._on_metrics, 10)
        sub(HardwareStatus, '/mower/hardware_status', self._on_hardware, latched)
        sub(DynamicObstacleArray, '/mower/dynamic_obstacles', self._on_obstacles, 10)
        sub(VoiceStatus, '/mower/voice/status', self._on_voice_status, 10)
        sub(VoiceEvent, '/mower/voice/event', self._on_voice_event, 20)
        sub(BatteryState, '/battery_state', self._on_battery, 10)
        sub(Odometry, '/odom', self._on_odom, 10)
        sub(Odometry, '/mower/ground_truth', self._on_ground_truth, 10)
        sub(NavSatFix, '/mower/rtk/fix', self._on_rtk, 10)
        sub(LocalizationFaultStatus, '/mower/localization_fault_status', self._on_localization_fault, latched)
        sub(PerceptionFaultStatus, '/mower/perception_fault_status', self._on_perception_fault, latched)
        sub(Bool, '/mower/contact', self._on_contact, 10)
        sub(Path, '/mower/mission_plan', self._on_mission_plan, 10)
        sub(Path, '/mower/coverage_plan', self._on_coverage_plan, 10)
        sub(OccupancyGrid, '/mower/coverage_grid', self._on_coverage_grid, latched)
        # 话题频率计数：其余话题在各自的状态回调里调用 _tick，这里只补 /cmd_vel
        from geometry_msgs.msg import Twist
        node.create_subscription(Twist, '/cmd_vel', lambda _msg: self._tick('/cmd_vel'), 10)
        # 安全输入发布者（急停、碰撞开关、抬起、倾倒）
        self._bool_pubs = {
            topic: node.create_publisher(Bool, topic, 10)
            for topic in ('/emergency_stop', '/bumper', '/mower/lifted', '/mower/tilted')
        }

        self._ctx = context
        self._node = node
        self._executor = SingleThreadedExecutor(context=context)
        self._executor.add_node(node)
        self._action_client = ActionClient(node, ExecuteMowingMission, '/mower/execute_mowing_mission')
        node.create_timer(1.0, self._on_rate_timer)
        node.create_timer(2.0, self._on_nodes_timer)
        thread = threading.Thread(target=self._spin, name='mower-ros-bridge', daemon=True)
        self._thread = thread
        thread.start()

    def _spin(self):
        try:
            self._executor.spin()
        except Exception as exc:           # executor 退出（控制台关闭或 ROS 出错）
            if self._started and self._error is None:
                self._log('warn', f'割草 ROS 桥接线程退出：{exc}')

    def stop(self):
        with self._lock:
            was_started = self._started
            self._started = False
            self._shutdown_locked()
            if was_started:
                self._log('info', '割草 ROS 桥接已停止')

    def _shutdown_locked(self):
        executor, thread, node, context = self._executor, self._thread, self._node, self._ctx
        self._executor = self._thread = self._node = self._ctx = None
        self._action_client = None
        self._bool_pubs = {}
        self._clients = {}
        self._pending = {}
        try:
            if executor is not None:
                executor.shutdown()
        except Exception:
            pass
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=3.0)
        try:
            if node is not None:
                node.destroy_node()
        except Exception:
            pass
        try:
            if context is not None:
                if hasattr(context, 'try_shutdown'):
                    context.try_shutdown()
                else:
                    context.shutdown()
        except Exception:
            pass

    def publish_bool(self, topic, value):
        """发布一次安全输入（连续发 3 帧，避免刚订阅/发现延迟丢帧）。"""
        with self._lock:
            publisher = self._bool_pubs.get(topic)
        if publisher is None:
            raise MowerRosError(503, 'mower_bridge_unavailable', reason='publisher unavailable')
        from std_msgs.msg import Bool
        for _ in range(3):
            publisher.publish(Bool(data=bool(value)))
            time.sleep(0.03)
        return True

    def _log(self, level, text):
        if self._logger is not None:
            try:
                getattr(self._logger, level)(text)
            except Exception:
                pass

    # ---------------- 消息回调 ----------------

    def _tick(self, topic):
        self._counts[topic] = self._counts.get(topic, 0) + 1

    def _touch(self, key):
        self._ages[key] = time.time()

    def _on_rate_timer(self):
        for topic in LOG_TOPICS:
            current = self._counts.get(topic, 0)
            previous = self._prev_counts.get(topic, 0)
            self._rates[topic] = round(max(0.0, float(current - previous)), 1)
            self._prev_counts[topic] = current

    def _on_nodes_timer(self):
        node = self._node
        if node is None:
            return
        try:
            self._nodes = sorted({n for n in node.get_node_names()
                                  if n != 'mower_console_bridge' and not n.startswith('_ros2cli')})
        except Exception:
            self._nodes = []

    def _update(self, key, value):
        with self._lock:
            self._state[key] = value
            self._ages[key] = time.time()

    def _on_mission(self, message):
        self._tick('/mower/mission_status')
        self._update('mission', {
            'task_id': message.task_id, 'lawn_id': message.lawn_id, 'state': message.state,
            'message': message.message, 'current_segment': int(message.current_segment),
            'total_segments': int(message.total_segments),
            'coverage_ratio': float(message.coverage_ratio),
            'battery_percentage': float(message.battery_percentage),
            'pause_count': int(message.pause_count), 'return_count': int(message.return_count),
            'navigation_backend': message.navigation_backend,
            'navigation_state': message.navigation_state,
            'replan_count': int(message.replan_count), 'recovery_count': int(message.recovery_count),
            'obstacle_stop_count': int(message.obstacle_stop_count),
            'blocked_duration': float(message.blocked_duration),
            'skipped_segment_count': int(message.skipped_segment_count),
            'blade_requested': bool(message.blade_requested),
        })

    def _on_navigation(self, message):
        self._tick('/mower/navigation_status')
        self._update('navigation', {
            'backend': message.backend, 'state': message.state, 'message': message.message,
            'replan_count': int(message.replan_count), 'recovery_count': int(message.recovery_count),
            'obstacle_stop_count': int(message.obstacle_stop_count),
            'blocked_duration': float(message.blocked_duration),
            'dynamic_obstacle_count': int(message.dynamic_obstacle_count),
            'active_obstacle_id': message.active_obstacle_id,
        })

    def _on_safety(self, message):
        self._update('safety', {
            'safe': bool(message.safe), 'latched': bool(message.latched),
            'emergency_stop': bool(message.emergency_stop), 'bumper': bool(message.bumper),
            'lifted': bool(message.lifted), 'tilted': bool(message.tilted),
            'out_of_bounds': bool(message.out_of_bounds), 'charging': bool(message.charging),
            'command_timed_out': bool(message.command_timed_out),
            'blade_enabled': bool(message.blade_enabled), 'stop_reason': message.stop_reason,
        })

    def _on_proximity(self, message):
        self._tick('/mower/proximity_status')
        self._update('proximity', {
            'state': message.state, 'source': message.source,
            'front_distance': float(message.front_distance), 'rear_distance': float(message.rear_distance),
            'left_distance': float(message.left_distance), 'right_distance': float(message.right_distance),
            'speed_limit': float(message.speed_limit), 'lidar_fresh': bool(message.lidar_fresh),
            'ultrasonic_front_fresh': bool(message.ultrasonic_front_fresh),
            'ultrasonic_left_fresh': bool(message.ultrasonic_left_fresh),
            'ultrasonic_right_fresh': bool(message.ultrasonic_right_fresh),
            'ultrasonic_rear_fresh': bool(message.ultrasonic_rear_fresh),
            'reason': message.reason,
        })

    def _on_coverage(self, message):
        self._tick('/mower/coverage_status')
        self._update('coverage', {
            'coverage_ratio': float(message.coverage_ratio),
            'missed_ratio': float(message.missed_ratio),
            'repeated_coverage_ratio': float(message.repeated_coverage_ratio),
            'total_mowable_area': float(message.total_mowable_area),
            'covered_area': float(message.covered_area),
            'total_mowable_cells': int(message.total_mowable_cells),
            'covered_cells': int(message.covered_cells),
            'repeated_cells': int(message.repeated_cells),
            'excluded_cells': int(message.excluded_cells),
        })

    def _on_metrics(self, message):
        self._update('metrics', {
            'task_id': message.task_id, 'lawn_id': message.lawn_id,
            'software_version': message.software_version, 'final_state': message.final_state,
            'started_at': message.started_at, 'ended_at': message.ended_at,
            'duration_sec': float(message.duration_sec),
            'traveled_distance': float(message.traveled_distance),
            'blade_work_time': float(message.blade_work_time),
            'initial_battery': float(message.initial_battery),
            'final_battery': float(message.final_battery),
            'energy_consumed': float(message.energy_consumed),
            'coverage_ratio': float(message.coverage_ratio),
            'missed_ratio': float(message.missed_ratio),
            'repeated_coverage_ratio': float(message.repeated_coverage_ratio),
            'pause_count': int(message.pause_count), 'return_count': int(message.return_count),
            'replan_count': int(message.replan_count), 'recovery_count': int(message.recovery_count),
            'obstacle_stop_count': int(message.obstacle_stop_count),
            'skipped_segment_count': int(message.skipped_segment_count),
            'blocked_duration': float(message.blocked_duration),
            'stop_reason': message.stop_reason,
            'json_report_path': message.json_report_path,
            'markdown_report_path': message.markdown_report_path,
        })

    def _on_hardware(self, message):
        self._update('hardware', {
            'product_profile': message.product_profile, 'model_name': message.model_name,
            'drive_type': message.drive_type, 'localization_mode': message.localization_mode,
            'rtk_fix': message.rtk_fix, 'waterproof_rating': message.waterproof_rating,
            'body_length': float(message.body_length), 'body_width': float(message.body_width),
            'body_height': float(message.body_height), 'mass_kg': float(message.mass_kg),
            'cutting_width': float(message.cutting_width),
            'maximum_speed': float(message.maximum_speed),
            'maximum_slope_degrees': float(message.maximum_slope_degrees),
            'battery_voltage': float(message.battery_voltage),
            'battery_capacity_ah': float(message.battery_capacity_ah),
            'battery_energy_wh': float(message.battery_energy_wh),
            'all_wheel_drive': bool(message.all_wheel_drive),
            'rear_wheel_steering': bool(message.rear_wheel_steering),
            'stereo_camera': bool(message.stereo_camera), 'rtk_enabled': bool(message.rtk_enabled),
            'lidar_enabled': bool(message.lidar_enabled),
            'ultrasonic_enabled': bool(message.ultrasonic_enabled),
            'kinematic_approximation': bool(message.kinematic_approximation),
        })

    def _on_obstacles(self, message):
        obstacles = [{
            'obstacle_id': o.obstacle_id, 'x': float(o.x), 'y': float(o.y), 'radius': float(o.radius),
            'velocity_x': float(o.velocity_x), 'velocity_y': float(o.velocity_y),
            'active': bool(o.active),
        } for o in message.obstacles]
        self._update('obstacles', obstacles)

    def _on_voice_status(self, message):
        self._update('voice_status', {
            'enabled': bool(message.enabled), 'state': message.state, 'backend': message.backend,
            'current_event_id': message.current_event_id, 'queue_size': int(message.queue_size),
            'played_count': int(message.played_count), 'dropped_count': int(message.dropped_count),
            'last_error': message.last_error,
        })

    def _on_voice_event(self, message):
        with self._lock:
            events = list(self._state.get('voice_events') or [])
            events.append({
                'time': time.time(), 'event_id': message.event_id, 'category': message.category,
                'priority': int(message.priority), 'text': message.text,
            })
            self._state['voice_events'] = events[-60:]
            self._ages['voice'] = time.time()

    def _on_battery(self, message):
        self._tick('/battery_state')
        charging = message.power_supply_status == message.POWER_SUPPLY_STATUS_CHARGING
        self._update('battery', {
            'percentage': float(message.percentage), 'voltage': float(message.voltage),
            'current': float(message.current), 'charging': bool(charging),
            'status': int(message.power_supply_status),
        })

    def _on_odom(self, message):
        self._tick('/odom')
        self._update('odom', _odom_pose(message))

    def _on_ground_truth(self, message):
        self._tick('/mower/ground_truth')
        self._update('ground_truth', _odom_pose(message))

    def _on_rtk(self, message):
        lat = float(message.latitude)
        lon = float(message.longitude)
        self._update('rtk', {
            'status': int(message.status.status),
            'status_name': {2: 'GBAS_FIX', 0: 'NO_FIX', -1: 'NO_FIX'}.get(int(message.status.status),
                                                                        str(int(message.status.status))),
            'latitude': lat if math.isfinite(lat) else None,
            'longitude': lon if math.isfinite(lon) else None,
            'altitude': float(message.altitude) if math.isfinite(float(message.altitude)) else None,
        })

    def _on_localization_fault(self, message):
        self._update('localization_fault', {
            'mode': message.mode, 'drift_x': float(message.drift_x),
            'drift_y': float(message.drift_y), 'drift_yaw': float(message.drift_yaw),
            'offset_x': float(message.offset_x), 'offset_y': float(message.offset_y),
            'offset_yaw': float(message.offset_yaw), 'message': message.message,
        })

    def _on_perception_fault(self, message):
        self._update('perception_fault', {
            'mode': message.mode, 'phantom_x': float(message.phantom_x),
            'phantom_y': float(message.phantom_y), 'phantom_radius': float(message.phantom_radius),
            'message': message.message,
        })

    def _on_contact(self, message):
        self._update('contact', bool(message.data))

    def _on_mission_plan(self, message):
        self._update('mission_plan', _downsample_path(message))

    def _on_coverage_plan(self, message):
        self._update('coverage_plan', _downsample_path(message))

    def _on_coverage_grid(self, message):
        grid = {
            'width': int(message.info.width), 'height': int(message.info.height),
            'resolution': float(message.info.resolution),
            'origin': [float(message.info.origin.position.x), float(message.info.origin.position.y)],
            'data': [int(v) for v in message.data],
        }
        with self._lock:
            self._state['grid'] = grid
            self._ages['grid'] = time.time()

    # ---------------- 状态 ----------------

    def snapshot(self, include_map=False):
        with self._lock:
            state = dict(self._state)
            for key in ('mission', 'navigation', 'safety', 'proximity', 'coverage', 'metrics',
                        'hardware', 'voice_status', 'odom', 'ground_truth', 'battery', 'rtk',
                        'localization_fault', 'perception_fault', 'console_mission'):
                value = state.get(key)
                state[key] = dict(value) if isinstance(value, dict) else value
            state['obstacles'] = list(state.get('obstacles') or [])
            state['voice_events'] = list(state.get('voice_events') or [])
            ages = dict(self._ages)
            now = time.time()
            state['ages'] = {k: round(now - v, 2) for k, v in ages.items()}
            state['rates'] = dict(self._rates)
            state['nodes'] = list(self._nodes)
            state['contact'] = bool(state.get('contact'))
            if not include_map:
                state.pop('grid', None)
                state['mission_plan'] = state.get('mission_plan') or []
                state['coverage_plan'] = state.get('coverage_plan') or []
        return _finite(state)

    def map_snapshot(self):
        with self._lock:
            return _finite({
                'grid': self._state.get('grid'),
                'mission_plan': list(self._state.get('mission_plan') or []),
                'coverage_plan': list(self._state.get('coverage_plan') or []),
                'obstacles': list(self._state.get('obstacles') or []),
                'odom': dict(self._state['odom']) if self._state.get('odom') else None,
                'ground_truth': dict(self._state['ground_truth']) if self._state.get('ground_truth') else None,
            })

    # ---------------- 服务与 Action ----------------

    def _client(self, name):
        client = self._clients.get(name)
        if client is None:
            srv_type = self._srv_types[name]
            client = self._node.create_client(srv_type, SERVICE_NAMES[name])
            self._clients[name] = client
        return client

    def request_type(self, name):
        return self._srv_types[name].Request

    def call(self, name, request=None, timeout=None):
        """调用割草 SIL 的 Service；超时或服务不存在时抛出 MowerRosError。"""
        if not self._started:
            raise MowerRosError(503, 'mower_bridge_unavailable', reason=self._error or 'not started')
        wait = self.service_timeout if timeout is None else float(timeout)
        client = self._client(name)
        if request is None:
            request = self._srv_types[name].Request()
        if not client.wait_for_service(timeout_sec=min(1.5, wait)):
            raise MowerRosError(409, 'mower_service_unavailable', service=SERVICE_NAMES[name])
        future = client.call_async(request)
        done = threading.Event()
        future.add_done_callback(lambda _f: done.set())
        if not done.wait(wait):
            client.remove_pending_request(future)
            raise MowerRosError(504, 'mower_service_timeout', service=SERVICE_NAMES[name], seconds=wait)
        try:
            result = future.result()
        except Exception as exc:
            raise MowerRosError(500, 'mower_service_failed', service=SERVICE_NAMES[name], reason=str(exc))
        if result is None:
            raise MowerRosError(500, 'mower_service_failed', service=SERVICE_NAMES[name],
                                reason=str(future.exception() or 'no response'))
        return result

    @staticmethod
    def service_dict(result, extra=()):
        data = {}
        for field in ('success', 'message', 'state', 'active_mode', 'lane_count', 'estimated_distance'):
            if hasattr(result, field):
                data[field] = getattr(result, field)
        for field in extra:
            if hasattr(result, field):
                data[field] = getattr(result, field)
        return _finite(data)

    def plan_coverage(self, values):
        request = self._srv_types['plan_coverage'].Request()
        for key in ('min_x', 'min_y', 'max_x', 'max_y', 'cutting_width', 'overlap_ratio',
                    'safety_margin', 'sweep_angle'):
            setattr(request, key, float(values[key]))
        result = self.call('plan_coverage', request)
        data = self.service_dict(result)
        points = []
        poses = result.path.poses
        if poses:
            step = max(1, int(math.ceil(len(poses) / 500.0)))
            points = [[round(float(p.pose.position.x), 3), round(float(p.pose.position.y), 3)]
                      for p in poses[::step]]
            last = poses[-1].pose.position
            if points[-1] != [round(float(last.x), 3), round(float(last.y), 3)]:
                points.append([round(float(last.x), 3), round(float(last.y), 3)])
        data['path'] = points
        return data

    def start_mission(self, values, timeout=None):
        """发送 ExecuteMowingMission Action Goal 并异步跟踪结果。"""
        if not self._started or self._action_client is None:
            raise MowerRosError(503, 'mower_bridge_unavailable', reason=self._error or 'not started')
        wait = self.service_timeout if timeout is None else float(timeout)
        with self._goal_lock:
            if self._goal_handle is not None and not self._goal_result_event.is_set():
                raise MowerRosError(409, 'mower_mission_busy')
        if not self._action_client.wait_for_server(timeout_sec=min(3.0, wait)):
            raise MowerRosError(409, 'mower_action_unavailable')
        goal = self._action_goal_type()()
        goal.lawn_id = str(values.get('lawn_id') or 'simple_lawn_v1')
        goal.target_coverage_ratio = float(values.get('target_coverage_ratio', 0.5))
        goal.cutting_width = float(values.get('cutting_width', 0.42))
        goal.overlap_ratio = float(values.get('overlap_ratio', 0.10))
        goal.sweep_angle = float(values.get('sweep_angle', 0.0))
        goal.include_edge_pass = bool(values.get('include_edge_pass', False))
        goal.enable_recharge = bool(values.get('enable_recharge', True))
        send_future = self._action_client.send_goal_async(goal, feedback_callback=self._on_feedback)
        done = threading.Event()
        send_future.add_done_callback(lambda _f: done.set())
        if not done.wait(wait):
            raise MowerRosError(504, 'mower_action_timeout')
        try:
            handle = send_future.result()
        except Exception as exc:
            raise MowerRosError(500, 'mower_action_failed', reason=str(exc))
        if handle is None or not handle.accepted:
            raise MowerRosError(409, 'mower_goal_rejected')
        result_future = handle.get_result_async()
        event = threading.Event()
        with self._goal_lock:
            self._goal_handle = handle
            self._goal_result = None
            self._goal_feedback = None
            self._goal_result_event = event
            self._goal_stamp = time.time()
        with self._lock:
            self._state['console_mission'] = {
                'state': 'accepted', 'accepted_at': time.time(), 'feedback': None, 'result': None,
            }

        def on_result(future):
            try:
                wrapped = future.result()
                result = wrapped.result
                outcome = {
                    'success': bool(result.success), 'final_state': result.final_state,
                    'final_coverage_ratio': float(result.final_coverage_ratio),
                    'duration_sec': float(result.duration_sec),
                    'traveled_distance': float(result.traveled_distance),
                    'return_count': int(result.return_count), 'replan_count': int(result.replan_count),
                    'recovery_count': int(result.recovery_count),
                    'obstacle_stop_count': int(result.obstacle_stop_count),
                    'skipped_segment_count': int(result.skipped_segment_count),
                    'blocked_duration': float(result.blocked_duration),
                    'json_report_path': result.json_report_path,
                    'markdown_report_path': result.markdown_report_path,
                    'message': result.message,
                    'status': int(wrapped.status),
                }
            except Exception as exc:
                outcome = {'success': False, 'final_state': 'FAILED', 'message': str(exc)}
            with self._lock:
                mission = dict(self._state.get('console_mission') or {})
                mission['result'] = _finite(outcome)
                mission['state'] = 'finished'
                mission['finished_at'] = time.time()
                self._state['console_mission'] = mission
            event.set()

        result_future.add_done_callback(on_result)
        return {'accepted': True}

    def _action_goal_type(self):
        from mower_interfaces.action import ExecuteMowingMission
        return ExecuteMowingMission.Goal

    def _on_feedback(self, feedback_message):
        fb = feedback_message.feedback
        data = {
            'state': fb.state, 'coverage_ratio': float(fb.coverage_ratio),
            'battery_percentage': float(fb.battery_percentage),
            'current_segment': int(fb.current_segment), 'total_segments': int(fb.total_segments),
            'pause_count': int(fb.pause_count), 'return_count': int(fb.return_count),
            'replan_count': int(fb.replan_count), 'recovery_count': int(fb.recovery_count),
            'obstacle_stop_count': int(fb.obstacle_stop_count),
            'skipped_segment_count': int(fb.skipped_segment_count),
            'blocked_duration': float(fb.blocked_duration), 'time': time.time(),
        }
        with self._lock:
            mission = dict(self._state.get('console_mission') or {})
            mission['feedback'] = _finite(data)
            mission['state'] = fb.state
            self._state['console_mission'] = mission

    def cancel_mission(self, wait=True, timeout=None):
        limit = self.service_timeout if timeout is None else float(timeout)
        with self._goal_lock:
            handle = self._goal_handle
            event = getattr(self, '_goal_result_event', None)
        if handle is None or event is None or event.is_set():
            raise MowerRosError(409, 'mower_no_active_mission')
        future = handle.cancel_goal_async()
        done = threading.Event()
        future.add_done_callback(lambda _f: done.set())
        if not done.wait(limit):
            raise MowerRosError(504, 'mower_action_timeout')
        finished = True
        if wait:
            finished = event.wait(limit + 10.0)
        with self._lock:
            mission = dict(self._state.get('console_mission') or {})
            mission['cancel_requested'] = True
            self._state['console_mission'] = mission
        return {'cancel_requested': True, 'finished': bool(finished)}

    def console_mission_active(self):
        event = getattr(self, '_goal_result_event', None)
        return self._goal_handle is not None and event is not None and not event.is_set()

    def reset_console_mission(self):
        with self._goal_lock:
            self._goal_handle = None
            self._goal_result = None
            self._goal_feedback = None
            self._goal_result_event = threading.Event()
            self._goal_result_event.set()
        with self._lock:
            self._state['console_mission'] = None

    # ---------------- 常用业务封装 ----------------

    def _bool_service(self, name, data):
        request = self._srv_types[name].Request()
        request.data = bool(data)
        return self.service_dict(self.call(name, request))

    def _trigger(self, name):
        return self.service_dict(self.call(name, self._srv_types[name].Request()))

    def reset_simulation(self):
        result = self._trigger('reset_simulation')
        self.reset_console_mission()
        return result

    def reset_safety(self):
        return self._trigger('reset_safety')

    def reset_obstacles(self):
        return self._trigger('reset_obstacles')

    def set_battery(self, percentage):
        request = self._srv_types['set_battery'].Request()
        request.percentage = float(percentage)
        return self.service_dict(self.call('set_battery', request))

    def control_mission(self, command):
        request = self._srv_types['control_mission'].Request()
        request.command = str(command)
        return self.service_dict(self.call('control_mission', request), extra=('state',))

    def manage_obstacle(self, values):
        request = self._srv_types['manage_obstacle'].Request()
        request.command = str(values.get('command') or '')
        request.obstacle_id = str(values.get('obstacle_id') or '')
        request.x = float(values.get('x', 0.0))
        request.y = float(values.get('y', 0.0))
        request.radius = float(values.get('radius', 0.2))
        request.velocity_x = float(values.get('velocity_x', 0.0))
        request.velocity_y = float(values.get('velocity_y', 0.0))
        return self.service_dict(self.call('manage_obstacle', request))

    def set_sensor(self, sensor, enabled):
        names = {
            'obstacle': 'set_obstacle', 'lidar': 'set_lidar', 'ultrasonic': 'set_ultrasonic',
            'camera': 'set_camera', 'rtk': 'set_rtk',
        }
        if sensor not in names:
            raise MowerRosError(400, 'mower_sensor_invalid')
        return self._bool_service(names[sensor], enabled)

    def set_localization_fault(self, values):
        request = self._srv_types['set_localization'].Request()
        request.mode = str(values.get('mode') or 'none')
        request.drift_x = float(values.get('drift_x', 0.0))
        request.drift_y = float(values.get('drift_y', 0.0))
        request.drift_yaw = float(values.get('drift_yaw', 0.0))
        request.jump_x = float(values.get('jump_x', 0.0))
        request.jump_y = float(values.get('jump_y', 0.0))
        request.jump_yaw = float(values.get('jump_yaw', 0.0))
        return self.service_dict(self.call('set_localization', request))

    def set_perception_fault(self, values):
        request = self._srv_types['set_perception'].Request()
        request.mode = str(values.get('mode') or 'none')
        request.phantom_x = float(values.get('phantom_x', 0.0))
        request.phantom_y = float(values.get('phantom_y', 0.0))
        request.phantom_radius = float(values.get('phantom_radius', 0.0))
        return self.service_dict(self.call('set_perception', request))

    def voice_action(self, action):
        if action == 'enable':
            return self._bool_service('set_voice_enabled', True)
        if action == 'disable':
            return self._bool_service('set_voice_enabled', False)
        if action == 'test':
            return self._trigger('test_voice')
        if action == 'stop':
            return self._trigger('stop_voice')
        raise MowerRosError(400, 'mower_voice_action_invalid')
