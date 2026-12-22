"""四足机器狗仿真业务逻辑（quadruped_service.py）。

在控制台后端中驱动工程内 quadruped_robot_ws（v0.8.0）：
  * 仿真启停：支持完整 SIL（quadruped_sil）与超轻量低内存模式（quadruped_lite），
    独立 ROS_DOMAIN_ID=95；桥接节点严格按需启动，停止仿真立即释放避免内存 OOM；
  * 3D 模型与地形实验室：支持宇树 Unitree Go2 / Go2-Edu / 通用四足 3D 展示模型，
    内置硬质平地、低摩擦冰面、软地草坪、15°坡道、4 级标准楼梯 5 大地形测试区；
  * 步态与续航任务：支持 IDLE/STAND/WALK/TROT/LIE_DOWN 状态切换、7 套 0.8.0 动态续航工况预设、
    内置巡检/爬坡/续航自动化任务编排；
  * 故障注入：覆盖全部 46 类原生故障注入 + 14 套定时自动恢复故障窗口（含定位漂移/跳变、
    相机遮挡/障碍物致盲、感知断流、IMU 失稳、足端触地丢失、执行器过温、低电量、CAN 离线等）；
  * 自动化测试：127 个原生场景库执行、异常场景定制仿真、可靠性测试、压力测试与性能/续航测试，
    统一导出 JSON / Markdown / JUnit XML 证据。
"""
from collections import deque
import gc
import json
import math
import os
from pathlib import Path
import re
import subprocess
import threading
import time
import uuid
import xml.etree.ElementTree as ET

import psutil
import yaml

from .quadruped_ros import QuadrupedBridge, QuadrupedRosError, _finite

ROBOT_MODELS = ('unitree_go2', 'unitree_go2_w', 'go2_edu', 'generic_quadruped')
BACKENDS = ('full', 'lite')

STATES = ('IDLE', 'STAND', 'WALK', 'TROT', 'LIE_DOWN')

TERRAIN_PROFILES = ('flat', 'low_friction', 'soft_ground', 'slope', 'stairs')

# 与 quadruped_gazebo/worlds/terrain_lab.world 保持一致的 10m x 10m 地形实验室几何
TERRAIN_LAB_LAYOUT = {
    'width': 10.0,
    'height': 10.0,
    'zones': [
        {
            'id': 'hard_flat', 'kind': 'hard_flat', 'name': '硬质平地',
            'x': 0.0, 'y': 0.0, 'z': 0.0, 'w': 8.0, 'h': 8.0, 'thickness': 0.10,
            'mu': 1.0, 'entry': {'x': 0.0, 'y': 0.0, 'yaw': 0.0},
        },
        {
            'id': 'low_friction', 'kind': 'low_friction', 'name': '低摩擦通道 (μ=0.18)',
            'x': -1.5, 'y': -3.0, 'z': 0.006, 'w': 3.5, 'h': 1.2, 'thickness': 0.012,
            'mu': 0.18, 'entry': {'x': -3.0, 'y': -3.0, 'yaw': 0.0},
        },
        {
            'id': 'soft_ground', 'kind': 'soft_ground', 'name': '软地草坪 (μ=0.70)',
            'x': -3.0, 'y': 2.5, 'z': 0.015, 'w': 1.8, 'h': 1.8, 'thickness': 0.03,
            'mu': 0.70, 'entry': {'x': -3.8, 'y': 2.5, 'yaw': 0.0},
        },
        {
            'id': 'slope_up', 'kind': 'slope', 'name': '15° 标准坡道',
            'x': 3.0, 'y': 2.4, 'z': 0.388, 'w': 3.0, 'h': 1.5, 'thickness': 0.12,
            'pitch_rad': 0.261799, 'mu': 0.90, 'entry': {'x': 4.6, 'y': 2.4, 'yaw': 3.1416},
        },
        {
            'id': 'stairs_up', 'kind': 'stairs', 'name': '12cm 四级楼梯',
            'x': 2.725, 'y': -2.3, 'z': 0.24, 'w': 1.40, 'h': 1.4, 'thickness': 0.48,
            'steps': [
                {'x': 2.20, 'y': -2.3, 'z': 0.06, 'w': 0.35, 'h': 1.4, 'd': 0.12},
                {'x': 2.55, 'y': -2.3, 'z': 0.12, 'w': 0.35, 'h': 1.4, 'd': 0.24},
                {'x': 2.90, 'y': -2.3, 'z': 0.18, 'w': 0.35, 'h': 1.4, 'd': 0.36},
                {'x': 3.25, 'y': -2.3, 'z': 0.24, 'w': 0.35, 'h': 1.4, 'd': 0.48},
            ],
            'entry': {'x': 1.7, 'y': -2.3, 'yaw': 0.0},
        },
    ],
}

# 0.8.0 七套动态续航工况预设
ENDURANCE_PRESETS = {
    'standard_walk': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': 25.0,
        'electronics_power_w': 35.0, 'nominal_drive_power_w': 165.0,
        'drive_efficiency': 0.82, 'regeneration_efficiency': 0.10,
        'internal_resistance_ohm': 0.08, 'motion_power_scale': 12.0, 'time_scale': 20.0,
    },
    'flat_trot': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': 25.0,
        'electronics_power_w': 35.0, 'nominal_drive_power_w': 220.0,
        'drive_efficiency': 0.80, 'regeneration_efficiency': 0.12,
        'internal_resistance_ohm': 0.08, 'motion_power_scale': 16.0, 'time_scale': 20.0,
    },
    'standby': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': 25.0,
        'electronics_power_w': 35.0, 'nominal_drive_power_w': 0.0,
        'drive_efficiency': 0.82, 'regeneration_efficiency': 0.10,
        'internal_resistance_ohm': 0.08, 'motion_power_scale': 8.0, 'time_scale': 50.0,
    },
    'high_load_trot': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': 28.0,
        'electronics_power_w': 40.0, 'nominal_drive_power_w': 280.0,
        'drive_efficiency': 0.78, 'regeneration_efficiency': 0.08,
        'internal_resistance_ohm': 0.09, 'motion_power_scale': 22.0, 'time_scale': 20.0,
    },
    'slope_walk': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': 25.0,
        'electronics_power_w': 35.0, 'nominal_drive_power_w': 245.0,
        'drive_efficiency': 0.79, 'regeneration_efficiency': 0.10,
        'internal_resistance_ohm': 0.08, 'motion_power_scale': 18.0, 'time_scale': 20.0,
    },
    'cold_battery': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 1.0, 'ambient_temperature_c': -10.0,
        'electronics_power_w': 42.0, 'nominal_drive_power_w': 185.0,
        'drive_efficiency': 0.76, 'regeneration_efficiency': 0.05,
        'internal_resistance_ohm': 0.14, 'motion_power_scale': 14.0, 'time_scale': 20.0,
    },
    'aged_battery': {
        'dynamic_mode': True, 'capacity_wh': 500.0, 'initial_soc_percent': 100.0,
        'state_of_health': 0.75, 'ambient_temperature_c': 25.0,
        'electronics_power_w': 35.0, 'nominal_drive_power_w': 175.0,
        'drive_efficiency': 0.80, 'regeneration_efficiency': 0.08,
        'internal_resistance_ohm': 0.13, 'motion_power_scale': 13.0, 'time_scale': 20.0,
    },
}

MISSION_PRESETS = {
    'patrol_walk': {
        'gait': 'WALK', 'linear_x': 0.25, 'angular_z': 0.15, 'duration': 18.0,
        'terrain': 'flat', 'endurance_preset': 'standard_walk',
    },
    'fast_trot': {
        'gait': 'TROT', 'linear_x': 0.42, 'angular_z': 0.22, 'duration': 20.0,
        'terrain': 'flat', 'endurance_preset': 'flat_trot',
    },
    'slope_climb': {
        'gait': 'WALK', 'linear_x': 0.18, 'angular_z': 0.0, 'duration': 16.0,
        'terrain': 'slope', 'endurance_preset': 'slope_walk',
    },
    'stairs_ascend': {
        'gait': 'WALK', 'linear_x': 0.15, 'angular_z': 0.0, 'duration': 16.0,
        'terrain': 'stairs', 'endurance_preset': 'slope_walk',
    },
    'cold_endurance': {
        'gait': 'TROT', 'linear_x': 0.30, 'angular_z': 0.10, 'duration': 24.0,
        'terrain': 'low_friction', 'endurance_preset': 'cold_battery',
    },
}

# 与 quadruped_fault_injection/validation.py 保持一致的全部 46 类原生故障
ALLOWED_FAULTS = (
    'none',
    'imu_roll_deg', 'imu_pitch_deg', 'imu_dropout',
    'front_left_contact_loss', 'front_right_contact_loss',
    'rear_left_contact_loss', 'rear_right_contact_loss',
    'all_contact_loss', 'joint_command_freeze',
    'perception_dropout', 'map_freeze', 'camera_occlusion',
    'mpc_infeasible', 'control_overrun', 'torque_limit_bypass',
    'actuator_overcurrent', 'actuator_overtemperature', 'feedback_dropout',
    'joint_bus_disconnect', 'joint_stall',
    'battery_undervoltage', 'battery_overcurrent',
    'battery_overtemperature', 'battery_low_soc',
    'can_bus_off', 'can_error_burst', 'command_link_loss', 'rc_link_loss',
    'malformed_command', 'time_sync_drift', 'control_watchdog_timeout',
    'main_process_crash', 'storage_full', 'resource_leak',
    'watchdog_false_trigger', 'api_overload', 'regression_degradation',
    'imu_freeze', 'imu_outlier', 'imu_high_noise', 'encoder_stuck',
    'contact_false_positive', 'contact_false_negative', 'estimator_nan',
    'estimator_jump', 'estimator_delay',
)

FAULT_WINDOW_PRESETS = {
    'estimator_jump': {
        'default_duration': 6.0, 'fault_type': 'estimator_jump', 'value': 1.2, 'recover_after': True,
    },
    'estimator_delay': {
        'default_duration': 6.0, 'fault_type': 'estimator_delay', 'value': 220.0, 'recover_after': False,
    },
    'estimator_nan': {
        'default_duration': 4.0, 'fault_type': 'estimator_nan', 'value': 1.0, 'recover_after': True,
    },
    'camera_occlusion': {
        'default_duration': 8.0, 'fault_type': 'camera_occlusion', 'value': 0.92, 'recover_after': True,
    },
    'perception_dropout': {
        'default_duration': 5.0, 'fault_type': 'perception_dropout', 'value': 1.0, 'recover_after': True,
    },
    'map_freeze': {
        'default_duration': 5.0, 'fault_type': 'map_freeze', 'value': 1.0, 'recover_after': True,
    },
    'imu_roll_unstable': {
        'default_duration': 4.0, 'fault_type': 'imu_roll_deg', 'value': 24.0, 'recover_after': True,
    },
    'imu_dropout': {
        'default_duration': 4.0, 'fault_type': 'imu_dropout', 'value': 1.0, 'recover_after': True,
    },
    'all_contact_loss': {
        'default_duration': 4.0, 'fault_type': 'all_contact_loss', 'value': 1.0, 'recover_after': True,
    },
    'encoder_stuck': {
        'default_duration': 4.0, 'fault_type': 'encoder_stuck', 'value': 1.0, 'recover_after': True,
    },
    'actuator_overtemp': {
        'default_duration': 6.0, 'fault_type': 'actuator_overtemperature', 'value': 95.0, 'recover_after': True,
    },
    'battery_low_soc': {
        'default_duration': 8.0, 'fault_type': 'battery_low_soc', 'value': 12.0, 'recover_after': False,
    },
    'can_bus_off': {
        'default_duration': 4.0, 'fault_type': 'can_bus_off', 'value': 1.0, 'recover_after': True,
    },
    'control_watchdog': {
        'default_duration': 4.0, 'fault_type': 'control_watchdog_timeout', 'value': 1.0, 'recover_after': True,
    },
}

ABNORMAL_TYPES = (
    'localization_drift',
    'estimator_delay',
    'estimator_nan',
    'obstacle_blind',
    'perception_dropout',
    'map_freeze',
    'imu_roll_unstable',
    'imu_dropout',
    'all_contact_loss',
    'encoder_stuck',
    'actuator_overtemp',
    'battery_low_soc',
    'can_bus_off',
    'command_link_loss',
    'control_watchdog',
    'emergency_stop',
)

STRESS_KINDS = ('gait_storm', 'fault_storm', 'terrain_storm', 'hmi_storm', 'mixed')


class QuadrupedError(Exception):
    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


class JobCancelled(Exception):
    pass


def _finite_float(value, name, minimum=None, maximum=None):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    if not math.isfinite(number):
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    if minimum is not None and number < minimum:
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    if maximum is not None and number > maximum:
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    return number


def _clamp_int(value, name, minimum, maximum):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    if isinstance(value, bool) or number < minimum or number > maximum:
        raise QuadrupedError(400, 'quadruped_invalid_field', field=name)
    return number


def _bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip().lower() in ('1', 'true', 'yes', 'on')
    return bool(value)


def _safe_name(text):
    return re.sub(r'[^A-Za-z0-9_.-]+', '_', str(text)).strip('_') or 'item'


def _latency_stats(values_ms):
    if not values_ms:
        return {'count': 0}
    ordered = sorted(float(v) for v in values_ms)
    n = len(ordered)
    return {
        'count': n,
        'min_ms': round(ordered[0], 2),
        'avg_ms': round(sum(ordered) / n, 2),
        'p50_ms': round(ordered[min(n - 1, int(0.50 * (n - 1)))], 2),
        'p95_ms': round(ordered[min(n - 1, int(0.95 * (n - 1)))], 2),
        'max_ms': round(ordered[-1], 2),
    }


class FaultWindow:
    """定时故障窗口：注入并在倒计时结束后自动清除与复位。"""

    def __init__(self, service):
        self._service = service
        self._lock = threading.RLock()
        self._timer = None
        self._state = None

    def status(self):
        with self._lock:
            if self._state is None:
                return {'active': False}
            rem = max(0.0, self._state['ends_at'] - time.monotonic())
            return {
                'active': True,
                'preset': self._state['preset'],
                'duration': self._state['duration'],
                'remaining': round(rem, 2),
            }

    def start(self, preset, duration=None):
        preset = str(preset or '').strip()
        if preset not in FAULT_WINDOW_PRESETS:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='preset')
        spec = FAULT_WINDOW_PRESETS[preset]
        dur = _finite_float(
            spec['default_duration'] if duration is None else duration,
            'duration', 0.5, 30.0,
        )
        self.cancel()
        self._service.require_running()
        self._service.inject_fault({
            'fault_type': spec['fault_type'],
            'value': spec['value'],
            'duration': dur,
        })
        with self._lock:
            self._state = {
                'preset': preset,
                'duration': dur,
                'ends_at': time.monotonic() + dur,
                'recover_after': bool(spec.get('recover_after', True)),
            }
            timer = threading.Timer(dur + 0.3, self._on_expire, args=(preset,))
            timer.daemon = True
            self._timer = timer
            timer.start()
        return self.status()

    def _on_expire(self, preset):
        with self._lock:
            if self._state is None or self._state['preset'] != preset:
                return
            recover_after = self._state['recover_after']
            self._state = None
            self._timer = None
        try:
            self._service.clear_fault(auto_recover=recover_after)
        except Exception:
            pass

    def cancel(self):
        with self._lock:
            timer, self._timer = self._timer, None
            state, self._state = self._state, None
        if timer is not None:
            timer.cancel()
        if state is not None:
            try:
                self._service.clear_fault(auto_recover=True)
            except Exception:
                pass
        return {'active': False}


class QuadrupedService:
    """四足机器狗仿真核心服务：生命周期、按需桥接、宇树 Go2 模型控制、故障注入与测试调度。"""

    def __init__(self, cfg, procs, control=None, logger=None):
        options = cfg.get('quadruped') or {}
        self.cfg = options
        self.enabled = bool(options.get('enabled', True))
        self.stack_name = str(options.get('stack') or 'quadruped_sil')
        self.lite_stack_name = str(options.get('lite_stack') or 'quadruped_lite')
        self.domain_id = int(options.get('ros_domain_id', 95))
        self.workspace = str(options.get('workspace') or '')
        self.scenarios_dir = Path(options.get('scenarios_dir') or os.path.join(self.workspace, 'scenarios'))
        self.results_dir = Path(options.get('results_dir') or os.path.expanduser('~/robot_console_data/quadruped/results'))
        self.runs_dir = Path(options.get('runs_dir') or os.path.expanduser('~/robot_console_data/quadruped/runs'))
        self.reports_dir = Path(options.get('reports_dir') or os.path.expanduser('~/robot_console_data/quadruped/reports'))
        self.models = list(options.get('models') or ROBOT_MODELS)
        self.default_model = options.get('default_model') if options.get('default_model') in self.models else self.models[0]
        self.backends = list(options.get('backends') or BACKENDS)
        self.default_backend = options.get('default_backend') if options.get('default_backend') in self.backends else self.backends[0]
        self.service_timeout = float(options.get('service_timeout', 8.0))
        self.scenario_timeout = float(options.get('scenario_timeout', 180.0))
        self.procs = procs
        self.control = control
        self.logger = logger

        self._lock = threading.RLock()
        self._bridge = None
        self._bridge_error = None
        self._active_backend = self.default_backend
        self._active_model = self.default_model
        self._active_terrain = 'flat'
        self._active_endurance = 'standard_walk'
        self._obstacle_x = 0.55
        self._occlusion_ratio = 0.0
        self.audit = deque(maxlen=300)
        self.window = FaultWindow(self)

        # 巡检/续航任务线程
        self._mission_lock = threading.RLock()
        self._mission_thread = None
        self._mission_cancel = threading.Event()
        self._mission_pause = threading.Event()
        self._mission_state = {
            'status': 'idle', 'preset': None, 'gait': 'WALK',
            'linear_x': 0.25, 'angular_z': 0.0, 'duration': 0.0,
            'elapsed': 0.0, 'progress': 0.0, 'message': '',
        }

        # 自动化测试任务队列
        self._jobs_lock = threading.RLock()
        self._active_job_id = None
        self._job_cancel = threading.Event()
        self._job_thread = None
        self._jobs = self._load_jobs()

    # ---------------- 基础与按需桥接 ----------------

    def _require_enabled(self):
        if not self.enabled:
            raise QuadrupedError(404, 'quadruped_disabled')

    def _active_stack(self):
        if self.procs is None:
            return None, None
        for name in (self.stack_name, self.lite_stack_name):
            stack = self.procs.get(name)
            if stack is not None and stack.state() in ('running', 'stopping'):
                return name, stack
        return None, None

    def _stack_info(self):
        """当前运行的（或正在停止的）四足仿真进程信息，供状态页显示运行/停止中。"""
        _, stack = self._active_stack()
        return stack.info() if stack is not None else None

    def _console_restarting(self):
        restarting = getattr(self.control, 'restarting', None) if self.control is not None else None
        return bool(restarting is not None and restarting.is_set())

    def is_running(self):
        name, stack = self._active_stack()
        return name is not None and stack.state() == 'running'

    def require_running(self):
        self._require_enabled()
        if not self.is_running():
            raise QuadrupedError(409, 'quadruped_not_running')
        return self._ensure_bridge()

    def _ensure_bridge(self):
        with self._lock:
            if self._bridge is not None and self._bridge.started:
                return self._bridge
            lite = self._active_backend == 'lite'
            bridge = QuadrupedBridge(
                domain_id=self.domain_id,
                service_timeout=self.service_timeout,
                lite_mode=lite,
                logger=self.logger,
            )
            try:
                bridge.start(lite_mode=lite)
            except QuadrupedRosError as exc:
                self._bridge_error = str(exc.params.get('reason', exc))
                raise
            self._bridge = bridge
            self._bridge_error = None
            return bridge

    def _shutdown_bridge(self):
        with self._lock:
            bridge, self._bridge = self._bridge, None
            self._bridge_error = None
        if bridge is not None:
            bridge.shutdown()
        gc.collect()

    def _record_audit(self, action, detail=''):
        self.audit.appendleft({
            'time': time.time(),
            'action': str(action),
            'detail': str(detail),
        })

    # ---------------- 生命周期 ----------------

    def start_simulation(self, body=None):
        self._require_enabled()
        body = body or {}
        backend = str(body.get('backend') or self._active_backend or self.default_backend).strip()
        if backend not in self.backends:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='backend')
        model = str(body.get('model') or self._active_model or self.default_model).strip()
        if model not in self.models:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='model')
        terrain = str(body.get('terrain') or self._active_terrain or 'flat').strip()
        if terrain not in TERRAIN_PROFILES:
            terrain = 'flat'
        time_scale = _finite_float(body.get('time_scale', 20.0), 'time_scale', 1.0, 200.0)
        dynamic_power = _bool(body.get('dynamic_power', True), True)

        if self.procs is None:
            raise QuadrupedError(503, 'quadruped_procs_unavailable')
        if self._console_restarting():
            raise QuadrupedError(409, 'console_restarting')
        target_stack = self.lite_stack_name if backend == 'lite' else self.stack_name
        if self.procs.get(target_stack) is None:
            raise QuadrupedError(404, 'quadruped_stack_missing', stack=target_stack)

        # 上一次停止还在收尾时先等它结束，避免 procs.start 抛出 StackRunning 变成 500
        cur_name, cur_stack = self._active_stack()
        if cur_name is not None and cur_stack is not None and cur_stack.state() == 'stopping':
            try:
                self.procs.stop(cur_name)
            except Exception as exc:
                raise QuadrupedError(409, 'quadruped_stopping', reason=str(exc)) from exc
            cur_name, cur_stack = self._active_stack()
            if cur_name is not None and cur_stack is not None and cur_stack.state() == 'stopping':
                raise QuadrupedError(409, 'quadruped_stopping')

        # 停止已运行的另一模式，释放内存
        if cur_name is not None and cur_name != target_stack:
            self.stop_simulation()
            cur_name = None

        self._active_backend = backend
        self._active_model = model
        self._active_terrain = terrain

        extra = [
            f'dynamic_power:={"true" if dynamic_power else "false"}',
            f'time_scale:={time_scale:.1f}',
        ]
        started = False
        if cur_name is None:
            from .process_manager import StackClosing, StackRunning
            try:
                self.procs.start(target_stack, extra, preset=f'{backend}:{model}:{terrain}', origin='quadruped')
                started = True
            except StackRunning as exc:
                raise QuadrupedError(409, 'quadruped_already_running') from exc
            except StackClosing as exc:
                raise QuadrupedError(409, 'console_restarting') from exc
            except OSError as exc:
                raise QuadrupedError(500, 'quadruped_start_failed', reason=str(exc)) from exc
            except Exception as exc:
                self._record_audit('start_failed', f'{target_stack}: {exc}')
                raise QuadrupedError(500, 'quadruped_start_failed', reason=str(exc)) from exc
        try:
            bridge = self._ensure_bridge()
        except Exception:
            # 仿真进程已拉起但 ROS 桥接失败：回滚进程避免留下无法控制的孤儿仿真
            if started:
                self._shutdown_bridge()
                try:
                    self.procs.stop(target_stack)
                except Exception:
                    pass
            raise
        self._record_audit('start', f'{target_stack} model={model} terrain={terrain} scale={time_scale}x')

        # 如果非 flat 地形，后台异步应用感知地形 profile
        if terrain != 'flat':
            threading.Thread(
                target=self._deferred_apply_terrain, args=(terrain,), daemon=True
            ).start()

        return self.snapshot()

    def _deferred_apply_terrain(self, terrain):
        time.sleep(1.5)
        try:
            if self.is_running():
                self.set_terrain({'terrain_profile': terrain})
        except Exception:
            pass

    def stop_simulation(self):
        self._require_enabled()
        self.cancel_mission()
        self.window.cancel()
        self._shutdown_bridge()
        stopped = []
        if self.procs is not None:
            for name in (self.stack_name, self.lite_stack_name):
                stack = self.procs.get(name)
                if stack is not None and stack.state() in ('running', 'stopping'):
                    try:
                        self.procs.stop(name)
                        stopped.append(name)
                    except Exception:
                        pass
        self._record_audit('stop', ', '.join(stopped) if stopped else 'idle')
        return {'stopped': stopped, 'running': False}

    def emergency_stop(self):
        self.cancel_mission()
        if self.is_running():
            try:
                bridge = self._ensure_bridge()
                res = bridge.call_service('emergency_stop', {})
                self._record_audit('emergency_stop', res.get('message', 'triggered'))
                return res
            except Exception as exc:
                self._record_audit('emergency_stop', f'fallback: {exc}')
        return {'accepted': True, 'message': 'emergency stop requested'}

    def shutdown(self):
        self.cancel_mission()
        self._job_cancel.set()
        self.window.cancel()
        self._shutdown_bridge()

    # ---------------- 运动、姿态、地形与续航控制 ----------------

    def set_model(self, model):
        model = str(model or '').strip()
        if model not in self.models:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='model')
        self._active_model = model
        self._record_audit('set_model', model)
        return {'model': model}

    def set_state(self, body=None):
        bridge = self.require_running()
        body = body or {}
        target = str(body.get('target_state') or 'STAND').strip().upper()
        if target not in STATES:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='target_state')
        linear_x = _finite_float(body.get('linear_x', 0.0), 'linear_x', -0.5, 0.5)
        angular_z = _finite_float(body.get('angular_z', 0.0), 'angular_z', -1.0, 1.0)
        res = bridge.call_service('set_state', {
            'target_state': target,
            'linear_x': linear_x,
            'angular_z': angular_z,
        })
        self._record_audit('set_state', f'{target} vx={linear_x:.2f} wz={angular_z:.2f}')
        return res

    def recover(self):
        bridge = self.require_running()
        steps = {}
        try:
            steps['clear_fault'] = bridge.call_service('inject_fault', {
                'fault_type': 'none', 'value': 0.0, 'duration': 0.0,
            })
        except Exception:
            pass
        try:
            steps['sensor_reset'] = bridge.call_service('reset_sensor_health', {})
        except Exception:
            pass
        try:
            steps['safety_reset'] = bridge.call_service('safety_reset', {})
        except Exception as exc:
            steps['safety_reset'] = {'accepted': False, 'message': str(exc)}
        time.sleep(0.15)
        steps['control_recover'] = bridge.call_service('recover', {})
        self._record_audit('recover', steps['control_recover'].get('message', 'ok'))
        return steps

    def set_terrain(self, body=None):
        bridge = self.require_running()
        body = body or {}
        terrain = str(body.get('terrain_profile') or self._active_terrain or 'flat').strip()
        if terrain not in TERRAIN_PROFILES:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='terrain_profile')
        step_height = _finite_float(body.get('step_height_m', 0.12 if terrain == 'stairs' else 0.0), 'step_height_m', 0.0, 0.35)
        obstacle_x = _finite_float(body.get('obstacle_x_m', self._obstacle_x), 'obstacle_x_m', 0.1, 5.0)
        light_lux = _finite_float(body.get('light_lux', 500.0), 'light_lux', 0.0, 100000.0)
        reflectivity = _finite_float(body.get('reflectivity', 0.5), 'reflectivity', 0.05, 1.0)
        occlusion = _finite_float(body.get('occlusion_ratio', 0.0), 'occlusion_ratio', 0.0, 1.0)
        sync_error = _finite_float(body.get('sync_error_ms', 2.0), 'sync_error_ms', 0.0, 500.0)

        res = bridge.call_service('set_perception_profile', {
            'terrain_profile': terrain,
            'step_height_m': step_height,
            'obstacle_x_m': obstacle_x,
            'light_lux': light_lux,
            'reflectivity': reflectivity,
            'occlusion_ratio': occlusion,
            'sync_error_ms': sync_error,
        })
        self._active_terrain = terrain
        self._obstacle_x = obstacle_x
        self._occlusion_ratio = occlusion
        self._record_audit('set_terrain', f'{terrain} obs={obstacle_x:.2f}m occ={occlusion:.2f}')
        return res

    def apply_endurance_preset(self, body=None):
        bridge = self.require_running()
        body = body or {}
        preset_id = str(body.get('preset') or 'standard_walk').strip()
        if preset_id not in ENDURANCE_PRESETS:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='preset')
        fields = dict(ENDURANCE_PRESETS[preset_id])
        if body.get('time_scale') is not None:
            fields['time_scale'] = _finite_float(body['time_scale'], 'time_scale', 0.1, 500.0)
        if body.get('initial_soc_percent') is not None:
            fields['initial_soc_percent'] = _finite_float(body['initial_soc_percent'], 'initial_soc_percent', 1.0, 100.0)
        res = bridge.call_service('set_endurance_profile', fields)
        self._active_endurance = preset_id
        self._record_audit('endurance_preset', f'{preset_id} scale={fields["time_scale"]}x')
        return res

    def reset_endurance(self):
        bridge = self.require_running()
        res = bridge.call_service('reset_endurance', {})
        bridge.clear_trail()
        self._record_audit('reset_endurance', res.get('message', 'ok'))
        return res

    # ---------------- 巡检/步态自动化任务 ----------------

    def start_mission(self, body=None):
        self.require_running()
        body = body or {}
        preset_name = str(body.get('preset') or '').strip()
        preset = MISSION_PRESETS.get(preset_name, {})
        gait = str(body.get('gait') or preset.get('gait') or 'WALK').strip().upper()
        if gait not in ('WALK', 'TROT'):
            raise QuadrupedError(400, 'quadruped_invalid_field', field='gait')
        linear_x = _finite_float(body.get('linear_x', preset.get('linear_x', 0.25)), 'linear_x', -0.5, 0.5)
        angular_z = _finite_float(body.get('angular_z', preset.get('angular_z', 0.0)), 'angular_z', -1.0, 1.0)
        duration = _finite_float(body.get('duration', preset.get('duration', 18.0)), 'duration', 2.0, 300.0)
        terrain = str(body.get('terrain') or preset.get('terrain') or self._active_terrain).strip()
        endurance = str(body.get('endurance_preset') or preset.get('endurance_preset') or '').strip()

        self.cancel_mission()
        with self._mission_lock:
            self._mission_cancel.clear()
            self._mission_pause.clear()
            self._mission_state = {
                'status': 'running',
                'preset': preset_name or 'custom',
                'gait': gait,
                'linear_x': linear_x,
                'angular_z': angular_z,
                'duration': duration,
                'elapsed': 0.0,
                'progress': 0.0,
                'terrain': terrain,
                'message': 'initializing',
            }
            thread = threading.Thread(
                target=self._run_mission_worker,
                args=(gait, linear_x, angular_z, duration, terrain, endurance),
                name='quadruped-mission',
                daemon=True,
            )
            self._mission_thread = thread
            thread.start()
        self._record_audit('mission_start', f'{gait} vx={linear_x:.2f} wz={angular_z:.2f} {duration:.0f}s')
        return self.mission_status()

    def _run_mission_worker(self, gait, linear_x, angular_z, duration, terrain, endurance):
        try:
            if terrain in TERRAIN_PROFILES:
                try:
                    self.set_terrain({'terrain_profile': terrain})
                except Exception:
                    pass
            if endurance in ENDURANCE_PRESETS:
                try:
                    self.apply_endurance_preset({'preset': endurance})
                except Exception:
                    pass
            # 安全检查并起立
            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            time.sleep(0.5)
            if self._mission_cancel.is_set():
                return
            self.set_state({'target_state': gait, 'linear_x': linear_x, 'angular_z': angular_z})
            elapsed = 0.0
            step_s = 0.25
            while elapsed < duration:
                if self._mission_cancel.is_set() or not self.is_running():
                    break
                if self._mission_pause.is_set():
                    with self._mission_lock:
                        self._mission_state['status'] = 'paused'
                        self._mission_state['message'] = 'paused'
                    time.sleep(0.2)
                    continue
                with self._mission_lock:
                    self._mission_state['status'] = 'running'
                    self._mission_state['elapsed'] = round(elapsed, 2)
                    self._mission_state['progress'] = round(min(100.0, (elapsed / duration) * 100.0), 1)
                    self._mission_state['message'] = f'{gait} {elapsed:.1f}/{duration:.0f}s'
                # 检查安全门禁是否锁存
                snap = self._bridge.snapshot() if self._bridge else {}
                safety = snap.get('safety') or {}
                if safety.get('stop_latched'):
                    with self._mission_lock:
                        self._mission_state['status'] = 'stopped_by_safety'
                        self._mission_state['message'] = safety.get('reason') or 'SAFE_STOP latched'
                    return
                time.sleep(step_s)
                elapsed += step_s
            if not self._mission_cancel.is_set() and self.is_running():
                try:
                    self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
                except Exception:
                    pass
                with self._mission_lock:
                    self._mission_state['status'] = 'completed'
                    self._mission_state['elapsed'] = round(duration, 2)
                    self._mission_state['progress'] = 100.0
                    self._mission_state['message'] = 'completed'
        except Exception as exc:
            with self._mission_lock:
                self._mission_state['status'] = 'failed'
                self._mission_state['message'] = str(exc)

    def control_mission(self, command):
        cmd = str(command or '').strip().lower()
        if cmd == 'pause':
            self._mission_pause.set()
            if self.is_running():
                try:
                    self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
                except Exception:
                    pass
            return self.mission_status()
        if cmd == 'resume':
            self._mission_pause.clear()
            with self._mission_lock:
                gait = self._mission_state.get('gait', 'WALK')
                vx = self._mission_state.get('linear_x', 0.25)
                wz = self._mission_state.get('angular_z', 0.0)
            if self.is_running():
                try:
                    self.set_state({'target_state': gait, 'linear_x': vx, 'angular_z': wz})
                except Exception:
                    pass
            return self.mission_status()
        if cmd == 'cancel':
            return self.cancel_mission()
        raise QuadrupedError(400, 'quadruped_invalid_field', field='command')

    def cancel_mission(self):
        self._mission_cancel.set()
        self._mission_pause.clear()
        thread = self._mission_thread
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=1.5)
        if self.is_running():
            try:
                self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            except Exception:
                pass
        with self._mission_lock:
            if self._mission_state.get('status') in ('running', 'paused'):
                self._mission_state['status'] = 'cancelled'
                self._mission_state['message'] = 'cancelled'
        return self.mission_status()

    def mission_status(self):
        with self._mission_lock:
            return dict(self._mission_state)

    # ---------------- 故障注入 ----------------

    def inject_fault(self, body=None):
        bridge = self.require_running()
        body = body or {}
        fault_type = str(body.get('fault_type') or '').strip()
        if fault_type not in ALLOWED_FAULTS:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='fault_type')
        value = _finite_float(body.get('value', 1.0), 'value')
        duration = _finite_float(body.get('duration', 5.0 if fault_type != 'none' else 0.0), 'duration', 0.0, 30.0)
        res = bridge.call_service('inject_fault', {
            'fault_type': fault_type,
            'value': value,
            'duration': duration,
        })
        self._record_audit('inject_fault', f'{fault_type} val={value} dur={duration}s')
        return res

    def clear_fault(self, auto_recover=False):
        bridge = self.require_running()
        res = bridge.call_service('inject_fault', {
            'fault_type': 'none', 'value': 0.0, 'duration': 0.0,
        })
        self._record_audit('clear_fault', 'none')
        if auto_recover:
            time.sleep(0.15)
            try:
                self.recover()
            except Exception:
                pass
        return res

    # ---------------- 快照与地图数据 ----------------

    def snapshot(self):
        running = self.is_running()
        bridge_snap = self._bridge.snapshot() if (self._bridge is not None and self._bridge.started) else None
        mem_mb = round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 1)
        return _finite({
            'enabled': self.enabled,
            'running': running,
            'stack': self._stack_info(),
            'backend': self._active_backend,
            'backends': self.backends,
            'model': self._active_model,
            'models': self.models,
            'terrain': self._active_terrain,
            'endurance_preset': self._active_endurance,
            'domain_id': self.domain_id,
            'workspace': self.workspace,
            'bridge_started': bool(bridge_snap and bridge_snap.get('bridge_started')),
            'bridge_error': self._bridge_error,
            'console_rss_mb': mem_mb,
            'window': self.window.status(),
            'mission': self.mission_status(),
            'active_job_id': self._active_job_id,
            'state': bridge_snap,
            'audit': list(self.audit)[:40],
        })

    def map_snapshot(self):
        bridge_snap = self._bridge.snapshot() if (self._bridge is not None and self._bridge.started) else None
        return _finite({
            'layout': TERRAIN_LAB_LAYOUT,
            'model': self._active_model,
            'terrain': self._active_terrain,
            'obstacle_x': self._obstacle_x,
            'occlusion_ratio': self._occlusion_ratio,
            'odom': bridge_snap.get('odom') if bridge_snap else None,
            'joints': bridge_snap.get('joints') if bridge_snap else {},
            'contacts': bridge_snap.get('contacts') if bridge_snap else None,
            'robot': bridge_snap.get('robot') if bridge_snap else None,
            'safety': bridge_snap.get('safety') if bridge_snap else None,
            'estimation': bridge_snap.get('estimation') if bridge_snap else None,
            'perception': bridge_snap.get('perception') if bridge_snap else None,
            'footholds': bridge_snap.get('footholds') if bridge_snap else None,
            'power': bridge_snap.get('power') if bridge_snap else None,
            'energy': bridge_snap.get('energy') if bridge_snap else None,
            'sensor_health': bridge_snap.get('sensor_health') if bridge_snap else None,
            'active_fault': bridge_snap.get('active_fault') if bridge_snap else None,
            'trail': bridge_snap.get('trail', []) if bridge_snap else [],
        })

    # ---------------- 场景库与自动化测试任务 ----------------

    def list_scenarios(self):
        out = []
        if not self.scenarios_dir.is_dir():
            return out
        for path in sorted(self.scenarios_dir.glob('*.yaml')):
            try:
                data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
            except Exception:
                data = {}
            out.append({
                'id': path.stem,
                'name': str(data.get('name') or path.stem),
                'kind': str(data.get('kind') or 'general'),
                'source_case_id': str(data.get('source_case_id') or ''),
                'fault_type': str(data.get('fault_type') or ''),
                'terrain': str(data.get('terrain') or data.get('terrain_profile') or ''),
                'path': str(path),
            })
        return out

    def _load_jobs(self):
        jobs = {}
        if not self.runs_dir.is_dir():
            return jobs
        for path in sorted(self.runs_dir.glob('*.json'), key=lambda p: p.stat().st_mtime, reverse=True)[:80]:
            try:
                rec = json.loads(path.read_text(encoding='utf-8'))
                if isinstance(rec, dict) and rec.get('id'):
                    if rec.get('status') == 'running':
                        rec['status'] = 'interrupted'
                    jobs[rec['id']] = rec
            except Exception:
                pass
        return jobs

    def _save_job(self, job):
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        p = self.runs_dir / f'{_safe_name(job["id"])}.json'
        p.write_text(json.dumps(_finite(job), ensure_ascii=False, indent=2), encoding='utf-8')

    def list_jobs(self):
        with self._jobs_lock:
            items = sorted(self._jobs.values(), key=lambda j: j.get('created_at', 0.0), reverse=True)
            return {'jobs': items[:60], 'active_job_id': self._active_job_id}

    def get_job(self, job_id):
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise QuadrupedError(404, 'quadruped_job_not_found', job_id=job_id)
            return dict(job)

    def cancel_job(self, job_id):
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise QuadrupedError(404, 'quadruped_job_not_found', job_id=job_id)
            if self._active_job_id == job_id:
                self._job_cancel.set()
            return dict(job)

    def delete_job(self, job_id):
        with self._jobs_lock:
            if self._active_job_id == job_id:
                raise QuadrupedError(409, 'quadruped_job_busy')
            job = self._jobs.pop(job_id, None)
            if job is None:
                raise QuadrupedError(404, 'quadruped_job_not_found', job_id=job_id)
        p = self.runs_dir / f'{_safe_name(job_id)}.json'
        if p.is_file():
            p.unlink()
        return {'deleted': job_id}

    def _spawn_job(self, kind, title, params, worker):
        self._require_enabled()
        with self._jobs_lock:
            if self._active_job_id is not None:
                raise QuadrupedError(409, 'quadruped_job_busy', job_id=self._active_job_id)
            job_id = f'qp_{kind}_{time.strftime("%Y%m%d_%H%M%S")}_{uuid.uuid4().hex[:6]}'
            job = {
                'id': job_id,
                'kind': kind,
                'title': title,
                'status': 'running',
                'params': params,
                'created_at': time.time(),
                'finished_at': None,
                'duration_s': 0.0,
                'progress': 0.0,
                'passed': None,
                'summary': {},
                'logs': [],
                'evidence': {},
            }
            self._jobs[job_id] = job
            self._active_job_id = job_id
            self._job_cancel.clear()
            self._save_job(job)

        def _runner():
            t0 = time.monotonic()
            try:
                worker(job)
                if self._job_cancel.is_set():
                    job['status'] = 'cancelled'
                    job['passed'] = False
                elif job['status'] == 'running':
                    job['status'] = 'passed' if job.get('passed', True) else 'failed'
            except JobCancelled:
                job['status'] = 'cancelled'
                job['passed'] = False
            except Exception as exc:
                job['status'] = 'failed'
                job['passed'] = False
                job['logs'].append(f'[ERROR] {exc}')
            finally:
                job['finished_at'] = time.time()
                job['duration_s'] = round(time.monotonic() - t0, 2)
                if job['status'] in ('passed', 'failed'):
                    job['progress'] = 100.0
                self._export_job_evidence(job)
                with self._jobs_lock:
                    self._save_job(job)
                    if self._active_job_id == job_id:
                        self._active_job_id = None

        t = threading.Thread(target=_runner, name=f'qp-job-{kind}', daemon=True)
        self._job_thread = t
        t.start()
        return dict(job)

    def _check_cancel(self):
        if self._job_cancel.is_set():
            raise JobCancelled()

    def _export_job_evidence(self, job):
        out_dir = self.results_dir / _safe_name(job['id'])
        out_dir.mkdir(parents=True, exist_ok=True)
        json_p = out_dir / 'report.json'
        md_p = out_dir / 'report.md'
        xml_p = out_dir / 'junit.xml'
        json_p.write_text(json.dumps(_finite(job), ensure_ascii=False, indent=2), encoding='utf-8')
        lines = [
            f'# 四足机器狗仿真测试报告 — {job["title"]}',
            '',
            f'- 任务 ID: `{job["id"]}`',
            f'- 类型: `{job["kind"]}`',
            f'- 状态: `{job["status"]}` (passed={job["passed"]})',
            f'- 耗时: `{job["duration_s"]}s`',
            '',
            '## 汇总指标',
            '```json',
            json.dumps(_finite(job.get('summary') or {}), ensure_ascii=False, indent=2),
            '```',
            '',
            '## 执行日志',
            *[f'- {line}' for line in (job.get('logs') or [])[-60:]],
        ]
        md_p.write_text('\n'.join(lines) + '\n', encoding='utf-8')

        suite = ET.Element('testsuite', name=f'quadruped.{job["kind"]}', tests='1',
                           failures='0' if job.get('passed') else '1', time=str(job.get('duration_s', 0)))
        case = ET.SubElement(suite, 'testcase', classname=f'quadruped.{job["kind"]}', name=job['id'],
                             time=str(job.get('duration_s', 0)))
        if not job.get('passed'):
            fail = ET.SubElement(case, 'failure', message=str(job.get('status')))
            fail.text = '\n'.join((job.get('logs') or [])[-15:])
        ET.ElementTree(suite).write(xml_p, encoding='utf-8', xml_declaration=True)
        job['evidence'] = {
            'json': str(json_p),
            'markdown': str(md_p),
            'junit': str(xml_p),
        }

    def evidence_path(self, raw_path):
        resolved = Path(raw_path).expanduser().resolve()
        allowed = (self.results_dir.resolve(), self.runs_dir.resolve(), self.reports_dir.resolve())
        if not any(str(resolved).startswith(str(base)) for base in allowed):
            raise QuadrupedError(403, 'quadruped_evidence_forbidden')
        if not resolved.is_file():
            raise QuadrupedError(404, 'quadruped_evidence_missing')
        return resolved

    # ---------------- 1) 场景库执行 ----------------

    def start_scenario_job(self, scenario_ids=None, kind_filter=None):
        all_scenarios = self.list_scenarios()
        if isinstance(scenario_ids, str):
            scenario_ids = [scenario_ids]
        if scenario_ids:
            selected = [s['id'] for s in all_scenarios if s['id'] in set(scenario_ids)]
        elif kind_filter:
            selected = [s['id'] for s in all_scenarios if s['kind'] == kind_filter]
        else:
            selected = [s['id'] for s in all_scenarios]
        if not selected:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='scenario_id')

        title = selected[0] if len(selected) == 1 else f'{kind_filter or "all"} ({len(selected)} scenarios)'

        def _worker(job):
            out_dir = self.results_dir / _safe_name(job['id']) / 'scenario_outputs'
            out_dir.mkdir(parents=True, exist_ok=True)
            cmd = ['ros2', 'run', 'quadruped_tests', 'scenario_runner',
                   '--scenario-directory', str(self.scenarios_dir),
                   '--output-directory', str(out_dir)]
            for stem in selected:
                cmd.extend(['--scenario', stem])
            job['logs'].append(f'执行 {len(selected)} 个确定性场景...')
            env = dict(os.environ)
            env['ROS_DOMAIN_ID'] = str(self.domain_id)
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
            passed_cnt = 0
            failed_cnt = 0
            items = []
            while True:
                line = proc.stdout.readline()
                if not line and proc.poll() is not None:
                    break
                if self._job_cancel.is_set():
                    proc.terminate()
                    raise JobCancelled()
                text = line.strip()
                if text:
                    job['logs'].append(text)
                    if ': PASS' in text:
                        passed_cnt += 1
                        items.append({'scenario': text.split(':')[0].strip(), 'passed': True})
                    elif ': FAIL' in text:
                        failed_cnt += 1
                        items.append({'scenario': text.split(':')[0].strip(), 'passed': False})
                    job['progress'] = round(min(98.0, ((passed_cnt + failed_cnt) / max(1, len(selected))) * 100.0), 1)
            rc = proc.wait(timeout=10)
            job['passed'] = (rc == 0 and failed_cnt == 0)
            job['summary'] = {
                'total': len(selected),
                'passed': passed_cnt,
                'failed': failed_cnt,
                'pass_rate': round((passed_cnt / max(1, len(selected))) * 100.0, 1),
                'items': items[:50],
            }

        return self._spawn_job('scenario', title, {'scenarios': selected, 'kind_filter': kind_filter}, _worker)

    # ---------------- 2) 异常场景定制仿真 ----------------

    def start_abnormal(self, body=None):
        self.require_running()
        body = body or {}
        ab_type = str(body.get('abnormal_type') or 'localization_drift').strip()
        if ab_type not in ABNORMAL_TYPES:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='abnormal_type')
        duration = _finite_float(body.get('duration', 5.0), 'duration', 1.0, 25.0)
        magnitude = _finite_float(body.get('magnitude', 1.0), 'magnitude', 0.0, 500.0)
        gait = str(body.get('gait') or 'WALK').strip().upper()
        if gait not in ('WALK', 'TROT'):
            gait = 'WALK'

        fault_map = {
            'localization_drift': ('estimator_jump', max(0.5, min(10.0, magnitude if magnitude != 1.0 else 1.5))),
            'estimator_delay': ('estimator_delay', max(50.0, min(500.0, magnitude if magnitude > 1.0 else 260.0))),
            'estimator_nan': ('estimator_nan', 1.0),
            'obstacle_blind': ('camera_occlusion', min(1.0, max(0.5, magnitude if magnitude <= 1.0 else 0.92))),
            'perception_dropout': ('perception_dropout', 1.0),
            'map_freeze': ('map_freeze', 1.0),
            'imu_roll_unstable': ('imu_roll_deg', max(16.0, min(60.0, magnitude if magnitude > 1.0 else 25.0))),
            'imu_dropout': ('imu_dropout', 1.0),
            'all_contact_loss': ('all_contact_loss', 1.0),
            'encoder_stuck': ('encoder_stuck', 1.0),
            'actuator_overtemp': ('actuator_overtemperature', max(80.0, magnitude if magnitude > 1.0 else 95.0)),
            'battery_low_soc': ('battery_low_soc', min(30.0, max(5.0, magnitude if magnitude > 1.0 else 10.0))),
            'can_bus_off': ('can_bus_off', 1.0),
            'command_link_loss': ('command_link_loss', 1.0),
            'control_watchdog': ('control_watchdog_timeout', 1.0),
        }

        def _worker(job):
            self.recover()
            time.sleep(0.3)
            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            time.sleep(0.3)
            self.set_state({'target_state': gait, 'linear_x': 0.25, 'angular_z': 0.0})
            job['logs'].append(f'已进入 {gait} 基线巡航，准备注入异常：{ab_type} ({duration:.1f}s)')
            job['progress'] = 20.0
            time.sleep(0.8)
            self._check_cancel()

            t_inject = time.monotonic()
            if ab_type == 'emergency_stop':
                self.emergency_stop()
            else:
                ft, val = fault_map[ab_type]
                self.inject_fault({'fault_type': ft, 'value': val, 'duration': duration})
            job['logs'].append(f'已注入异常 {ab_type}，开始监测安全仲裁与感知/估计器响应...')

            detected_at = None
            latched = False
            degraded = False
            max_roll = 0.0
            max_drift = 0.0
            end_t = time.monotonic() + duration
            while time.monotonic() < end_t:
                self._check_cancel()
                snap = self._bridge.snapshot() if self._bridge else {}
                safety = snap.get('safety') or {}
                est = snap.get('estimation') or {}
                sh = snap.get('sensor_health') or {}
                perc = snap.get('perception') or {}
                pwr = snap.get('power') or {}
                max_roll = max(max_roll, abs(float(est.get('roll_deg') or 0.0)))
                max_drift = max(max_drift, float(sh.get('position_drift_m') or 0.0))
                if safety.get('stop_latched') or safety.get('mode_name') == 'SAFE_STOP':
                    latched = True
                    if detected_at is None:
                        detected_at = time.monotonic() - t_inject
                if (
                    sh.get('state_name') in ('DEGRADED', 'UNSAFE')
                    or perc.get('state_name') in ('DEGRADED', 'STALE', 'UNSAFE')
                    or pwr.get('state_name') in ('WARNING', 'CRITICAL', 'PROTECTED')
                ):
                    degraded = True
                    if detected_at is None:
                        detected_at = time.monotonic() - t_inject
                job['progress'] = round(20.0 + 60.0 * min(1.0, (time.monotonic() - t_inject) / max(0.5, duration)), 1)
                time.sleep(0.2)

            job['logs'].append('异常窗口结束，执行显式复位与恢复验证...')
            self.clear_fault(auto_recover=False)
            time.sleep(0.25)
            rec = self.recover()
            time.sleep(0.35)
            after = self._bridge.snapshot() if self._bridge else {}
            recovered_ready = (after.get('safety') or {}).get('mode_name') == 'READY'
            detected = latched or degraded
            job['passed'] = bool(detected and recovered_ready)
            job['summary'] = {
                'abnormal_type': ab_type,
                'duration_s': duration,
                'detected': detected,
                'safety_stop_latched': latched,
                'subsystem_degraded': degraded,
                'detection_latency_s': round(detected_at, 3) if detected_at is not None else None,
                'max_roll_deg': round(max_roll, 2),
                'max_position_drift_m': round(max_drift, 3),
                'recovered_ready': recovered_ready,
                'recover_detail': (rec.get('control_recover') or {}).get('message', ''),
            }
            job['logs'].append(
                f'结果：detected={detected}, latched={latched}, recovered_ready={recovered_ready}'
            )

        return self._spawn_job(
            'abnormal', f'异常场景 · {ab_type}',
            {'abnormal_type': ab_type, 'duration': duration, 'magnitude': magnitude, 'gait': gait},
            _worker,
        )

    # ---------------- 3) 可靠性测试 ----------------

    def start_reliability(self, body=None):
        self.require_running()
        body = body or {}
        rounds = _clamp_int(body.get('rounds', 4), 'rounds', 1, 30)
        gait = str(body.get('gait') or 'WALK').strip().upper()
        if gait not in ('WALK', 'TROT'):
            gait = 'WALK'
        inject_recovery = _bool(body.get('inject_recovery', True), True)
        round_duration = _finite_float(body.get('round_duration', 3.0), 'round_duration', 1.0, 20.0)

        def _worker(job):
            proc = psutil.Process(os.getpid())
            rss_start = proc.memory_info().rss / (1024 * 1024)
            passed_rounds = 0
            latencies = []
            round_records = []
            for idx in range(1, rounds + 1):
                self._check_cancel()
                t_r = time.monotonic()
                ok = True
                note = 'ok'
                try:
                    self.recover()
                    r1 = self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
                    latencies.append(r1.get('latency_ms', 0.0))
                    time.sleep(0.2)
                    r2 = self.set_state({'target_state': gait, 'linear_x': 0.28, 'angular_z': 0.12 if idx % 2 else -0.12})
                    latencies.append(r2.get('latency_ms', 0.0))
                    time.sleep(round_duration)
                    if inject_recovery:
                        ft = 'imu_roll_deg' if idx % 2 else 'perception_dropout'
                        val = 22.0 if ft == 'imu_roll_deg' else 1.0
                        self.inject_fault({'fault_type': ft, 'value': val, 'duration': 1.2})
                        time.sleep(1.5)
                        self.recover()
                        time.sleep(0.3)
                    snap = self._bridge.snapshot() if self._bridge else {}
                    if (snap.get('safety') or {}).get('mode_name') != 'READY':
                        ok = False
                        note = f'safety={(snap.get("safety") or {}).get("mode_name")}'
                    self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
                except Exception as exc:
                    ok = False
                    note = str(exc)
                if ok:
                    passed_rounds += 1
                round_records.append({
                    'round': idx, 'passed': ok, 'duration_s': round(time.monotonic() - t_r, 2), 'note': note,
                })
                job['logs'].append(f'第 {idx}/{rounds} 轮：{"PASS" if ok else "FAIL"} ({note})')
                job['progress'] = round((idx / rounds) * 100.0, 1)

            rss_end = proc.memory_info().rss / (1024 * 1024)
            rss_growth = round(rss_end - rss_start, 2)
            pass_rate = round((passed_rounds / rounds) * 100.0, 1)
            job['passed'] = (passed_rounds == rounds)
            job['summary'] = {
                'rounds': rounds,
                'passed_rounds': passed_rounds,
                'pass_rate': pass_rate,
                'rss_start_mb': round(rss_start, 1),
                'rss_end_mb': round(rss_end, 1),
                'rss_growth_mb': rss_growth,
                'latency': _latency_stats(latencies),
                'items': round_records,
            }

        return self._spawn_job(
            'reliability', f'可靠性测试 ({rounds} 轮 · {gait})',
            {'rounds': rounds, 'gait': gait, 'inject_recovery': inject_recovery, 'round_duration': round_duration},
            _worker,
        )

    # ---------------- 4) 压力测试 ----------------

    def start_stress(self, body=None):
        self.require_running()
        body = body or {}
        kind = str(body.get('stress_kind') or 'mixed').strip()
        if kind not in STRESS_KINDS:
            raise QuadrupedError(400, 'quadruped_invalid_field', field='stress_kind')
        iterations = _clamp_int(body.get('iterations', 20), 'iterations', 5, 120)
        interval_ms = _finite_float(body.get('interval_ms', 150.0), 'interval_ms', 40.0, 2000.0)

        def _worker(job):
            self.recover()
            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            latencies = []
            errors = 0
            cpu_peak = 0.0
            rss_peak = 0.0
            proc = psutil.Process(os.getpid())
            faults_cycle = ('imu_outlier', 'estimator_delay', 'camera_occlusion', 'estimator_jump', 'battery_low_soc')
            terrains_cycle = TERRAIN_PROFILES
            gaits_cycle = (('WALK', 0.25, 0.2), ('TROT', 0.45, -0.3), ('WALK', -0.20, 0.0), ('STAND', 0.0, 0.0))

            for i in range(iterations):
                self._check_cancel()
                mode = kind
                if mode == 'mixed':
                    mode = ('gait_storm', 'fault_storm', 'terrain_storm', 'hmi_storm')[i % 4]
                try:
                    if mode == 'gait_storm':
                        st, vx, wz = gaits_cycle[i % len(gaits_cycle)]
                        res = self.set_state({'target_state': st, 'linear_x': vx, 'angular_z': wz})
                        latencies.append(res.get('latency_ms', 0.0))
                    elif mode == 'fault_storm':
                        ft = faults_cycle[i % len(faults_cycle)]
                        val = 0.7 if ft == 'camera_occlusion' else (120.0 if ft == 'estimator_delay' else 1.0)
                        res = self.inject_fault({'fault_type': ft, 'value': val, 'duration': 0.5})
                        latencies.append(res.get('latency_ms', 0.0))
                    elif mode == 'terrain_storm':
                        tr = terrains_cycle[i % len(terrains_cycle)]
                        res = self.set_terrain({'terrain_profile': tr})
                        latencies.append(res.get('latency_ms', 0.0))
                    elif mode == 'hmi_storm':
                        res = self._bridge.call_service('send_operator_command', {
                            'source': 'APP', 'command': 'WALK' if i % 2 == 0 else 'STAND',
                            'linear_x': 0.2 if i % 2 == 0 else 0.0, 'angular_z': 0.0,
                        })
                        latencies.append(res.get('latency_ms', 0.0))
                except Exception:
                    errors += 1
                cpu_peak = max(cpu_peak, psutil.cpu_percent())
                rss_peak = max(rss_peak, proc.memory_info().rss / (1024 * 1024))
                job['progress'] = round(((i + 1) / iterations) * 90.0, 1)
                time.sleep(interval_ms / 1000.0)

            self.clear_fault(auto_recover=False)
            self.recover()
            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            time.sleep(0.3)
            after = self._bridge.snapshot() if self._bridge else {}
            ready = (after.get('safety') or {}).get('mode_name') == 'READY'
            err_rate = round((errors / iterations) * 100.0, 1)
            job['passed'] = bool(ready and err_rate <= 25.0)
            job['summary'] = {
                'stress_kind': kind,
                'iterations': iterations,
                'errors': errors,
                'error_rate': err_rate,
                'recovered_ready': ready,
                'cpu_peak_pct': round(cpu_peak, 1),
                'rss_peak_mb': round(rss_peak, 1),
                'latency': _latency_stats(latencies),
            }
            job['logs'].append(f'压测完成：errors={errors}/{iterations}, rss_peak={rss_peak:.1f}MB, ready={ready}')

        return self._spawn_job(
            'stress', f'压力测试 · {kind} ({iterations} 次)',
            {'stress_kind': kind, 'iterations': iterations, 'interval_ms': interval_ms},
            _worker,
        )

    # ---------------- 5) 性能与续航测试 ----------------

    def start_performance(self, body=None):
        self.require_running()
        body = body or {}
        duration = _finite_float(body.get('duration', 12.0), 'duration', 3.0, 120.0)
        gait = str(body.get('gait') or 'TROT').strip().upper()
        if gait not in ('WALK', 'TROT'):
            gait = 'TROT'
        endurance_preset = str(body.get('endurance_preset') or 'flat_trot').strip()
        if endurance_preset not in ENDURANCE_PRESETS:
            endurance_preset = 'flat_trot'

        def _worker(job):
            self.recover()
            self.apply_endurance_preset({'preset': endurance_preset})
            self.reset_endurance()
            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            time.sleep(0.3)
            self.set_state({'target_state': gait, 'linear_x': 0.35 if gait == 'TROT' else 0.22, 'angular_z': 0.08})
            job['logs'].append(f'开始 {duration:.0f}s 性能与动态续航采样 ({gait} / {endurance_preset})...')

            proc = psutil.Process(os.getpid())
            cpu_samples = []
            rss_samples = []
            power_samples = []
            joint_hz_samples = []
            odom_hz_samples = []
            t0 = time.monotonic()
            while time.monotonic() - t0 < duration:
                self._check_cancel()
                snap = self._bridge.snapshot() if self._bridge else {}
                cpu_samples.append(psutil.cpu_percent())
                rss_samples.append(proc.memory_info().rss / (1024 * 1024))
                energy = snap.get('energy') or {}
                if energy.get('instantaneous_power_w') is not None:
                    power_samples.append(float(energy['instantaneous_power_w']))
                rates = snap.get('rates') or {}
                if rates.get('/joint_states') is not None:
                    joint_hz_samples.append(float(rates['/joint_states']))
                if rates.get('/quadruped/odom') is not None:
                    odom_hz_samples.append(float(rates['/quadruped/odom']))
                job['progress'] = round(min(95.0, ((time.monotonic() - t0) / duration) * 95.0), 1)
                time.sleep(0.5)

            self.set_state({'target_state': 'STAND', 'linear_x': 0.0, 'angular_z': 0.0})
            final_snap = self._bridge.snapshot() if self._bridge else {}
            energy = final_snap.get('energy') or {}
            pwr = final_snap.get('power') or {}
            ctrl = final_snap.get('control_metrics') or {}
            avg_cpu = round(sum(cpu_samples) / max(1, len(cpu_samples)), 1)
            peak_rss = round(max(rss_samples) if rss_samples else 0.0, 1)
            avg_power = round(sum(power_samples) / max(1, len(power_samples)), 1) if power_samples else energy.get('average_power_w', 0.0)
            avg_joint_hz = round(sum(joint_hz_samples) / max(1, len(joint_hz_samples)), 1) if joint_hz_samples else 0.0
            avg_odom_hz = round(sum(odom_hz_samples) / max(1, len(odom_hz_samples)), 1) if odom_hz_samples else 0.0

            job['passed'] = bool((final_snap.get('safety') or {}).get('mode_name') == 'READY')
            job['summary'] = {
                'gait': gait,
                'endurance_preset': endurance_preset,
                'duration_s': duration,
                'avg_cpu_pct': avg_cpu,
                'peak_rss_mb': peak_rss,
                'avg_joint_hz': avg_joint_hz,
                'avg_odom_hz': avg_odom_hz,
                'avg_power_w': avg_power,
                'peak_power_w': energy.get('peak_power_w'),
                'consumed_energy_wh': energy.get('consumed_energy_wh'),
                'energy_per_km_wh': energy.get('energy_per_km_wh'),
                'projected_runtime_minutes': energy.get('projected_runtime_minutes'),
                'projected_range_km': energy.get('projected_range_km'),
                'final_soc_percent': pwr.get('soc_percent'),
                'loop_p99_ms': ctrl.get('loop_p99_ms'),
            }
            job['logs'].append(
                f'性能采样完成：avg_power={avg_power}W, joint_hz={avg_joint_hz}Hz, peak_rss={peak_rss}MB'
            )

        return self._spawn_job(
            'performance', f'性能与续航测试 ({gait} · {duration:.0f}s)',
            {'duration': duration, 'gait': gait, 'endurance_preset': endurance_preset},
            _worker,
        )
