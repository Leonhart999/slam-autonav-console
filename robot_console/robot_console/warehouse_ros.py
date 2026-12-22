"""仓储移动机器人 ROS 2 桥接（warehouse_ros.py）。

运行在独立的 rclpy Context 与 ROS_DOMAIN_ID（默认 94）上，与建图/导航仿真（0）和割草仿真（93）
完全隔离。为了避免内存占用和 OOM：
  * rclpy 与 warehouse_robot_interfaces 仅在 start() 时按需导入；
  * Service / Action 客户端全部按需惰性创建，平时不占用多余 DDS 端点；
  * 仿真停止时由 WarehouseService 主动调用 shutdown() 释放上下文并回收缓存。
"""
from collections import deque
import math
import threading
import time

LOG_TOPICS = (
    '/odom', '/warehouse/ground_truth', '/scan', '/battery_state',
    '/warehouse/mission_status', '/warehouse/safety_status',
    '/warehouse/localization_status', '/cmd_vel',
)

SERVICE_SPECS = {
    'reset_simulation': ('std_srvs.srv', 'Trigger', '/simulation/reset'),
    'set_scenario': ('warehouse_robot_interfaces.srv', 'SetScenario', '/simulation/set_scenario'),
    'set_estop': ('std_srvs.srv', 'SetBool', '/simulation/set_emergency_stop'),
    'set_bumper': ('std_srvs.srv', 'SetBool', '/simulation/set_bumper'),
    'set_dynamic_obstacle': ('std_srvs.srv', 'SetBool', '/simulation/set_dynamic_obstacle'),
    'reset_safety': ('warehouse_robot_interfaces.srv', 'ResetSafety', '/safety/reset'),
    'reset_localization': ('std_srvs.srv', 'Trigger', '/warehouse/localization/reset'),
    'apply_fault': ('warehouse_robot_interfaces.srv', 'ApplyFault', '/fault_injector/apply'),
    'clear_fault': ('warehouse_robot_interfaces.srv', 'ClearFault', '/fault_injector/clear'),
    'apply_transport_fault': (
        'warehouse_robot_interfaces.srv', 'ApplyTransportFault', '/warehouse/transport_fault/apply'
    ),
    'clear_transport_fault': (
        'warehouse_robot_interfaces.srv', 'ClearTransportFault', '/warehouse/transport_fault/clear'
    ),
    'control_mission': ('warehouse_robot_interfaces.srv', 'ControlMission', '/warehouse/control_mission'),
    'capture_config': (
        'warehouse_robot_interfaces.srv', 'CaptureConfiguration', '/warehouse/capture_configuration'
    ),
    'export_report': ('warehouse_robot_interfaces.srv', 'ExportReport', '/warehouse/export_report'),
}


class WarehouseRosError(Exception):
    """桥接层错误：错误码与参数由前端按当前语言翻译。"""

    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


def _finite(value):
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {k: _finite(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_finite(v) for v in value]
    return value


def _yaw(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def _odom_pose(msg):
    p = msg.pose.pose
    return {
        'x': round(float(p.position.x), 4),
        'y': round(float(p.position.y), 4),
        'yaw': round(_yaw(p.orientation), 4),
        'linear': round(float(msg.twist.twist.linear.x), 4),
        'angular': round(float(msg.twist.twist.angular.z), 4),
    }


def _downsample_path(msg, limit=240):
    poses = msg.poses
    count = len(poses)
    if count == 0:
        return []
    step = max(1, int(math.ceil(count / float(limit))))
    pts = [[round(float(p.pose.position.x), 3), round(float(p.pose.position.y), 3)]
           for p in poses[::step]]
    last = poses[-1].pose.position
    end = [round(float(last.x), 3), round(float(last.y), 3)]
    if pts[-1] != end:
        pts.append(end)
    return pts


class WarehouseBridge:
    """仓储仿真 ROS 2 桥接节点（按需启动，停止时完整释放）。"""

    def __init__(self, domain_id=94, service_timeout=8.0, logger=None):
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
        self._action_client = None
        self._action_cls = None
        self._goal_handle = None
        self._goal_result = None
        self._goal_feedback = None
        self._goal_lock = threading.Lock()
        self._goal_stamp = None
        self._goal_result_event = threading.Event()
        self._goal_result_event.set()
        self._state = self._empty_state()
        self._trail = deque(maxlen=360)
        self._scan_pts = []
        self._counts = {name: 0 for name in LOG_TOPICS}
        self._prev_counts = {name: 0 for name in LOG_TOPICS}
        self._rates = {name: 0.0 for name in LOG_TOPICS}
        self._ages = {}
        self._nodes = []

    @staticmethod
    def _empty_state():
        return {
            'odom': None, 'ground_truth': None, 'battery': None,
            'mission': None, 'safety': None, 'localization': None,
            'hardware': None, 'recovery': None, 'fault': None,
            'transport_fault': None, 'metrics': None, 'system_metrics': None,
            'scenario_name': 'mixed_traffic', 'dynamic_obstacle_enabled': True,
            'collision_count': 0, 'actors': [],
            'global_path': [], 'local_path': [],
            'nodes': [], 'ages': {}, 'rates': {}, 'console_mission': None,
        }

    @property
    def started(self):
        return self._started

    def _log(self, level, text):
        if self._logger is None:
            return
        fn = getattr(self._logger, level, None) or getattr(self._logger, 'info', None)
        if fn:
            try:
                fn(text)
            except Exception:
                pass

    def start(self):
        with self._lock:
            if self._started:
                return
            try:
                self._start_locked()
                self._started = True
                self._error = None
            except Exception as exc:
                self._error = str(exc)
                self._shutdown_locked()
                self._log('error', f'仓储 ROS 桥接启动失败：{exc}')
                raise WarehouseRosError(503, 'warehouse_ros_unavailable', reason=str(exc)) from exc

    def _start_locked(self):
        import rclpy
        from rclpy.context import Context
        from rclpy.executors import SingleThreadedExecutor
        from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
        from geometry_msgs.msg import Twist
        from nav_msgs.msg import Odometry, Path
        from sensor_msgs.msg import BatteryState, LaserScan
        from std_msgs.msg import Bool, Int32, String
        from visualization_msgs.msg import MarkerArray
        from warehouse_robot_interfaces.msg import (
            FaultState, HardwareStatus, LocalizationStatus, MissionMetrics,
            MissionStatus, RecoveryStatus, SafetyStatus, SystemMetrics,
            TransportFaultStatus,
        )

        self._ctx = Context()
        rclpy.init(context=self._ctx, domain_id=self.domain_id)
        self._node = rclpy.create_node('warehouse_console_bridge', context=self._ctx)
        self._executor = SingleThreadedExecutor(context=self._ctx)
        self._executor.add_node(self._node)

        latched = QoSProfile(
            depth=1, reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        n = self._node
        n.create_subscription(Odometry, '/odom', self._on_odom, 10)
        n.create_subscription(Odometry, '/warehouse/ground_truth', self._on_ground_truth, 10)
        n.create_subscription(LaserScan, '/scan', self._on_scan, 5)
        n.create_subscription(BatteryState, '/battery_state', self._on_battery, 10)
        n.create_subscription(Twist, '/cmd_vel', self._on_cmd_vel, 10)
        n.create_subscription(MissionStatus, '/warehouse/mission_status', self._on_mission, 10)
        n.create_subscription(SafetyStatus, '/warehouse/safety_status', self._on_safety, 10)
        n.create_subscription(
            LocalizationStatus, '/warehouse/localization_status', self._on_localization, latched
        )
        n.create_subscription(HardwareStatus, '/warehouse/hardware_status', self._on_hardware, latched)
        n.create_subscription(RecoveryStatus, '/warehouse/recovery_status', self._on_recovery, latched)
        n.create_subscription(FaultState, '/fault_injection/state', self._on_fault, latched)
        n.create_subscription(
            TransportFaultStatus, '/warehouse/transport_fault_status', self._on_transport_fault, latched
        )
        n.create_subscription(MissionMetrics, '/warehouse/mission_metrics', self._on_metrics, 10)
        n.create_subscription(SystemMetrics, '/warehouse/system_metrics', self._on_system_metrics, 10)
        n.create_subscription(String, '/simulation/scenario_state', self._on_scenario_state, latched)
        n.create_subscription(Bool, '/simulation/dynamic_obstacle_enabled', self._on_dyn_enabled, 10)
        n.create_subscription(Int32, '/simulation/collision_count', self._on_collision, 10)
        n.create_subscription(MarkerArray, '/simulation/scenario_markers', self._on_markers, 5)
        n.create_subscription(Path, '/plan', self._on_global_path, 2)
        n.create_subscription(Path, '/local_plan', self._on_local_path, 2)

        n.create_timer(2.0, self._on_rate_tick)
        self._thread = threading.Thread(target=self._spin, name='warehouse-ros-bridge', daemon=True)
        self._thread.start()

    def _spin(self):
        try:
            if self._executor is not None:
                self._executor.spin()
        except Exception:
            pass

    def shutdown(self):
        with self._lock:
            self._shutdown_locked()

    def _shutdown_locked(self):
        self._started = False
        executor, self._executor = self._executor, None
        node, self._node = self._node, None
        ctx, self._ctx = self._ctx, None
        thread, self._thread = self._thread, None
        self._clients.clear()
        self._srv_types.clear()
        self._action_client = None
        self._goal_handle = None
        self._trail.clear()
        self._scan_pts = []
        self._state = self._empty_state()
        if executor is not None:
            try:
                executor.shutdown(timeout_sec=1.0)
            except Exception:
                pass
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)
        if node is not None:
            try:
                node.destroy_node()
            except Exception:
                pass
        if ctx is not None:
            try:
                import rclpy
                rclpy.try_shutdown(context=ctx)
            except Exception:
                pass

    # ---------------- 订阅回调 ----------------

    def _touch(self, topic):
        now = time.monotonic()
        self._ages[topic] = now
        if topic in self._counts:
            self._counts[topic] += 1

    def _on_odom(self, msg):
        pose = _odom_pose(msg)
        with self._lock:
            self._touch('/odom')
            self._state['odom'] = pose
            # 只有没有真值时才用 odom 记轨迹
            if self._state['ground_truth'] is None:
                self._append_trail(pose['x'], pose['y'])

    def _on_ground_truth(self, msg):
        pose = _odom_pose(msg)
        with self._lock:
            self._touch('/warehouse/ground_truth')
            self._state['ground_truth'] = pose
            self._append_trail(pose['x'], pose['y'])

    def _append_trail(self, x, y):
        pt = [round(x, 3), round(y, 3)]
        if not self._trail or math.hypot(pt[0] - self._trail[-1][0], pt[1] - self._trail[-1][1]) >= 0.06:
            self._trail.append(pt)

    def _on_scan(self, msg):
        with self._lock:
            self._touch('/scan')
            pose = self._state['ground_truth'] or self._state['odom']
            if pose is None:
                return
            rx, ry, ryaw = pose['x'], pose['y'], pose['yaw']
        lx = rx + 0.22 * math.cos(ryaw)
        ly = ry + 0.22 * math.sin(ryaw)
        ranges = msg.ranges
        n = len(ranges)
        step = max(1, n // 120)
        pts = []
        rmin = float(msg.range_min)
        rmax = float(msg.range_max)
        amin = float(msg.angle_min)
        ainc = float(msg.angle_increment)
        for i in range(0, n, step):
            r = float(ranges[i])
            if not math.isfinite(r) or r < rmin or r >= rmax - 0.05:
                continue
            a = ryaw + amin + i * ainc
            pts.append([round(lx + r * math.cos(a), 3), round(ly + r * math.sin(a), 3)])
        with self._lock:
            self._scan_pts = pts

    def _on_battery(self, msg):
        with self._lock:
            self._touch('/battery_state')
            pct = float(msg.percentage)
            if pct <= 1.0:
                pct = pct * 100.0
            self._state['battery'] = {
                'percentage': round(max(0.0, min(100.0, pct)), 1),
                'voltage': round(float(msg.voltage), 2) if math.isfinite(msg.voltage) else None,
            }

    def _on_cmd_vel(self, _msg):
        with self._lock:
            self._touch('/cmd_vel')

    def _on_mission(self, msg):
        with self._lock:
            self._touch('/warehouse/mission_status')
            self._state['mission'] = {
                'mission_id': msg.mission_id,
                'state': int(msg.state),
                'state_label': msg.state_label,
                'stage': msg.stage,
                'progress': round(float(msg.progress), 3),
                'error_code': int(msg.error_code),
                'error_message': msg.error_message,
                'retry_count': int(msg.retry_count),
                'x': round(float(msg.current_pose.x), 3),
                'y': round(float(msg.current_pose.y), 3),
                'theta': round(float(msg.current_pose.theta), 3),
            }

    def _on_safety(self, msg):
        with self._lock:
            self._touch('/warehouse/safety_status')
            self._state['safety'] = {
                'command_allowed': bool(msg.command_allowed),
                'latched': bool(msg.latched),
                'reason': msg.reason,
                'emergency_stop': bool(msg.emergency_stop),
                'bumper_pressed': bool(msg.bumper_pressed),
                'localization_required': bool(msg.localization_required),
                'scan_age_sec': round(float(msg.scan_age_sec), 3),
                'odom_age_sec': round(float(msg.odom_age_sec), 3),
                'battery_age_sec': round(float(msg.battery_age_sec), 3),
                'localization_age_sec': round(float(msg.localization_age_sec), 3),
            }

    def _on_localization(self, msg):
        with self._lock:
            self._touch('/warehouse/localization_status')
            self._state['localization'] = {
                'localized': bool(msg.localized),
                'state': int(msg.state),
                'state_label': msg.state_label,
                'position_variance': round(float(msg.position_variance), 5),
                'yaw_variance': round(float(msg.yaw_variance), 5),
                'data_age_sec': round(float(msg.data_age_sec), 3),
                'map_id': msg.map_id,
                'map_checksum': msg.map_checksum[:12] if msg.map_checksum else '',
            }

    def _on_hardware(self, msg):
        with self._lock:
            self._state['hardware'] = {
                'mode': int(msg.mode),
                'mode_label': msg.mode_label,
                'profile_name': msg.profile_name,
                'ready': bool(msg.ready),
                'capabilities': list(msg.capabilities),
                'missing_requirements': list(msg.missing_requirements),
                'error_code': msg.error_code,
                'error_message': msg.error_message,
            }

    def _on_recovery(self, msg):
        with self._lock:
            self._state['recovery'] = {
                'state': int(msg.state),
                'state_label': msg.state_label,
                'mission_id': msg.mission_id,
                'stage': msg.stage,
                'strategy': msg.strategy,
                'attempt': int(msg.attempt),
                'maximum_attempts': int(msg.maximum_attempts),
                'trigger_error_code': int(msg.trigger_error_code),
                'reason': msg.reason,
            }

    def _on_fault(self, msg):
        with self._lock:
            self._state['fault'] = {
                'fault_type': msg.fault_type,
                'value': round(float(msg.value), 4),
                'active': bool(msg.active),
            }

    def _on_transport_fault(self, msg):
        with self._lock:
            self._state['transport_fault'] = {
                'target': msg.target,
                'fault_type': msg.fault_type,
                'active': bool(msg.active),
                'value': round(float(msg.value), 4),
                'duration_sec': round(float(msg.duration_sec), 2),
                'remaining_sec': round(float(msg.remaining_sec), 2),
                'seed': int(msg.seed),
                'received_count': int(msg.received_count),
                'forwarded_count': int(msg.forwarded_count),
                'dropped_count': int(msg.dropped_count),
                'duplicated_count': int(msg.duplicated_count),
            }

    def _on_metrics(self, msg):
        with self._lock:
            self._state['metrics'] = {
                'mission_id': msg.mission_id,
                'final_state': msg.final_state,
                'error_code': int(msg.error_code),
                'duration_sec': round(float(msg.duration_sec), 2),
                'distance_m': round(float(msg.distance_m), 2),
                'safety_event_count': int(msg.safety_event_count),
                'retry_count': int(msg.retry_count),
                'scenario_name': msg.scenario_name,
                'recovery_count': int(msg.recovery_count),
                'transport_dropped_count': int(msg.transport_dropped_count),
            }

    def _on_system_metrics(self, msg):
        with self._lock:
            self._state['system_metrics'] = {
                'node_name': msg.node_name,
                'process_cpu_sec': round(float(msg.process_cpu_sec), 2),
                'resident_memory_mib': round(float(msg.resident_memory_mib), 1),
                'publish_frequency_hz': round(float(msg.publish_frequency_hz), 1),
            }

    def _on_scenario_state(self, msg):
        with self._lock:
            self._state['scenario_name'] = msg.data or 'normal_operation'

    def _on_dyn_enabled(self, msg):
        with self._lock:
            self._state['dynamic_obstacle_enabled'] = bool(msg.data)

    def _on_collision(self, msg):
        with self._lock:
            self._state['collision_count'] = int(msg.data)

    def _on_markers(self, msg):
        actors = {}
        labels = {}
        for m in msg.markers:
            if m.action != 0:  # Marker.ADD == 0
                continue
            if m.ns == 'scenario_actors':
                kind = 'forklift' if m.type == 1 else 'pedestrian'  # CUBE=1, CYLINDER=3
                actors[m.id] = {
                    'id': int(m.id),
                    'kind': kind,
                    'x': round(float(m.pose.position.x), 3),
                    'y': round(float(m.pose.position.y), 3),
                    'yaw': round(_yaw(m.pose.orientation), 3),
                    'radius': round(float(max(m.scale.x, m.scale.y) * 0.5), 3),
                    'name': f'actor_{m.id}',
                }
            elif m.ns == 'scenario_actor_labels':
                labels[m.id] = m.text
        for mid, text in labels.items():
            if mid in actors:
                actors[mid]['name'] = text
        with self._lock:
            self._state['actors'] = [actors[k] for k in sorted(actors)]

    def _on_global_path(self, msg):
        pts = _downsample_path(msg, 240)
        with self._lock:
            self._state['global_path'] = pts

    def _on_local_path(self, msg):
        pts = _downsample_path(msg, 80)
        with self._lock:
            self._state['local_path'] = pts

    def _on_rate_tick(self):
        if self._node is None:
            return
        try:
            names = [f'{ns.rstrip("/")}/{n}' for n, ns in self._node.get_node_names_and_namespaces()]
        except Exception:
            names = []
        with self._lock:
            for topic in LOG_TOPICS:
                delta = self._counts[topic] - self._prev_counts[topic]
                self._prev_counts[topic] = self._counts[topic]
                self._rates[topic] = round(delta / 2.0, 1)
            self._nodes = sorted(set(names))

    # ---------------- 状态读取 ----------------

    def snapshot(self):
        now = time.monotonic()
        with self._lock:
            ages = {k: round(now - v, 2) for k, v in self._ages.items()}
            data = {
                k: v for k, v in self._state.items()
                if k not in ('global_path', 'local_path')
            }
            data['rates'] = dict(self._rates)
            data['ages'] = ages
            data['nodes'] = list(self._nodes)
        with self._goal_lock:
            data['console_mission'] = self._console_mission_locked()
        return _finite(data)

    def map_snapshot(self):
        with self._lock:
            return _finite({
                'odom': self._state['odom'],
                'ground_truth': self._state['ground_truth'],
                'scan_points': list(self._scan_pts),
                'global_path': list(self._state['global_path']),
                'local_path': list(self._state['local_path']),
                'trail': list(self._trail),
                'actors': list(self._state['actors']),
                'scenario_name': self._state['scenario_name'],
                'dynamic_obstacle_enabled': self._state['dynamic_obstacle_enabled'],
                'collision_count': self._state['collision_count'],
                'fault': self._state['fault'],
                'safety': self._state['safety'],
                'mission': self._state['mission'],
                'localization': self._state['localization'],
            })

    def clear_trail(self):
        with self._lock:
            self._trail.clear()
            self._state['global_path'] = []
            self._state['local_path'] = []

    # ---------------- 惰性服务与 Action 调用 ----------------

    def _get_client(self, key):
        if not self._started or self._node is None:
            raise WarehouseRosError(503, 'warehouse_bridge_not_ready')
        with self._lock:
            if key in self._clients:
                return self._clients[key], self._srv_types[key]
            mod_name, cls_name, srv_name = SERVICE_SPECS[key]
            mod = __import__(mod_name, fromlist=[cls_name])
            srv_cls = getattr(mod, cls_name)
            client = self._node.create_client(srv_cls, srv_name)
            self._clients[key] = client
            self._srv_types[key] = srv_cls
            return client, srv_cls

    def call_service(self, key, **fields):
        client, srv_cls = self._get_client(key)
        srv_name = SERVICE_SPECS[key][2]
        if not client.wait_for_service(timeout_sec=min(3.0, self.service_timeout)):
            raise WarehouseRosError(503, 'warehouse_service_unavailable', service=srv_name)
        req = srv_cls.Request()
        for k, v in fields.items():
            setattr(req, k, v)
        done = threading.Event()
        fut = client.call_async(req)
        fut.add_done_callback(lambda _f: done.set())
        if not done.wait(self.service_timeout):
            raise WarehouseRosError(504, 'warehouse_service_timeout', service=srv_name)
        res = fut.result()
        out = {}
        for field in res.get_fields_and_field_types():
            out[field] = getattr(res, field)
        if 'accepted' in out and 'success' not in out:
            out['success'] = bool(out['accepted'])
        return _finite(out)

    def _get_action_client(self):
        if not self._started or self._node is None:
            raise WarehouseRosError(503, 'warehouse_bridge_not_ready')
        with self._lock:
            if self._action_client is None:
                from rclpy.action import ActionClient
                from warehouse_robot_interfaces.action import ExecuteMission
                self._action_cls = ExecuteMission
                self._action_client = ActionClient(self._node, ExecuteMission, '/warehouse/execute_mission')
            return self._action_client, self._action_cls

    def _console_mission_locked(self):
        return {
            'active': not self._goal_result_event.is_set(),
            'feedback': self._goal_feedback,
            'result': self._goal_result,
            'stamp': self._goal_stamp,
        }

    def reset_console_mission(self):
        with self._goal_lock:
            self._goal_handle = None
            self._goal_result = None
            self._goal_feedback = None
            self._goal_stamp = None
            self._goal_result_event.set()

    def start_mission(self, pickup, dropoff, charger):
        client, action_cls = self._get_action_client()
        if not client.wait_for_server(timeout_sec=min(5.0, self.service_timeout)):
            raise WarehouseRosError(503, 'warehouse_service_unavailable', service='/warehouse/execute_mission')
        from geometry_msgs.msg import Pose2D
        goal = action_cls.Goal()
        goal.pickup = Pose2D(x=float(pickup['x']), y=float(pickup['y']), theta=float(pickup.get('theta', 0.0)))
        goal.dropoff = Pose2D(x=float(dropoff['x']), y=float(dropoff['y']), theta=float(dropoff.get('theta', 0.0)))
        goal.charger = Pose2D(x=float(charger['x']), y=float(charger['y']), theta=float(charger.get('theta', 0.0)))

        with self._goal_lock:
            self._goal_result = None
            self._goal_feedback = None
            self._goal_stamp = time.time()
            self._goal_result_event.clear()

        def on_feedback(fb_msg):
            fb = fb_msg.feedback
            with self._goal_lock:
                self._goal_feedback = {
                    'stage': fb.stage,
                    'progress': round(float(fb.progress), 3),
                    'x': round(float(fb.current_pose.x), 3),
                    'y': round(float(fb.current_pose.y), 3),
                }

        accepted_evt = threading.Event()
        send_fut = client.send_goal_async(goal, feedback_callback=on_feedback)
        send_fut.add_done_callback(lambda _f: accepted_evt.set())
        if not accepted_evt.wait(self.service_timeout):
            with self._goal_lock:
                self._goal_result_event.set()
            raise WarehouseRosError(504, 'warehouse_service_timeout', service='/warehouse/execute_mission')
        handle = send_fut.result()
        if handle is None or not handle.accepted:
            with self._goal_lock:
                self._goal_result = {'success': False, 'final_state': 'REJECTED', 'message': 'mission goal rejected'}
                self._goal_result_event.set()
            return {'success': False, 'final_state': 'REJECTED', 'message': 'mission goal rejected'}

        with self._goal_lock:
            self._goal_handle = handle

        def on_result(res_fut):
            try:
                wrapped = res_fut.result()
                r = wrapped.result
                res_dict = {'success': bool(r.success), 'final_state': r.final_state, 'message': r.message}
            except Exception as exc:
                res_dict = {'success': False, 'final_state': 'ERROR', 'message': str(exc)}
            with self._goal_lock:
                self._goal_result = res_dict
                self._goal_handle = None
                self._goal_result_event.set()

        res_fut = handle.get_result_async()
        res_fut.add_done_callback(on_result)
        return {'success': True, 'accepted': True, 'message': 'mission started'}

    def wait_mission_result(self, timeout=180.0, cancel_event=None):
        deadline = time.monotonic() + float(timeout)
        while time.monotonic() < deadline:
            if cancel_event is not None and cancel_event.is_set():
                try:
                    self.cancel_mission()
                except Exception:
                    pass
                return {'success': False, 'final_state': 'CANCELED', 'message': 'canceled by user'}
            if self._goal_result_event.wait(0.25):
                with self._goal_lock:
                    return dict(self._goal_result or {'success': False, 'final_state': 'UNKNOWN', 'message': ''})
        try:
            self.cancel_mission()
        except Exception:
            pass
        return {'success': False, 'final_state': 'TIMEOUT', 'message': f'mission timeout after {timeout}s'}

    def cancel_mission(self):
        with self._goal_lock:
            handle = self._goal_handle
        if handle is not None:
            done = threading.Event()
            fut = handle.cancel_goal_async()
            fut.add_done_callback(lambda _f: done.set())
            done.wait(min(4.0, self.service_timeout))
            return {'success': True, 'message': 'cancel requested'}
        return self.call_service('control_mission', mission_id='', command=3)
