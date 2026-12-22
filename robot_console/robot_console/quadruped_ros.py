"""四足机器狗 ROS 2 桥接（quadruped_ros.py）。

运行在独立的 rclpy Context 与 ROS_DOMAIN_ID（默认 95）上，与主建图/导航仿真（0）、
割草仿真（93）和仓储仿真（94）完全隔离。为避免内存占用和 OOM：
  * rclpy 与 quadruped_interfaces 仅在 start() 时按需导入；
  * 轻量模式（lite=True）不订阅非必要的控制/执行器/通信/HMI/可靠性诊断话题；
  * 所有 Service 客户端均按需惰性创建，平时不占用额外 DDS 端点；
  * 仿真停止时由 QuadrupedService 主动调用 shutdown() 释放上下文并回收缓存。
"""
from collections import deque
import math
import threading
import time

LOG_TOPICS = (
    '/joint_states',
    '/quadruped/odom',
    '/quadruped/foot_contacts',
    '/quadruped/robot_state',
    '/quadruped/safety_state',
    '/quadruped/estimation_state',
    '/quadruped/perception_state',
    '/quadruped/power_state',
    '/quadruped/energy_metrics',
    '/quadruped/sensor_health_state',
)

SERVICE_SPECS = {
    'set_state': ('quadruped_interfaces.srv', 'SetState', '/quadruped/control/set_state'),
    'recover': ('std_srvs.srv', 'Trigger', '/quadruped/control/recover'),
    'safety_reset': ('std_srvs.srv', 'Trigger', '/quadruped/safety/reset'),
    'emergency_stop': ('std_srvs.srv', 'Trigger', '/quadruped/safety/emergency_stop'),
    'inject_fault': ('quadruped_interfaces.srv', 'InjectFault', '/quadruped/faults/inject'),
    'set_perception_profile': (
        'quadruped_interfaces.srv', 'SetPerceptionProfile', '/quadruped/perception/set_profile'
    ),
    'set_power_profile': (
        'quadruped_interfaces.srv', 'SetPowerProfile', '/quadruped/power/set_profile'
    ),
    'set_endurance_profile': (
        'quadruped_interfaces.srv', 'SetEnduranceProfile', '/quadruped/power/set_endurance_profile'
    ),
    'reset_endurance': ('std_srvs.srv', 'Trigger', '/quadruped/power/reset_endurance'),
    'set_sensor_profile': (
        'quadruped_interfaces.srv', 'SetSensorProfile', '/quadruped/sensor_health/set_profile'
    ),
    'reset_sensor_health': ('std_srvs.srv', 'Trigger', '/quadruped/sensor_health/reset'),
    'send_operator_command': (
        'quadruped_interfaces.srv', 'SendOperatorCommand', '/quadruped/hmi/send_command'
    ),
}


class QuadrupedRosError(Exception):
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


class QuadrupedBridge:
    """四足机器狗仿真 ROS 2 桥接节点（按需启动，停止时完整释放）。"""

    def __init__(self, domain_id=95, service_timeout=8.0, lite_mode=False, logger=None):
        self.domain_id = int(domain_id)
        self.service_timeout = float(service_timeout)
        self.lite_mode = bool(lite_mode)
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
        self._state = self._empty_state()
        self._trail = deque(maxlen=360)
        self._counts = {name: 0 for name in LOG_TOPICS}
        self._prev_counts = {name: 0 for name in LOG_TOPICS}
        self._rates = {name: 0.0 for name in LOG_TOPICS}
        self._ages = {}
        self._nodes = []

    @staticmethod
    def _empty_state():
        return {
            'odom': None,
            'joints': {},
            'joint_velocities': {},
            'contacts': None,
            'robot': None,
            'safety': None,
            'estimation': None,
            'perception': None,
            'footholds': None,
            'power': None,
            'energy': None,
            'sensor_health': None,
            'control_metrics': None,
            'actuator': None,
            'communication': None,
            'hmi': None,
            'reliability': None,
            'active_fault': None,
            'nodes': [],
            'ages': {},
            'rates': {},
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

    def start(self, lite_mode=None):
        with self._lock:
            if lite_mode is not None:
                self.lite_mode = bool(lite_mode)
            if self._started:
                return
            try:
                self._start_locked()
                self._started = True
                self._error = None
            except Exception as exc:
                self._error = str(exc)
                self._shutdown_locked()
                self._log('error', f'四足机器狗 ROS 桥接启动失败：{exc}')
                raise QuadrupedRosError(503, 'quadruped_ros_unavailable', reason=str(exc)) from exc

    def _start_locked(self):
        import rclpy
        from rclpy.context import Context
        from rclpy.executors import SingleThreadedExecutor
        from nav_msgs.msg import Odometry
        from sensor_msgs.msg import JointState
        from quadruped_interfaces.msg import (
            ActuatorState,
            CommunicationState,
            ControlMetrics,
            EnergyMetrics,
            EstimationState,
            FaultCommand,
            FootContactState,
            FootholdPlan,
            HmiState,
            PerceptionState,
            PowerState,
            ReliabilityState,
            RobotState,
            SafetyState,
            SensorHealthState,
        )

        self._ctx = Context()
        rclpy.init(context=self._ctx, domain_id=self.domain_id)
        self._node = rclpy.create_node('quadruped_console_bridge', context=self._ctx)
        self._executor = SingleThreadedExecutor(context=self._ctx)
        self._executor.add_node(self._node)

        n = self._node
        # 核心运动、安全、感知、能耗与传感器健康话题（深度保持紧凑，减少内存占用）
        n.create_subscription(JointState, '/joint_states', self._on_joints, 5)
        n.create_subscription(Odometry, '/quadruped/odom', self._on_odom, 5)
        n.create_subscription(FootContactState, '/quadruped/foot_contacts', self._on_contacts, 5)
        n.create_subscription(RobotState, '/quadruped/robot_state', self._on_robot, 5)
        n.create_subscription(SafetyState, '/quadruped/safety_state', self._on_safety, 5)
        n.create_subscription(EstimationState, '/quadruped/estimation_state', self._on_estimation, 5)
        n.create_subscription(PerceptionState, '/quadruped/perception_state', self._on_perception, 5)
        n.create_subscription(FootholdPlan, '/quadruped/foothold_plan', self._on_footholds, 2)
        n.create_subscription(PowerState, '/quadruped/power_state', self._on_power, 5)
        n.create_subscription(EnergyMetrics, '/quadruped/energy_metrics', self._on_energy, 5)
        n.create_subscription(SensorHealthState, '/quadruped/sensor_health_state', self._on_sensor_health, 5)
        n.create_subscription(FaultCommand, '/quadruped/faults/command', self._on_fault_cmd, 5)

        # 完整模式才按需订阅扩展诊断话题，轻量模式直接跳过避免不必要的话题负载
        if not self.lite_mode:
            n.create_subscription(ControlMetrics, '/quadruped/control_metrics', self._on_control_metrics, 2)
            n.create_subscription(ActuatorState, '/quadruped/actuator_state', self._on_actuator, 2)
            n.create_subscription(CommunicationState, '/quadruped/communication_state', self._on_comm, 2)
            n.create_subscription(HmiState, '/quadruped/hmi_state', self._on_hmi, 2)
            n.create_subscription(ReliabilityState, '/quadruped/reliability_state', self._on_reliability, 2)

        n.create_timer(2.0, self._on_rate_tick)
        self._thread = threading.Thread(target=self._spin, name='quadruped-ros-bridge', daemon=True)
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
        self._trail.clear()
        self._state = self._empty_state()
        self._counts = {name: 0 for name in LOG_TOPICS}
        self._prev_counts = {name: 0 for name in LOG_TOPICS}
        self._rates = {name: 0.0 for name in LOG_TOPICS}
        self._ages = {}
        self._nodes = []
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

    def _on_joints(self, msg):
        pos = {}
        vel = {}
        for i, name in enumerate(msg.name):
            if i < len(msg.position) and math.isfinite(msg.position[i]):
                pos[name] = round(float(msg.position[i]), 4)
            if i < len(msg.velocity) and math.isfinite(msg.velocity[i]):
                vel[name] = round(float(msg.velocity[i]), 4)
        with self._lock:
            self._touch('/joint_states')
            self._state['joints'] = pos
            self._state['joint_velocities'] = vel

    def _on_odom(self, msg):
        p = msg.pose.pose
        pose = {
            'x': round(float(p.position.x), 4),
            'y': round(float(p.position.y), 4),
            'z': round(float(p.position.z), 4),
            'yaw': round(_yaw(p.orientation), 4),
            'linear_x': round(float(msg.twist.twist.linear.x), 4),
            'linear_y': round(float(msg.twist.twist.linear.y), 4),
            'angular_z': round(float(msg.twist.twist.angular.z), 4),
        }
        with self._lock:
            self._touch('/quadruped/odom')
            self._state['odom'] = pose
            pt = [round(pose['x'], 3), round(pose['y'], 3)]
            if not self._trail or math.hypot(pt[0] - self._trail[-1][0], pt[1] - self._trail[-1][1]) >= 0.05:
                self._trail.append(pt)

    def _on_contacts(self, msg):
        with self._lock:
            self._touch('/quadruped/foot_contacts')
            self._state['contacts'] = {
                'front_left': bool(msg.front_left_contact),
                'front_right': bool(msg.front_right_contact),
                'rear_left': bool(msg.rear_left_contact),
                'rear_right': bool(msg.rear_right_contact),
                'forces': {
                    'front_left': round(float(msg.front_left_force), 1),
                    'front_right': round(float(msg.front_right_force), 1),
                    'rear_left': round(float(msg.rear_left_force), 1),
                    'rear_right': round(float(msg.rear_right_force), 1),
                },
            }

    def _on_robot(self, msg):
        with self._lock:
            self._touch('/quadruped/robot_state')
            self._state['robot'] = {
                'state_name': msg.state_name,
                'gait_name': msg.gait_name,
                'command_active': bool(msg.command_active),
                'linear_x': round(float(msg.linear_x), 3),
                'angular_z': round(float(msg.angular_z), 3),
                'error_code': int(msg.error_code),
                'detail': msg.detail,
            }

    def _on_safety(self, msg):
        with self._lock:
            self._touch('/quadruped/safety_state')
            self._state['safety'] = {
                'mode': int(msg.mode),
                'mode_name': msg.mode_name,
                'command_enabled': bool(msg.command_enabled),
                'stop_latched': bool(msg.stop_latched),
                'rejected_command_count': int(msg.rejected_command_count),
                'reason': msg.reason,
            }

    def _on_estimation(self, msg):
        with self._lock:
            self._touch('/quadruped/estimation_state')
            self._state['estimation'] = {
                'state': int(msg.state),
                'state_name': msg.state_name,
                'roll_deg': round(float(msg.roll_deg), 2),
                'pitch_deg': round(float(msg.pitch_deg), 2),
                'contact_count': int(msg.contact_count),
                'reason': msg.reason,
            }

    def _on_perception(self, msg):
        with self._lock:
            self._touch('/quadruped/perception_state')
            self._state['perception'] = {
                'state': int(msg.state),
                'state_name': msg.state_name,
                'terrain_class': msg.terrain_class,
                'map_age_seconds': round(float(msg.map_age_seconds), 3),
                'hole_ratio': round(float(msg.hole_ratio), 3),
                'height_std_dev_m': round(float(msg.height_std_dev_m), 4),
                'sync_error_ms': round(float(msg.sync_error_ms), 2),
                'blind_mode': bool(msg.blind_mode),
                'safe_to_traverse': bool(msg.safe_to_traverse),
                'reason': msg.reason,
            }

    def _on_footholds(self, msg):
        legs = []
        for i, name in enumerate(msg.leg_names):
            legs.append({
                'leg': name,
                'x': round(float(msg.x_m[i]), 3) if i < len(msg.x_m) else 0.0,
                'y': round(float(msg.y_m[i]), 3) if i < len(msg.y_m) else 0.0,
                'z': round(float(msg.z_m[i]), 3) if i < len(msg.z_m) else 0.0,
                'safe': bool(msg.safe[i]) if i < len(msg.safe) else True,
            })
        with self._lock:
            self._state['footholds'] = {
                'terrain_class': msg.terrain_class,
                'all_safe': bool(msg.all_safe),
                'reason': msg.reason,
                'legs': legs,
            }

    def _on_power(self, msg):
        with self._lock:
            self._touch('/quadruped/power_state')
            self._state['power'] = {
                'state': int(msg.state),
                'state_name': msg.state_name,
                'soc_percent': round(float(msg.soc_percent), 2),
                'voltage_v': round(float(msg.voltage_v), 2),
                'current_a': round(float(msg.current_a), 2),
                'temperature_c': round(float(msg.temperature_c), 1),
                'power_w': round(float(msg.power_w), 1),
                'estimated_runtime_minutes': round(float(msg.estimated_runtime_minutes), 1),
                'estimated_range_km': round(float(msg.estimated_range_km), 2),
                'speed_limit_ratio': round(float(msg.speed_limit_ratio), 2),
                'return_home_required': bool(msg.return_home_required),
                'charging': bool(msg.charging),
                'safe_to_operate': bool(msg.safe_to_operate),
                'reason': msg.reason,
            }

    def _on_energy(self, msg):
        with self._lock:
            self._touch('/quadruped/energy_metrics')
            self._state['energy'] = {
                'dynamic_mode': bool(msg.dynamic_mode),
                'estimation_source': msg.estimation_source,
                'instantaneous_power_w': round(float(msg.instantaneous_power_w), 1),
                'average_power_w': round(float(msg.average_power_w), 1),
                'peak_power_w': round(float(msg.peak_power_w), 1),
                'consumed_energy_wh': round(float(msg.consumed_energy_wh), 3),
                'usable_capacity_wh': round(float(msg.usable_capacity_wh), 1),
                'equivalent_runtime_minutes': round(float(msg.equivalent_runtime_minutes), 2),
                'actual_runtime_minutes': round(float(msg.actual_runtime_minutes), 2),
                'equivalent_distance_m': round(float(msg.equivalent_distance_m), 2),
                'actual_distance_m': round(float(msg.actual_distance_m), 2),
                'energy_per_km_wh': round(float(msg.energy_per_km_wh), 1),
                'projected_runtime_minutes': round(float(msg.projected_runtime_minutes), 1),
                'projected_range_km': round(float(msg.projected_range_km), 2),
                'state_of_health': round(float(msg.state_of_health), 2),
                'time_scale': round(float(msg.time_scale), 1),
            }

    def _on_sensor_health(self, msg):
        with self._lock:
            self._touch('/quadruped/sensor_health_state')
            self._state['sensor_health'] = {
                'state': int(msg.state),
                'state_name': msg.state_name,
                'imu_drift_deg': round(float(msg.imu_drift_deg), 3),
                'position_drift_m': round(float(msg.position_drift_m), 4),
                'velocity_bias_mps': round(float(msg.velocity_bias_mps), 4),
                'estimator_residual': round(float(msg.estimator_residual), 4),
                'estimator_latency_ms': round(float(msg.estimator_latency_ms), 2),
                'stuck_encoder_count': int(msg.stuck_encoder_count),
                'rejected_outlier_count': int(msg.rejected_outlier_count),
                'imu_stream_fresh': bool(msg.imu_stream_fresh),
                'finite_estimate': bool(msg.finite_estimate),
                'safe_to_operate': bool(msg.safe_to_operate),
                'reset_required': bool(msg.reset_required),
                'active_fault': msg.active_fault,
                'reason': msg.reason,
            }

    def _on_fault_cmd(self, msg):
        now = time.monotonic()
        with self._lock:
            if msg.fault_type == 'none' or float(msg.duration) <= 0.0:
                self._state['active_fault'] = {'active': False, 'fault_type': 'none', 'value': 0.0, 'remaining': 0.0}
            else:
                self._state['active_fault'] = {
                    'active': True,
                    'fault_type': msg.fault_type,
                    'value': round(float(msg.value), 3),
                    'duration': round(float(msg.duration), 2),
                    'ends_at': now + float(msg.duration),
                }

    def _on_control_metrics(self, msg):
        with self._lock:
            self._state['control_metrics'] = {
                'state_name': msg.state_name,
                'loop_period_ms': round(float(msg.loop_period_ms), 3),
                'loop_p99_ms': round(float(msg.loop_p99_ms), 3),
                'loop_max_ms': round(float(msg.loop_max_ms), 3),
                'host_latency_us': round(float(msg.host_latency_us), 1),
                'mpc_solve_time_ms': round(float(msg.mpc_solve_time_ms), 2),
                'mpc_fallback': bool(msg.mpc_fallback),
                'saturation_ratio': round(float(msg.saturation_ratio), 3),
                'safe_to_execute': bool(msg.safe_to_execute),
                'reason': msg.reason,
            }

    def _on_actuator(self, msg):
        temps = [float(t) for t in msg.motor_temperature_c if math.isfinite(t)]
        currs = [float(c) for c in msg.motor_current_a if math.isfinite(c)]
        with self._lock:
            self._state['actuator'] = {
                'state_name': msg.state_name,
                'max_temperature_c': round(max(temps), 1) if temps else 0.0,
                'max_current_a': round(max(currs), 2) if currs else 0.0,
                'torque_derate_ratio': round(float(msg.torque_derate_ratio), 2),
                'command_latency_ms': round(float(msg.command_latency_ms), 2),
                'feedback_drop_rate': round(float(msg.feedback_drop_rate), 3),
                'safe_to_operate': bool(msg.safe_to_operate),
                'reason': msg.reason,
            }

    def _on_comm(self, msg):
        with self._lock:
            self._state['communication'] = {
                'state_name': msg.state_name,
                'can_load_ratio': round(float(msg.can_load_ratio), 3),
                'can_bus_off_count': int(msg.can_bus_off_count),
                'api_latency_ms': round(float(msg.api_latency_ms), 2),
                'packet_loss_ratio': round(float(msg.packet_loss_ratio), 3),
                'sync_error_ms': round(float(msg.sync_error_ms), 2),
                'command_link_alive': bool(msg.command_link_alive),
                'remote_control_link_alive': bool(msg.remote_control_link_alive),
                'safe_to_operate': bool(msg.safe_to_operate),
                'reason': msg.reason,
            }

    def _on_hmi(self, msg):
        with self._lock:
            self._state['hmi'] = {
                'state_name': msg.state_name,
                'active_source': msg.active_source,
                'last_command': msg.last_command,
                'indicator_mode': msg.indicator_mode,
                'buzzer_active': bool(msg.buzzer_active),
                'app_connected': bool(msg.app_connected),
                'safe_to_operate': bool(msg.safe_to_operate),
                'reason': msg.reason,
            }

    def _on_reliability(self, msg):
        with self._lock:
            self._state['reliability'] = {
                'state_name': msg.state_name,
                'uptime_hours': round(float(msg.uptime_hours), 2),
                'memory_growth_ratio': round(float(msg.memory_growth_ratio), 3),
                'cpu_average_ratio': round(float(msg.cpu_average_ratio), 3),
                'disk_usage_ratio': round(float(msg.disk_usage_ratio), 3),
                'reset_count': int(msg.reset_count),
                'main_process_alive': bool(msg.main_process_alive),
                'safe_to_operate': bool(msg.safe_to_operate),
                'release_ready': bool(msg.release_ready),
                'reason': msg.reason,
            }

    def _on_rate_tick(self):
        with self._lock:
            for topic in LOG_TOPICS:
                cur = self._counts.get(topic, 0)
                prev = self._prev_counts.get(topic, 0)
                self._rates[topic] = round((cur - prev) / 2.0, 1)
                self._prev_counts[topic] = cur
            node = self._node
        if node is not None:
            try:
                names = sorted({name for name, _ns in node.get_node_names_and_namespaces()})
                with self._lock:
                    self._nodes = names
            except Exception:
                pass

    # ---------------- 惰性 Service 调用 ----------------

    def _get_client(self, key):
        with self._lock:
            if not self._started or self._node is None:
                raise QuadrupedRosError(409, 'quadruped_not_running')
            if key in self._clients:
                return self._clients[key], self._srv_types[key]
            spec = SERVICE_SPECS.get(key)
            if spec is None:
                raise QuadrupedRosError(400, 'quadruped_unknown_service', service=key)
            mod_name, cls_name, srv_name = spec
            mod = __import__(mod_name, fromlist=[cls_name])
            srv_cls = getattr(mod, cls_name)
            client = self._node.create_client(srv_cls, srv_name)
            self._clients[key] = client
            self._srv_types[key] = srv_cls
            return client, srv_cls

    def call_service(self, key, fields=None, timeout=None):
        client, srv_cls = self._get_client(key)
        wait_s = float(self.service_timeout if timeout is None else timeout)
        if not client.wait_for_service(timeout_sec=min(wait_s, 4.0)):
            raise QuadrupedRosError(503, 'quadruped_service_unavailable', service=SERVICE_SPECS[key][2])
        req = srv_cls.Request()
        for k, v in (fields or {}).items():
            if hasattr(req, k):
                setattr(req, k, v)
        t0 = time.monotonic()
        future = client.call_async(req)
        done = threading.Event()
        future.add_done_callback(lambda _f: done.set())
        if not done.wait(wait_s):
            raise QuadrupedRosError(504, 'quadruped_service_timeout', service=SERVICE_SPECS[key][2])
        resp = future.result()
        latency_ms = round((time.monotonic() - t0) * 1000.0, 2)
        out = {'latency_ms': latency_ms}
        for attr in ('accepted', 'success', 'message', 'error_code', 'sequence', 'mapped_target'):
            if hasattr(resp, attr):
                out[attr] = getattr(resp, attr)
        if 'accepted' in out and 'success' not in out:
            out['success'] = bool(out['accepted'])
        elif 'success' in out and 'accepted' not in out:
            out['accepted'] = bool(out['success'])
        return out

    def clear_trail(self):
        with self._lock:
            self._trail.clear()

    def snapshot(self):
        now = time.monotonic()
        with self._lock:
            state = dict(self._state)
            ages = {k: round(max(0.0, now - t), 2) for k, t in self._ages.items()}
            fault = state.get('active_fault')
            if isinstance(fault, dict) and fault.get('active'):
                rem = max(0.0, float(fault.get('ends_at', 0.0)) - now)
                if rem <= 0.0:
                    fault = {'active': False, 'fault_type': 'none', 'value': 0.0, 'remaining': 0.0}
                    self._state['active_fault'] = fault
                else:
                    fault = {
                        'active': True,
                        'fault_type': fault['fault_type'],
                        'value': fault['value'],
                        'duration': fault['duration'],
                        'remaining': round(rem, 2),
                    }
            state['active_fault'] = fault
            state['ages'] = ages
            state['rates'] = dict(self._rates)
            state['nodes'] = list(self._nodes)
            state['trail'] = list(self._trail)
            state['bridge_started'] = self._started
            state['lite_mode'] = self.lite_mode
            state['bridge_error'] = self._error
            return _finite(state)
