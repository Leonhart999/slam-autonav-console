"""仓储移动机器人仿真业务逻辑（warehouse_service.py）。

在控制台后端中驱动工程内 warehouse_robot_ws：
  * 仿真启停：支持 Nav2 完整仿真（warehouse_sil）与低内存轻量模式（warehouse_mvp），
    独立 ROS_DOMAIN_ID=94；桥接节点严格按需启动，停止仿真立即释放避免内存 OOM；
  * 搬运任务：内置 3 套跨区搬运预设 + 自定义取货/投递/充电点，支持暂停/恢复/取消；
  * 故障注入：9 种业务/异常故障（含定位漂移、里程计跳变、动态/全障碍物致盲、幻影障碍、
    激光断流、IMU 漂移、前方障碍、低电量）+ 10 种通信传输故障代理 + 急停/碰撞条 + 定时故障窗口；
  * 自动化测试：场景库执行、异常场景定制仿真、可靠性测试（多轮重复）、压力测试（场景/故障/通信/任务风暴）、
    性能测试（任务 KPI + CPU/RSS 内存采样 + 话题频率 + 定位方差），并导出 JSON/Markdown/JUnit 证据。
"""
from collections import deque
import gc
import json
import math
import os
from pathlib import Path
import re
import threading
import time
import uuid
import xml.etree.ElementTree as ET

import psutil
import yaml

from .warehouse_ros import WarehouseBridge, WarehouseRosError, _finite

SHIFT_SCENARIOS = (
    'normal_operation',
    'pedestrian_crossing',
    'forklift_crossing',
    'mixed_traffic',
    'aisle_blocked',
    'station_occupied',
)

BUSINESS_FAULTS = (
    'localization_drift',
    'odom_jump',
    'obstacle_blind',
    'scan_blind_all',
    'phantom_obstacle',
    'scan_dropout',
    'imu_drift',
    'front_obstacle',
    'battery_low',
)

TRANSPORT_TARGETS = ('scan', 'odom', 'battery', 'imu')
TRANSPORT_FAULTS = (
    'delay', 'jitter', 'drop', 'burst_drop', 'duplicate',
    'reorder', 'freeze', 'future_stamp', 'past_stamp', 'invalid_value',
)

ABNORMAL_TYPES = (
    'localization_drift',
    'odom_jump',
    'obstacle_blind',
    'scan_blind_all',
    'phantom_obstacle',
    'scan_dropout',
    'imu_drift',
    'battery_low',
    'transport_delay',
    'transport_drop',
    'transport_freeze',
    'transport_invalid',
    'estop',
    'bumper',
    'aisle_blocked',
    'station_occupied',
)

STRESS_KINDS = ('scenario_storm', 'fault_storm', 'transport_storm', 'mission_cycle', 'mixed')

# 与 warehouse_layout.py 保持一致的 12m x 8m 仓库地图几何，供前端 2D 写实可视化直接渲染
WAREHOUSE_MAP_LAYOUT = {
    'origin_x': -6.0,
    'origin_y': -4.0,
    'width': 12.0,
    'height': 8.0,
    'resolution': 0.05,
    'shelves': [
        {'id': 'S1', 'x': -2.35, 'y': -1.90, 'width': 3.10, 'height': 0.55},
        {'id': 'S2', 'x': 2.35, 'y': -1.90, 'width': 3.10, 'height': 0.55},
        {'id': 'S3', 'x': -2.35, 'y': 0.00, 'width': 3.10, 'height': 0.55},
        {'id': 'S4', 'x': 2.35, 'y': 0.00, 'width': 3.10, 'height': 0.55},
        {'id': 'S5', 'x': -2.35, 'y': 1.90, 'width': 3.10, 'height': 0.55},
        {'id': 'S6', 'x': 2.35, 'y': 1.90, 'width': 3.10, 'height': 0.55},
    ],
    'stations': [
        {'id': 'C01', 'kind': 'charger', 'name': '充电区 C01', 'x': -5.0, 'y': -3.1},
        {'id': 'R01', 'kind': 'receiving', 'name': '收货区 R01', 'x': -4.8, 'y': 3.1},
        {'id': 'P01', 'kind': 'pickup', 'name': '拣选位 P01', 'x': -4.7, 'y': 0.95},
        {'id': 'S01', 'kind': 'dropoff', 'name': '发货区 S01', 'x': 4.8, 'y': 3.1},
        {'id': 'B01', 'kind': 'buffer', 'name': '缓存区 B01', 'x': 4.8, 'y': -3.1},
    ],
    'scenario_obstacles': {
        'aisle_blocked': [{'x': -2.35, 'y': 0.95, 'width': 0.60, 'height': 1.05}],
        'station_occupied': [{'x': 4.8, 'y': 3.1, 'width': 0.80, 'height': 0.80}],
    },
}

MISSION_PRESETS = {
    'cross_zone': {
        'pickup': {'x': -4.7, 'y': 0.95, 'theta': 0.0},
        'dropoff': {'x': 4.8, 'y': 3.1, 'theta': 3.1416},
        'charger': {'x': -5.0, 'y': -3.1, 'theta': 0.0},
    },
    'receiving_to_buffer': {
        'pickup': {'x': -4.8, 'y': 3.1, 'theta': 0.0},
        'dropoff': {'x': 4.8, 'y': -3.1, 'theta': 3.1416},
        'charger': {'x': -5.0, 'y': -3.1, 'theta': 0.0},
    },
    'aisle_transfer': {
        'pickup': {'x': -4.7, 'y': -0.95, 'theta': 0.0},
        'dropoff': {'x': 4.7, 'y': 0.95, 'theta': 3.1416},
        'charger': {'x': -5.0, 'y': -3.1, 'theta': 0.0},
    },
}

FAULT_WINDOW_PRESETS = {
    'localization_drift': {
        'default_duration': 10.0,
        'start': [('fault', 'localization_drift', 0.08)],
        'recovery': [('clear_fault',)],
    },
    'odom_jump': {
        'default_duration': 6.0,
        'start': [('fault', 'odom_jump', 0.8)],
        'recovery': [('clear_fault',)],
    },
    'obstacle_blind': {
        'default_duration': 10.0,
        'start': [('fault', 'obstacle_blind', 1.0)],
        'recovery': [('clear_fault',)],
    },
    'scan_blind_all': {
        'default_duration': 6.0,
        'start': [('fault', 'scan_blind_all', 1.0)],
        'recovery': [('clear_fault',)],
    },
    'scan_dropout': {
        'default_duration': 5.0,
        'start': [('fault', 'scan_dropout', 1.0)],
        'recovery': [('clear_fault',), ('reset_safety',)],
    },
    'phantom_obstacle': {
        'default_duration': 8.0,
        'start': [('fault', 'phantom_obstacle', 0.45)],
        'recovery': [('clear_fault',)],
    },
    'transport_delay': {
        'default_duration': 8.0,
        'start': [('transport', 'scan', 'delay', 0.35, 42)],
        'recovery': [('clear_transport',)],
    },
    'transport_drop': {
        'default_duration': 8.0,
        'start': [('transport', 'scan', 'drop', 0.5, 42)],
        'recovery': [('clear_transport',)],
    },
    'transport_freeze': {
        'default_duration': 5.0,
        'start': [('transport', 'odom', 'freeze', 1.0, 42)],
        'recovery': [('clear_transport',), ('reset_safety',)],
    },
    'emergency_stop': {
        'default_duration': 3.0,
        'start': [('safety', 'emergency_stop', True)],
        'recovery': [('safety', 'emergency_stop', False), ('reset_safety',)],
    },
    'battery_low': {
        'default_duration': 8.0,
        'start': [('fault', 'battery_low', 0.12)],
        'recovery': [('clear_fault',)],
    },
}


class WarehouseError(Exception):
    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


class JobCancelled(Exception):
    pass


def _finite_float(value, name, minimum=None, maximum=None):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
    if not math.isfinite(number):
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
    if minimum is not None and number < minimum:
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
    if maximum is not None and number > maximum:
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
    return number


def _clamp_int(value, name, minimum, maximum):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
    if isinstance(value, bool) or number < minimum or number > maximum:
        raise WarehouseError(400, 'warehouse_invalid_field', field=name)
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
    """定时故障窗口：自动注入并在倒计时结束后自动恢复。"""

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
            raise WarehouseError(400, 'warehouse_invalid_field', field='preset')
        spec = FAULT_WINDOW_PRESETS[preset]
        dur = _finite_float(
            spec['default_duration'] if duration is None else duration,
            'duration', 0.5, 300.0,
        )
        self.cancel()
        self._service.require_running()
        self._service.apply_window_actions(spec['start'], label=f'window:{preset}')
        with self._lock:
            self._state = {
                'preset': preset,
                'duration': dur,
                'ends_at': time.monotonic() + dur,
                'recovery': spec['recovery'],
            }
            timer = threading.Timer(dur, self._on_expire, args=(preset,))
            timer.daemon = True
            self._timer = timer
            timer.start()
        return self.status()

    def _on_expire(self, preset):
        with self._lock:
            if self._state is None or self._state['preset'] != preset:
                return
            recovery = self._state['recovery']
            self._state = None
            self._timer = None
        try:
            self._service.apply_window_actions(recovery, label=f'window_recover:{preset}')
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
                self._service.apply_window_actions(state['recovery'], label=f'window_cancel:{state["preset"]}')
            except Exception:
                pass
        return {'active': False}


class WarehouseService:
    """仓储仿真核心服务：生命周期、按需 ROS 桥接、故障注入与自动化测试。"""

    def __init__(self, cfg, procs, control=None, logger=None):
        options = cfg.get('warehouse') or {}
        self.cfg = options
        self.enabled = bool(options.get('enabled', True))
        self.stack_name = str(options.get('stack') or 'warehouse_sil')
        self.mvp_stack_name = str(options.get('mvp_stack') or 'warehouse_mvp')
        self.domain_id = int(options.get('ros_domain_id', 94))
        self.workspace = str(options.get('workspace') or '')
        self.scenarios_dir = Path(options.get('scenarios_dir') or os.path.join(self.workspace, 'scenarios'))
        self.results_dir = Path(options.get('results_dir') or os.path.expanduser('~/robot_console_data/warehouse/results'))
        self.runs_dir = Path(options.get('runs_dir') or os.path.expanduser('~/robot_console_data/warehouse/runs'))
        self.reports_dir = Path(options.get('reports_dir') or os.path.expanduser('~/robot_console_data/warehouse/reports'))
        self.backends = list(options.get('backends') or ['nav2', 'mvp'])
        self.default_backend = options.get('default_backend') if options.get('default_backend') in self.backends else self.backends[0]
        self.default_scenario = str(options.get('default_scenario') or 'mixed_traffic')
        self.service_timeout = float(options.get('service_timeout', 8.0))
        self.scenario_timeout = float(options.get('scenario_timeout', 360.0))
        self.procs = procs
        self.control = control
        self.logger = logger

        self._lock = threading.RLock()
        self._bridge = None
        self._bridge_error = None
        self._active_backend = self.default_backend
        self.audit = deque(maxlen=300)
        self.window = FaultWindow(self)

        self._jobs_lock = threading.RLock()
        self._active_job_id = None
        self._job_cancel = threading.Event()
        self._job_thread = None
        self._jobs = self._load_jobs()

    # ---------------- 基础与按需桥接 ----------------

    def _require_enabled(self):
        if not self.enabled:
            raise WarehouseError(404, 'warehouse_disabled')

    def _active_stack(self):
        if self.procs is None:
            return None, None
        for backend, name in (('nav2', self.stack_name), ('mvp', self.mvp_stack_name)):
            st = self.procs.get(name)
            if st is not None and st.state() in ('running', 'stopping'):
                return backend, st
        return self._active_backend, self.procs.get(
            self.mvp_stack_name if self._active_backend == 'mvp' else self.stack_name
        )

    def stack_running(self):
        _, st = self._active_stack()
        return st is not None and st.state() == 'running'

    def require_running(self):
        self._require_enabled()
        if not self.stack_running():
            raise WarehouseError(409, 'warehouse_not_running')

    def ensure_bridge(self):
        self._require_enabled()
        with self._lock:
            if self._bridge is None:
                self._bridge = WarehouseBridge(self.domain_id, self.service_timeout, self.logger)
            bridge = self._bridge
        if not bridge.started:
            try:
                bridge.start()
                self._bridge_error = None
            except WarehouseRosError as exc:
                self._bridge_error = exc
                raise
        return bridge

    def _release_bridge(self):
        with self._lock:
            bridge, self._bridge = self._bridge, None
            self._bridge_error = None
        if bridge is not None:
            try:
                bridge.shutdown()
            except Exception:
                pass
            gc.collect()

    def shutdown(self):
        try:
            self.window.cancel()
        except Exception:
            pass
        self._job_cancel.set()
        self._release_bridge()

    def emergency_stop(self):
        if not self.stack_running() or self._bridge is None or not self._bridge.started:
            return
        try:
            self._bridge.call_service('set_estop', data=True)
        except Exception:
            pass

    def log_audit(self, action, target, ok, message=''):
        entry = {
            'time': time.time(),
            'action': str(action),
            'target': str(target),
            'ok': bool(ok),
            'message': str(message)[:300],
        }
        with self._lock:
            self.audit.append(entry)
        return entry

    def _call(self, action, target, method):
        self.require_running()
        bridge = self.ensure_bridge()
        try:
            result = method(bridge)
        except WarehouseRosError as exc:
            self.log_audit(action, target, False, exc.params.get('reason') or exc.params.get('service') or exc.code)
            raise
        ok = True
        message = ''
        if isinstance(result, dict):
            if 'success' in result:
                ok = bool(result['success'])
            elif 'accepted' in result:
                ok = bool(result['accepted'])
            message = str(result.get('message') or '')
        self.log_audit(action, target, ok, message)
        if not ok:
            raise WarehouseError(409, 'warehouse_action_rejected', reason=message or action)
        return result

    def _sample_resources(self):
        _, st = self._active_stack()
        rss_mib = 0.0
        cpu_pct = 0.0
        proc_count = 0
        if st is not None and st.proc is not None and st.proc.poll() is None:
            try:
                root = psutil.Process(st.proc.pid)
                procs = [root] + root.children(recursive=True)
                for p in procs:
                    try:
                        rss_mib += p.memory_info().rss / (1024 * 1024)
                        cpu_pct += p.cpu_percent(interval=None)
                        proc_count += 1
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        vm = psutil.virtual_memory()
        return {
            'warehouse_rss_mib': round(rss_mib, 1),
            'warehouse_cpu_pct': round(cpu_pct, 1),
            'warehouse_procs': proc_count,
            'system_mem_pct': round(vm.percent, 1),
            'system_avail_gib': round(vm.available / (1024 ** 3), 2),
        }

    # ---------------- 仿真启停 ----------------

    def start_simulation(self, body):
        self._require_enabled()
        body = body if isinstance(body, dict) else {}
        backend = str(body.get('backend') or self.default_backend)
        if backend not in self.backends:
            raise WarehouseError(400, 'warehouse_invalid_field', field='backend')
        scenario = str(body.get('scenario') or self.default_scenario)
        if scenario not in SHIFT_SCENARIOS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='scenario')
        dynamic_obstacle = _bool(body.get('dynamic_obstacle'), True)
        transport_faults = _bool(body.get('transport_faults'), True)
        rviz = _bool(body.get('rviz'), False)
        if self.stack_running():
            raise WarehouseError(409, 'warehouse_already_running')
        if self.control is not None and getattr(self.control, 'restarting', None) is not None \
                and self.control.restarting.is_set():
            raise WarehouseError(409, 'console_restarting')

        target_stack = self.mvp_stack_name if backend == 'mvp' else self.stack_name
        if self.procs is None or self.procs.get(target_stack) is None:
            raise WarehouseError(404, 'warehouse_stack_missing', name=target_stack)

        extra = [
            f'scenario:={scenario}',
            f'dynamic_obstacle:={str(dynamic_obstacle).lower()}',
            f'transport_faults:={str(transport_faults).lower()}',
        ]
        if backend == 'nav2':
            extra.extend([f'rviz:={str(rviz).lower()}', 'panel:=false', 'enable_training:=false'])

        from .process_manager import StackClosing, StackRunning
        try:
            info = self.procs.start(target_stack, extra, preset=f'{backend}:{scenario}', origin='warehouse')
        except StackRunning:
            raise WarehouseError(409, 'warehouse_already_running')
        except StackClosing:
            raise WarehouseError(409, 'console_restarting')
        except OSError as exc:
            raise WarehouseError(500, 'start_failed', name=target_stack, reason=str(exc))

        self._active_backend = backend
        self.log_audit('start_simulation', f'{backend}:{scenario}', True, f'transport={transport_faults}')
        return {'stack': info, 'backend': backend, 'scenario': scenario}

    def stop_simulation(self):
        self._require_enabled()
        try:
            self.window.cancel()
        except Exception:
            pass
        if self._active_job_id is not None:
            try:
                self.cancel_job(self._active_job_id)
            except Exception:
                pass
        stopped = []
        for name in (self.stack_name, self.mvp_stack_name):
            st = self.procs.get(name) if self.procs is not None else None
            if st is not None and st.state() in ('running', 'stopping'):
                stopped.append(self.procs.request_stop(name))
        self._release_bridge()
        self.log_audit('stop_simulation', 'warehouse', True, '')
        return {'stopped': stopped}

    # ---------------- 状态快照 ----------------

    def snapshot(self):
        backend, st = self._active_stack()
        info = st.info() if st is not None else None
        running = bool(info and info['state'] == 'running')
        bridge_state = None
        bridge_error = None
        if self.enabled:
            # 严格按需：仅在仓储仿真运行中或有后台测试任务时才启动 ROS 桥接，否则释放以防内存占用
            if running or self._active_job_id is not None:
                try:
                    bridge_state = self.ensure_bridge().snapshot()
                except WarehouseRosError as exc:
                    bridge_error = {'code': exc.code, 'params': exc.params}
            elif self._bridge is not None and self._bridge.started:
                self._release_bridge()

        with self._jobs_lock:
            active = self._job_public(self._find_job(self._active_job_id)) if self._active_job_id else None
            latest = self._job_summary(self._jobs[0]) if self._jobs else None
            jobs_count = len(self._jobs)
        with self._lock:
            audit = list(self.audit)[-40:]
        install_ready = bool(self.workspace) and os.path.isfile(
            os.path.join(self.workspace, 'install', 'setup.bash')
        )
        return _finite({
            'enabled': self.enabled,
            'workspace': self.workspace,
            'install_ready': install_ready,
            'scenarios_ready': self.scenarios_dir.is_dir(),
            'ros_domain_id': self.domain_id,
            'backend': backend or self.default_backend,
            'backends': self.backends,
            'default_backend': self.default_backend,
            'default_scenario': self.default_scenario,
            'shift_scenarios': list(SHIFT_SCENARIOS),
            'business_faults': list(BUSINESS_FAULTS),
            'transport_targets': list(TRANSPORT_TARGETS),
            'transport_faults': list(TRANSPORT_FAULTS),
            'abnormal_types': list(ABNORMAL_TYPES),
            'stress_kinds': list(STRESS_KINDS),
            'mission_presets': MISSION_PRESETS,
            'map': WAREHOUSE_MAP_LAYOUT,
            'stack': info,
            'running': running,
            'bridge_active': bool(self._bridge is not None and self._bridge.started),
            'bridge': bridge_state,
            'bridge_error': bridge_error,
            'resources': self._sample_resources(),
            'window': self.window.status(),
            'window_presets': [
                {'id': key, 'default_duration': val['default_duration']}
                for key, val in FAULT_WINDOW_PRESETS.items()
            ],
            'job': active,
            'latest_job': latest,
            'jobs_count': jobs_count,
            'audit': audit,
        })

    def map_snapshot(self):
        if not self.stack_running():
            return _finite({
                'odom': None, 'ground_truth': None, 'scan_points': [],
                'global_path': [], 'local_path': [], 'trail': [],
                'actors': [], 'scenario_name': self.default_scenario,
                'dynamic_obstacle_enabled': False, 'collision_count': 0,
                'fault': None, 'safety': None, 'mission': None, 'localization': None,
            })
        return self.ensure_bridge().map_snapshot()

    # ---------------- 仿真控制与任务 ----------------

    def reset_simulation(self):
        res = self._call('reset_simulation', 'simulation', lambda b: b.call_service('reset_simulation'))
        if self._bridge is not None:
            self._bridge.clear_trail()
            self._bridge.reset_console_mission()
        return res

    def reset_safety(self):
        return self._call('reset_safety', 'safety', lambda b: b.call_service('reset_safety'))

    def reset_localization(self):
        return self._call('reset_localization', 'localization', lambda b: b.call_service('reset_localization'))

    def set_shift_scenario(self, body):
        scenario = str((body or {}).get('scenario') or '').strip()
        if scenario not in SHIFT_SCENARIOS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='scenario')
        return self._call('set_scenario', scenario, lambda b: b.call_service('set_scenario', scenario_name=scenario))

    def set_dynamic_obstacle(self, body):
        enabled = _bool((body or {}).get('enabled'), True)
        return self._call(
            'set_dynamic_obstacle', str(enabled),
            lambda b: b.call_service('set_dynamic_obstacle', data=enabled),
        )

    def start_mission(self, body):
        body = body if isinstance(body, dict) else {}
        preset = str(body.get('preset') or '').strip()
        if preset:
            if preset not in MISSION_PRESETS:
                raise WarehouseError(400, 'warehouse_invalid_field', field='preset')
            spec = MISSION_PRESETS[preset]
            pickup, dropoff, charger = spec['pickup'], spec['dropoff'], spec['charger']
        else:
            pickup = self._parse_pose(body.get('pickup') or MISSION_PRESETS['cross_zone']['pickup'], 'pickup')
            dropoff = self._parse_pose(body.get('dropoff') or MISSION_PRESETS['cross_zone']['dropoff'], 'dropoff')
            charger = self._parse_pose(body.get('charger') or MISSION_PRESETS['cross_zone']['charger'], 'charger')
        return self._call(
            'start_mission', preset or 'custom',
            lambda b: b.start_mission(pickup, dropoff, charger),
        )

    @staticmethod
    def _parse_pose(raw, name):
        if not isinstance(raw, dict):
            raise WarehouseError(400, 'warehouse_invalid_field', field=name)
        return {
            'x': _finite_float(raw.get('x', 0.0), f'{name}.x', -6.0, 6.0),
            'y': _finite_float(raw.get('y', 0.0), f'{name}.y', -4.0, 4.0),
            'theta': _finite_float(raw.get('theta', 0.0), f'{name}.theta', -6.3, 6.3),
        }

    def control_mission(self, command):
        cmd_map = {'pause': 1, 'resume': 2, 'cancel': 3}
        key = str(command or '').strip().lower()
        if key not in cmd_map:
            raise WarehouseError(400, 'warehouse_invalid_field', field='command')
        return self._call(
            'control_mission', key,
            lambda b: b.call_service('control_mission', mission_id='', command=cmd_map[key]),
        )

    def cancel_mission(self):
        return self._call('cancel_mission', 'mission', lambda b: b.cancel_mission())

    # ---------------- 故障注入 ----------------

    def apply_fault(self, body):
        body = body if isinstance(body, dict) else {}
        fault_type = str(body.get('fault_type') or '').strip()
        if fault_type not in BUSINESS_FAULTS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='fault_type')
        value = _finite_float(body.get('value', 0.0), 'value', -100.0, 100.0)
        duration_sec = _finite_float(body.get('duration_sec', 0.0), 'duration_sec', 0.0, 600.0)
        return self._call(
            'apply_fault', fault_type,
            lambda b: b.call_service('apply_fault', fault_type=fault_type, value=value, duration_sec=duration_sec),
        )

    def clear_fault(self):
        return self._call('clear_fault', 'fault', lambda b: b.call_service('clear_fault'))

    def apply_transport_fault(self, body):
        body = body if isinstance(body, dict) else {}
        target = str(body.get('target') or 'scan').strip()
        fault_type = str(body.get('fault_type') or 'delay').strip()
        if target not in TRANSPORT_TARGETS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='target')
        if fault_type not in TRANSPORT_FAULTS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='fault_type')
        value = _finite_float(body.get('value', 0.2), 'value', 0.0, 30.0)
        duration_sec = _finite_float(body.get('duration_sec', 0.0), 'duration_sec', 0.0, 600.0)
        seed = _clamp_int(body.get('seed', 42), 'seed', 0, 2 ** 31 - 1)
        return self._call(
            'apply_transport_fault', f'{target}:{fault_type}',
            lambda b: b.call_service(
                'apply_transport_fault',
                target=target, fault_type=fault_type, value=value,
                duration_sec=duration_sec, seed=seed,
            ),
        )

    def clear_transport_fault(self):
        return self._call('clear_transport_fault', 'transport', lambda b: b.call_service('clear_transport_fault'))

    def set_safety_input(self, body):
        body = body if isinstance(body, dict) else {}
        name = str(body.get('input') or '').strip()
        active = _bool(body.get('active'), False)
        if name == 'emergency_stop':
            return self._call('safety:estop', str(active), lambda b: b.call_service('set_estop', data=active))
        if name == 'bumper':
            return self._call('safety:bumper', str(active), lambda b: b.call_service('set_bumper', data=active))
        raise WarehouseError(400, 'warehouse_invalid_field', field='input')

    def apply_window_actions(self, actions, label='window'):
        for act in actions:
            kind = act[0]
            if kind == 'fault':
                self.apply_fault({'fault_type': act[1], 'value': act[2], 'duration_sec': 0.0})
            elif kind == 'clear_fault':
                self.clear_fault()
            elif kind == 'transport':
                self.apply_transport_fault({
                    'target': act[1], 'fault_type': act[2], 'value': act[3], 'seed': act[4], 'duration_sec': 0.0,
                })
            elif kind == 'clear_transport':
                self.clear_transport_fault()
            elif kind == 'safety':
                self.set_safety_input({'input': act[1], 'active': act[2]})
            elif kind == 'reset_safety':
                self.reset_safety()

    # ---------------- 场景库 ----------------

    def list_scenarios(self):
        items = []
        roots = []
        if self.scenarios_dir.is_dir():
            roots.append(('builtin', self.scenarios_dir))
        if self.reports_dir.is_dir():
            roots.append(('custom', self.reports_dir))
        seen = set()
        for source, root in roots:
            for path in sorted(root.rglob('*.yaml')):
                rel = path.relative_to(root).as_posix()
                sid = rel[:-5] if source == 'builtin' else f'custom/{rel[:-5]}'
                if sid in seen:
                    continue
                try:
                    data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
                except Exception:
                    continue
                if not isinstance(data, dict) or not data.get('name'):
                    continue
                seen.add(sid)
                category = 'abnormal' if ('abnormal' in rel or data.get('fault') or data.get('transport_fault')) else 'standard'
                items.append({
                    'id': sid,
                    'name': str(data.get('name') or sid),
                    'description': str(data.get('description') or ''),
                    'category': category,
                    'warehouse_scenario': str(data.get('warehouse_scenario') or 'normal_operation'),
                    'fault': data.get('fault'),
                    'transport_fault': data.get('transport_fault'),
                    'mission': data.get('mission'),
                    'expected': data.get('expected') or {},
                    'path': str(path),
                })
        return items

    def _resolve_scenario(self, scenario_id):
        for item in self.list_scenarios():
            if item['id'] == scenario_id or item['name'] == scenario_id:
                return item
        raise WarehouseError(404, 'warehouse_scenario_not_found', id=str(scenario_id))

    # ---------------- 任务持久化与证据 ----------------

    def _jobs_file(self):
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        return self.runs_dir / 'jobs.json'

    def _load_jobs(self):
        path = self.runs_dir / 'jobs.json'
        if not path.is_file():
            return []
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if isinstance(data, list):
                for j in data:
                    if j.get('status') in ('queued', 'running'):
                        j['status'] = 'interrupted'
                return data[:100]
        except Exception:
            pass
        return []

    def _save_jobs(self):
        try:
            path = self._jobs_file()
            tmp = path.with_suffix('.tmp')
            tmp.write_text(json.dumps(_finite(self._jobs[:100]), ensure_ascii=False, indent=2), encoding='utf-8')
            os.replace(tmp, path)
        except Exception:
            pass

    def _find_job(self, job_id):
        for job in self._jobs:
            if job['id'] == job_id:
                return job
        return None

    @staticmethod
    def _job_summary(job):
        if job is None:
            return None
        return {k: v for k, v in job.items() if k not in ('logs', 'iterations')}

    @staticmethod
    def _job_public(job):
        if job is None:
            return None
        out = dict(job)
        if 'logs' in out:
            out['logs'] = list(out['logs'])[-80:]
        return out

    def list_jobs(self):
        with self._jobs_lock:
            return _finite({
                'active_id': self._active_job_id,
                'jobs': [self._job_summary(j) for j in self._jobs],
            })

    def get_job(self, job_id):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is None:
                raise WarehouseError(404, 'warehouse_job_not_found', id=job_id)
            return _finite(self._job_public(job))

    def cancel_job(self, job_id):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is None:
                raise WarehouseError(404, 'warehouse_job_not_found', id=job_id)
            if self._active_job_id == job_id:
                self._job_cancel.set()
            return _finite(self._job_public(job))

    def delete_job(self, job_id):
        with self._jobs_lock:
            if self._active_job_id == job_id:
                raise WarehouseError(409, 'warehouse_job_running')
            before = len(self._jobs)
            self._jobs = [j for j in self._jobs if j['id'] != job_id]
            if len(self._jobs) == before:
                raise WarehouseError(404, 'warehouse_job_not_found', id=job_id)
            self._save_jobs()
        return {'deleted': job_id}

    def evidence_path(self, raw_path):
        target = Path(str(raw_path or '')).resolve()
        allowed = [self.results_dir.resolve(), self.reports_dir.resolve(), self.runs_dir.resolve()]
        if not target.is_file() or not any(target.is_relative_to(base) for base in allowed):
            raise WarehouseError(404, 'warehouse_evidence_not_found', path=str(raw_path))
        return target

    def _start_job(self, kind, title, params, worker):
        self.require_running()
        with self._jobs_lock:
            if self._active_job_id is not None:
                raise WarehouseError(409, 'warehouse_job_busy', id=self._active_job_id)
            jid = f'{kind}_{time.strftime("%Y%m%d_%H%M%S")}_{uuid.uuid4().hex[:6]}'
            job = {
                'id': jid,
                'kind': kind,
                'title': title,
                'status': 'running',
                'params': params,
                'progress': 0.0,
                'stage': 'starting',
                'started_at': time.time(),
                'finished_at': None,
                'duration_sec': None,
                'summary': {},
                'iterations': [],
                'evidence': [],
                'logs': [],
                'error': None,
            }
            self._jobs.insert(0, job)
            self._active_job_id = jid
            self._job_cancel.clear()
            self._save_jobs()

        def runner():
            try:
                worker(job)
                with self._jobs_lock:
                    if self._job_cancel.is_set():
                        job['status'] = 'canceled'
                    elif job['status'] == 'running':
                        job['status'] = 'passed' if job['summary'].get('passed', True) else 'failed'
            except JobCancelled:
                with self._jobs_lock:
                    job['status'] = 'canceled'
            except Exception as exc:
                with self._jobs_lock:
                    job['status'] = 'failed'
                    job['error'] = str(exc)
                    job['logs'].append(f'[ERROR] {exc}')
            finally:
                with self._jobs_lock:
                    job['finished_at'] = time.time()
                    job['duration_sec'] = round(job['finished_at'] - job['started_at'], 2)
                    job['progress'] = 1.0 if job['status'] in ('passed', 'failed') else job['progress']
                    self._active_job_id = None
                    self._save_jobs()

        t = threading.Thread(target=runner, name=f'wh-job-{jid}', daemon=True)
        self._job_thread = t
        t.start()
        return _finite(self._job_public(job))

    def _job_log(self, job, text):
        line = f'[{time.strftime("%H:%M:%S")}] {text}'
        with self._jobs_lock:
            job['logs'].append(line)
            if len(job['logs']) > 300:
                job['logs'] = job['logs'][-300:]

    def _write_evidence(self, job, payload):
        out_dir = self.results_dir / job['id']
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / 'result.json'
        md_path = out_dir / 'report.md'
        xml_path = out_dir / 'junit.xml'

        json_path.write_text(json.dumps(_finite(payload), ensure_ascii=False, indent=2), encoding='utf-8')
        lines = [
            f"# 仓储仿真测试报告：{job['title']}",
            '',
            f"- 任务 ID：`{job['id']}`",
            f"- 类型：`{job['kind']}`",
            f"- 结论：`{'PASS' if payload.get('passed') else 'FAIL'}`",
            f"- 摘要：`{json.dumps(_finite(payload.get('summary') or {}), ensure_ascii=False)}`",
            '',
        ]
        for idx, it in enumerate(payload.get('iterations') or [], 1):
            lines.append(f"## 轮次 {idx}")
            lines.append(f"- 状态：{it.get('final_state')} | 通过：{it.get('passed')} | 耗时：{it.get('duration_sec')}s | 碰撞：{it.get('collisions', 0)}")
            lines.append('')
        md_path.write_text('\n'.join(lines), encoding='utf-8')

        suite = ET.Element('testsuite', name=job['id'], tests='1', failures='0' if payload.get('passed') else '1')
        tc = ET.SubElement(suite, 'testcase', classname=job['kind'], name=job['title'])
        if not payload.get('passed'):
            fail = ET.SubElement(tc, 'failure', message=str(payload.get('error') or 'assertion failed'))
            fail.text = json.dumps(_finite(payload.get('summary') or {}), ensure_ascii=False)
        ET.ElementTree(suite).write(xml_path, encoding='utf-8', xml_declaration=True)

        files = [
            {'name': 'result.json', 'path': str(json_path)},
            {'name': 'report.md', 'path': str(md_path)},
            {'name': 'junit.xml', 'path': str(xml_path)},
        ]
        with self._jobs_lock:
            job['evidence'] = files
        return files

    # ---------------- 单轮场景执行核心 ----------------

    def _run_one_scenario(self, job, spec, iteration=1, mission_timeout=150.0):
        if self._job_cancel.is_set():
            raise JobCancelled()
        bridge = self.ensure_bridge()
        t0 = time.monotonic()

        # 1. 清理旧故障并复位仿真与安全
        for fn in (
            lambda: bridge.call_service('clear_fault'),
            lambda: bridge.call_service('clear_transport_fault'),
            lambda: bridge.call_service('set_estop', data=False),
            lambda: bridge.call_service('set_bumper', data=False),
            lambda: bridge.call_service('reset_safety'),
            lambda: bridge.call_service('reset_simulation'),
        ):
            try:
                fn()
            except Exception:
                pass
        bridge.clear_trail()

        # 2. 切换班次场景
        wh_scene = str(spec.get('warehouse_scenario') or 'normal_operation')
        self._job_log(job, f'第 {iteration} 轮：切换班次场景 -> {wh_scene}')
        try:
            bridge.call_service('set_scenario', scenario_name=wh_scene)
        except Exception as exc:
            self._job_log(job, f'切换场景告警：{exc}')
        time.sleep(0.5)

        # 3. 注入业务故障 / 通信故障 / 安全输入
        fault = spec.get('fault')
        if isinstance(fault, dict) and fault.get('fault_type'):
            ft = str(fault['fault_type'])
            val = float(fault.get('value', 0.0))
            dur = float(fault.get('duration_sec', 0.0))
            self._job_log(job, f'注入业务故障：{ft} (value={val}, duration={dur}s)')
            bridge.call_service('apply_fault', fault_type=ft, value=val, duration_sec=dur)

        tfault = spec.get('transport_fault')
        if isinstance(tfault, dict) and tfault.get('fault_type'):
            tgt = str(tfault.get('target', 'scan'))
            tft = str(tfault['fault_type'])
            tval = float(tfault.get('value', 0.2))
            tdur = float(tfault.get('duration_sec', 0.0))
            tseed = int(tfault.get('seed', 42))
            self._job_log(job, f'注入通信故障：{tgt}/{tft} (value={tval}, duration={tdur}s)')
            try:
                bridge.call_service(
                    'apply_transport_fault', target=tgt, fault_type=tft,
                    value=tval, duration_sec=tdur, seed=tseed,
                )
            except Exception as exc:
                self._job_log(job, f'通信故障代理不可用（忽略）：{exc}')

        safety_in = spec.get('safety_input')
        if isinstance(safety_in, dict) and safety_in.get('input'):
            inp = str(safety_in['input'])
            self._job_log(job, f'触发安全输入：{inp}')
            if inp == 'emergency_stop':
                bridge.call_service('set_estop', data=True)
            elif inp == 'bumper':
                bridge.call_service('set_bumper', data=True)

        # 4. 下发搬运任务并等待结果
        m = spec.get('mission') or {'preset': 'cross_zone'}
        if isinstance(m, dict) and m.get('preset') in MISSION_PRESETS:
            preset_spec = MISSION_PRESETS[m['preset']]
            pickup, dropoff, charger = preset_spec['pickup'], preset_spec['dropoff'], preset_spec['charger']
        else:
            pickup = m.get('pickup') or MISSION_PRESETS['cross_zone']['pickup']
            dropoff = m.get('dropoff') or MISSION_PRESETS['cross_zone']['dropoff']
            charger = m.get('charger') or MISSION_PRESETS['cross_zone']['charger']

        self._job_log(job, f'第 {iteration} 轮：启动搬运任务')
        start_res = bridge.start_mission(pickup, dropoff, charger)
        if not start_res.get('success', True):
            res = start_res
        else:
            res = bridge.wait_mission_result(timeout=mission_timeout, cancel_event=self._job_cancel)

        snap = bridge.snapshot()
        dur_sec = round(time.monotonic() - t0, 2)
        safety = snap.get('safety') or {}
        collisions = int(snap.get('collision_count') or 0)
        latched = bool(safety.get('latched'))
        final_state = str(res.get('final_state') or ('COMPLETED' if res.get('success') else 'FAILED'))
        expected = spec.get('expected') or {}

        passed = True
        reasons = []
        if expected.get('result') and final_state != str(expected['result']):
            passed = False
            reasons.append(f'期望结果 {expected["result"]}，实际 {final_state}')
        if 'safety_latch' in expected and bool(expected['safety_latch']) != latched:
            passed = False
            reasons.append(f'期望安全锁存={expected["safety_latch"]}，实际={latched}')
        if 'collision_count' in expected and collisions > int(expected['collision_count']):
            passed = False
            reasons.append(f'碰撞次数 {collisions} > 期望上限 {expected["collision_count"]}')

        # 清理本轮故障，避免污染后续
        for fn in (
            lambda: bridge.call_service('clear_fault'),
            lambda: bridge.call_service('clear_transport_fault'),
            lambda: bridge.call_service('set_estop', data=False),
            lambda: bridge.call_service('set_bumper', data=False),
            lambda: bridge.call_service('reset_safety'),
        ):
            try:
                fn()
            except Exception:
                pass

        return {
            'iteration': iteration,
            'passed': passed,
            'final_state': final_state,
            'duration_sec': dur_sec,
            'collisions': collisions,
            'safety_latched': latched,
            'safety_reason': safety.get('reason') or '',
            'message': str(res.get('message') or ''),
            'reasons': reasons,
            'resources': self._sample_resources(),
        }

    # ---------------- 5 类后台测试任务 ----------------

    def start_scenario_job(self, scenario_id, kind='scenario'):
        spec = self._resolve_scenario(scenario_id)

        def worker(job):
            rec = self._run_one_scenario(job, spec, iteration=1, mission_timeout=self.scenario_timeout)
            with self._jobs_lock:
                job['iterations'] = [rec]
                job['summary'] = {
                    'passed': rec['passed'],
                    'scenario': spec['name'],
                    'final_state': rec['final_state'],
                    'duration_sec': rec['duration_sec'],
                    'collisions': rec['collisions'],
                    'safety_latched': rec['safety_latched'],
                }
            self._write_evidence(job, {'passed': rec['passed'], 'summary': job['summary'], 'iterations': [rec]})

        return self._start_job(kind, f"场景：{spec['name']}", {'scenario_id': spec['id']}, worker)

    def start_abnormal(self, body):
        body = body if isinstance(body, dict) else {}
        atype = str(body.get('abnormal_type') or 'localization_drift').strip()
        if atype not in ABNORMAL_TYPES:
            raise WarehouseError(400, 'warehouse_invalid_field', field='abnormal_type')
        shift = str(body.get('warehouse_scenario') or 'mixed_traffic').strip()
        if shift not in SHIFT_SCENARIOS:
            shift = 'mixed_traffic'
        preset = str(body.get('mission_preset') or 'cross_zone').strip()
        if preset not in MISSION_PRESETS:
            preset = 'cross_zone'
        value = _finite_float(body.get('value', 0.08), 'value', 0.0, 100.0)
        duration_sec = _finite_float(body.get('duration_sec', 10.0), 'duration_sec', 0.0, 300.0)
        target = str(body.get('transport_target') or 'scan').strip()
        if target not in TRANSPORT_TARGETS:
            target = 'scan'
        name = _safe_name(body.get('name') or f'abnormal_{atype}')

        spec = {
            'name': name,
            'description': f'自定义异常仿真：{atype}（班次 {shift}）',
            'warehouse_scenario': shift,
            'mission': {'preset': preset},
            'expected': {'collision_count': 0},
        }
        if atype in BUSINESS_FAULTS:
            spec['fault'] = {'fault_type': atype, 'value': value, 'duration_sec': duration_sec}
        elif atype.startswith('transport_'):
            tf = atype.replace('transport_', '')
            if tf == 'invalid':
                tf = 'invalid_value'
            spec['transport_fault'] = {
                'target': target, 'fault_type': tf, 'value': value, 'duration_sec': duration_sec, 'seed': 42,
            }
        elif atype == 'estop':
            spec['safety_input'] = {'input': 'emergency_stop'}
            spec['expected'] = {'safety_latch': True}
        elif atype == 'bumper':
            spec['safety_input'] = {'input': 'bumper'}
            spec['expected'] = {'safety_latch': True}
        elif atype in ('aisle_blocked', 'station_occupied'):
            spec['warehouse_scenario'] = atype

        self.reports_dir.mkdir(parents=True, exist_ok=True)
        yaml_path = self.reports_dir / f'{name}_{time.strftime("%H%M%S")}.yaml'
        yaml_path.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding='utf-8')

        def worker(job):
            rec = self._run_one_scenario(job, spec, iteration=1, mission_timeout=self.scenario_timeout)
            with self._jobs_lock:
                job['iterations'] = [rec]
                job['summary'] = {
                    'passed': rec['passed'],
                    'abnormal_type': atype,
                    'final_state': rec['final_state'],
                    'duration_sec': rec['duration_sec'],
                    'collisions': rec['collisions'],
                    'safety_latched': rec['safety_latched'],
                    'yaml_path': str(yaml_path),
                }
            self._write_evidence(job, {'passed': rec['passed'], 'summary': job['summary'], 'iterations': [rec]})

        return self._start_job('abnormal', f'异常仿真：{atype}', {'abnormal_type': atype, 'value': value}, worker)

    def start_reliability(self, body):
        body = body if isinstance(body, dict) else {}
        scenario_id = str(body.get('scenario_id') or 'baseline').strip()
        spec = self._resolve_scenario(scenario_id)
        repeats = _clamp_int(body.get('repeats', 3), 'repeats', 1, 20)
        stop_on_fail = _bool(body.get('stop_on_fail'), False)

        def worker(job):
            records = []
            max_streak = 0
            streak = 0
            for idx in range(1, repeats + 1):
                if self._job_cancel.is_set():
                    raise JobCancelled()
                with self._jobs_lock:
                    job['stage'] = f'第 {idx}/{repeats} 轮'
                    job['progress'] = round((idx - 1) / repeats, 3)
                rec = self._run_one_scenario(job, spec, iteration=idx, mission_timeout=self.scenario_timeout)
                records.append(rec)
                if rec['passed']:
                    streak = 0
                else:
                    streak += 1
                    max_streak = max(max_streak, streak)
                with self._jobs_lock:
                    job['iterations'] = list(records)
                if stop_on_fail and not rec['passed']:
                    break

            total = len(records)
            passed_cnt = sum(1 for r in records if r['passed'])
            durs = [r['duration_sec'] for r in records]
            summary = {
                'passed': passed_cnt == total and total > 0,
                'scenario': spec['name'],
                'total': total,
                'passed_count': passed_cnt,
                'pass_rate': round(passed_cnt / total * 100.0, 1) if total else 0.0,
                'max_consecutive_failures': max_streak,
                'avg_duration_sec': round(sum(durs) / total, 2) if total else 0.0,
                'total_collisions': sum(r['collisions'] for r in records),
                'safety_latches': sum(1 for r in records if r['safety_latched']),
            }
            with self._jobs_lock:
                job['summary'] = summary
            self._write_evidence(job, {'passed': summary['passed'], 'summary': summary, 'iterations': records})

        return self._start_job(
            'reliability', f"可靠性：{spec['name']} ×{repeats}",
            {'scenario_id': spec['id'], 'repeats': repeats}, worker,
        )

    def start_stress(self, body):
        body = body if isinstance(body, dict) else {}
        kind = str(body.get('kind') or 'mixed').strip()
        if kind not in STRESS_KINDS:
            raise WarehouseError(400, 'warehouse_invalid_field', field='kind')
        duration_sec = _finite_float(body.get('duration_sec', 25.0), 'duration_sec', 5.0, 300.0)
        rate_hz = _finite_float(body.get('rate_hz', 2.0), 'rate_hz', 0.2, 10.0)

        def worker(job):
            bridge = self.ensure_bridge()
            start_res = self._sample_resources()
            t0 = time.monotonic()
            period = 1.0 / rate_hz
            latencies = []
            ops = 0
            failures = 0
            peak_rss = start_res['warehouse_rss_mib']
            step = 0

            while time.monotonic() - t0 < duration_sec:
                if self._job_cancel.is_set():
                    raise JobCancelled()
                step += 1
                with self._jobs_lock:
                    job['stage'] = f'压测第 {step} 次操作'
                    job['progress'] = round(min(0.99, (time.monotonic() - t0) / duration_sec), 3)
                op_t0 = time.monotonic()
                try:
                    mode = kind
                    if kind == 'mixed':
                        mode = ('scenario_storm', 'fault_storm', 'transport_storm', 'mission_cycle')[step % 4]
                    if mode == 'scenario_storm':
                        sc = SHIFT_SCENARIOS[step % len(SHIFT_SCENARIOS)]
                        bridge.call_service('set_scenario', scenario_name=sc)
                    elif mode == 'fault_storm':
                        if step % 2 == 1:
                            ft = BUSINESS_FAULTS[step % len(BUSINESS_FAULTS)]
                            val = 0.08 if ft == 'localization_drift' else (0.5 if ft == 'phantom_obstacle' else 0.2)
                            bridge.call_service('apply_fault', fault_type=ft, value=val, duration_sec=2.0)
                        else:
                            bridge.call_service('clear_fault')
                    elif mode == 'transport_storm':
                        if step % 2 == 1:
                            tgt = TRANSPORT_TARGETS[step % len(TRANSPORT_TARGETS)]
                            tf = TRANSPORT_FAULTS[step % len(TRANSPORT_FAULTS)]
                            bridge.call_service(
                                'apply_transport_fault', target=tgt, fault_type=tf,
                                value=0.25, duration_sec=2.0, seed=step,
                            )
                        else:
                            bridge.call_service('clear_transport_fault')
                    elif mode == 'mission_cycle':
                        if step % 3 == 1:
                            spec = MISSION_PRESETS['cross_zone']
                            bridge.start_mission(spec['pickup'], spec['dropoff'], spec['charger'])
                        elif step % 3 == 2:
                            bridge.call_service('control_mission', mission_id='', command=1)
                        else:
                            bridge.cancel_mission()
                    ops += 1
                    latencies.append((time.monotonic() - op_t0) * 1000.0)
                except Exception as exc:
                    failures += 1
                    self._job_log(job, f'操作 #{step} 失败：{exc}')
                res = self._sample_resources()
                peak_rss = max(peak_rss, res['warehouse_rss_mib'])
                sleep_left = period - (time.monotonic() - op_t0)
                if sleep_left > 0:
                    time.sleep(min(sleep_left, 0.5))

            # 压测收尾清理
            for fn in (
                lambda: bridge.call_service('clear_fault'),
                lambda: bridge.call_service('clear_transport_fault'),
                lambda: bridge.cancel_mission(),
                lambda: bridge.call_service('reset_safety'),
            ):
                try:
                    fn()
                except Exception:
                    pass

            end_res = self._sample_resources()
            fail_rate = round(failures / max(1, ops + failures) * 100.0, 2)
            summary = {
                'passed': fail_rate <= 15.0,
                'kind': kind,
                'operations': ops,
                'failures': failures,
                'failure_rate_pct': fail_rate,
                'latency': _latency_stats(latencies),
                'rss_start_mib': start_res['warehouse_rss_mib'],
                'rss_peak_mib': round(peak_rss, 1),
                'rss_end_mib': end_res['warehouse_rss_mib'],
                'rss_growth_mib': round(end_res['warehouse_rss_mib'] - start_res['warehouse_rss_mib'], 1),
            }
            with self._jobs_lock:
                job['summary'] = summary
            self._write_evidence(job, {'passed': summary['passed'], 'summary': summary, 'iterations': []})

        return self._start_job(
            'stress', f'压力测试：{kind} ({int(duration_sec)}s)',
            {'kind': kind, 'duration_sec': duration_sec, 'rate_hz': rate_hz}, worker,
        )

    def start_performance(self, body):
        body = body if isinstance(body, dict) else {}
        runs = _clamp_int(body.get('runs', 2), 'runs', 1, 10)
        preset = str(body.get('mission_preset') or 'cross_zone').strip()
        if preset not in MISSION_PRESETS:
            preset = 'cross_zone'
        scenario = str(body.get('warehouse_scenario') or 'normal_operation').strip()
        if scenario not in SHIFT_SCENARIOS:
            scenario = 'normal_operation'

        def worker(job):
            bridge = self.ensure_bridge()
            spec = {
                'name': f'perf_{preset}',
                'warehouse_scenario': scenario,
                'mission': {'preset': preset},
                'expected': {'result': 'COMPLETED', 'collision_count': 0},
            }
            records = []
            cpu_samples = []
            rss_samples = []
            odom_hz = []
            scan_hz = []
            for idx in range(1, runs + 1):
                if self._job_cancel.is_set():
                    raise JobCancelled()
                with self._jobs_lock:
                    job['stage'] = f'性能采样 {idx}/{runs}'
                    job['progress'] = round((idx - 1) / runs, 3)
                rec = self._run_one_scenario(job, spec, iteration=idx, mission_timeout=self.scenario_timeout)
                snap = bridge.snapshot()
                res = self._sample_resources()
                rates = snap.get('rates') or {}
                cpu_samples.append(res['warehouse_cpu_pct'])
                rss_samples.append(res['warehouse_rss_mib'])
                odom_hz.append(float(rates.get('/odom') or 0.0))
                scan_hz.append(float(rates.get('/scan') or 0.0))
                rec['rates'] = rates
                rec['localization'] = snap.get('localization')
                records.append(rec)
                with self._jobs_lock:
                    job['iterations'] = list(records)

            durs = [r['duration_sec'] for r in records]
            passed = all(r['passed'] for r in records)
            summary = {
                'passed': passed,
                'runs': len(records),
                'avg_duration_sec': round(sum(durs) / len(durs), 2) if durs else 0.0,
                'max_duration_sec': round(max(durs), 2) if durs else 0.0,
                'avg_cpu_pct': round(sum(cpu_samples) / len(cpu_samples), 1) if cpu_samples else 0.0,
                'peak_rss_mib': round(max(rss_samples), 1) if rss_samples else 0.0,
                'avg_odom_hz': round(sum(odom_hz) / len(odom_hz), 1) if odom_hz else 0.0,
                'avg_scan_hz': round(sum(scan_hz) / len(scan_hz), 1) if scan_hz else 0.0,
                'total_collisions': sum(r['collisions'] for r in records),
            }
            with self._jobs_lock:
                job['summary'] = summary
            self._write_evidence(job, {'passed': passed, 'summary': summary, 'iterations': records})

        return self._start_job(
            'performance', f'性能测试：{preset} ×{runs}',
            {'runs': runs, 'mission_preset': preset, 'warehouse_scenario': scenario}, worker,
        )
