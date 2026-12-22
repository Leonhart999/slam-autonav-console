"""割草机器人仿真业务逻辑（mower_service.py）。

在控制台后端里驱动工程内的 lawn_mower_ws（割草 SIL）：
  * 仿真启停（独立 ROS_DOMAIN_ID 的 mower_sil 进程，经 ProcessManager 管理）
  * 实时状态聚合（MowerBridge，见 mower_ros.py）
  * 手动故障注入与定时故障窗口（传感器断流、安全联锁、定位漂移、障碍识别失效、幻影障碍）
  * 自动场景库与异常场景仿真（ros2 run mower_tests scenario_runner）
  * 可靠性测试（场景多次重复统计通过率/最长连续失败）、压力测试（障碍风暴/传感器风暴/
    任务切换风暴/混合）、性能测试（任务 KPI + 资源采样 + 话题频率）
所有长任务串行执行，记录持久化到 <data_root>/mower/runs/jobs.json，证据写入 results_dir。
"""
from collections import deque
import gc
import json
import math
import os
from pathlib import Path
import queue
import re
import shutil
import signal
import subprocess
import threading
import time
import uuid

import yaml

from .mower_ros import MowerBridge, MowerRosError, _finite

NAME_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$')
ACTIVE_MISSION_STATES = {
    'PLANNING', 'MOWING', 'BLOCKED', 'PAUSED', 'RETURNING_TO_DOCK', 'CHARGING', 'FINAL_RETURN',
    'RESUMING', 'RECOVERING', 'REPLANNING', 'NAVIGATING', 'AVOIDING',
}
SENSORS = ('obstacle', 'lidar', 'ultrasonic', 'camera', 'rtk')
SAFETY_INPUTS = ('emergency_stop', 'bumper', 'lifted', 'tilted')
FAULT_TYPES = (
    'localization_drift', 'localization_jump', 'perception_blind_dynamic', 'perception_blind_all',
    'phantom_obstacle', 'estop', 'bumper', 'tilted',
)
STRESS_KINDS = ('obstacle_storm', 'sensor_storm', 'mission_cycle', 'mixed')

# 定时故障窗口：开始注入 -> 到达时间或主动取消 -> 自动恢复。
# 每个动作是 (kind, ...): ('sensor', name, value) / ('localization', values) /
# ('perception', values) / ('safety', input, active) / ('reset_safety',)
FAULT_WINDOW_PRESETS = {
    'temporary_obstacle': {
        'default_duration': 8.0,
        'start': [('sensor', 'obstacle', True)],
        'recovery': [('sensor', 'obstacle', False)],
    },
    'lidar_dropout': {
        'default_duration': 5.0,
        'start': [('sensor', 'lidar', False)],
        'recovery': [('sensor', 'lidar', True)],
    },
    'ultrasonic_dropout': {
        'default_duration': 5.0,
        'start': [('sensor', 'ultrasonic', False)],
        'recovery': [('sensor', 'ultrasonic', True)],
    },
    'camera_dropout': {
        'default_duration': 5.0,
        'start': [('sensor', 'camera', False)],
        'recovery': [('sensor', 'camera', True)],
    },
    'rtk_dropout': {
        'default_duration': 5.0,
        'start': [('sensor', 'rtk', False)],
        'recovery': [('sensor', 'rtk', True)],
    },
    'proximity_dropout': {
        'default_duration': 5.0,
        'start': [('sensor', 'lidar', False), ('sensor', 'ultrasonic', False)],
        'recovery': [('sensor', 'lidar', True), ('sensor', 'ultrasonic', True)],
    },
    'localization_drift': {
        'default_duration': 8.0,
        'start': [('localization', {'mode': 'drift', 'drift_x': 0.0, 'drift_y': 0.08, 'drift_yaw': 0.0})],
        'recovery': [('localization', {'mode': 'none'})],
    },
    'perception_blind': {
        'default_duration': 8.0,
        'start': [('perception', {'mode': 'blind_dynamic'})],
        'recovery': [('perception', {'mode': 'none'})],
    },
    'emergency_stop': {
        'default_duration': 3.0,
        'start': [('safety', 'emergency_stop', True)],
        'recovery': [('safety', 'emergency_stop', False), ('reset_safety',)],
    },
}


class MowerError(Exception):
    """割草服务业务错误（由路由层转换成 HTTP 错误码，网页按当前语言翻译）。"""

    def __init__(self, status, code, **params):
        super().__init__(status, code, params)
        self.status, self.code, self.params = status, code, params


class JobCancelled(Exception):
    pass


class JobFailed(Exception):
    pass


def _finite_float(value, name, minimum=None, maximum=None):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise MowerError(400, 'mower_invalid_field', field=name)
    if not math.isfinite(number):
        raise MowerError(400, 'mower_invalid_field', field=name)
    if minimum is not None and number < minimum:
        raise MowerError(400, 'mower_invalid_field', field=name)
    if maximum is not None and number > maximum:
        raise MowerError(400, 'mower_invalid_field', field=name)
    return number


def _clamp_int(value, name, minimum, maximum):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise MowerError(400, 'mower_invalid_field', field=name)
    if isinstance(value, bool) or number < minimum or number > maximum:
        raise MowerError(400, 'mower_invalid_field', field=name)
    return number


def _bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip().lower() in ('1', 'true', 'yes', 'on')
    return bool(value)


def _safe_path_name(text):
    return re.sub(r'[^A-Za-z0-9_.-]+', '_', text).strip('_') or 'item'


def latency_stats(values_ms):
    if not values_ms:
        return {'count': 0}
    ordered = sorted(float(v) for v in values_ms)
    n = len(ordered)
    p50 = ordered[n // 2]
    p95 = ordered[min(n - 1, max(0, int(math.ceil(0.95 * n)) - 1))]
    return {
        'count': n, 'min': round(ordered[0], 2), 'mean': round(sum(ordered) / n, 2),
        'p50': round(p50, 2), 'p95': round(p95, 2), 'max': round(ordered[-1], 2),
    }


def _kill_process_group(proc, wait_sigint=3.0):
    if proc is None or proc.poll() is not None:
        return
    for sig, wait in ((signal.SIGINT, wait_sigint), (signal.SIGTERM, 2.0), (signal.SIGKILL, 1.0)):
        try:
            os.killpg(proc.pid, sig)
        except (ProcessLookupError, PermissionError, OSError):
            return
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                return
            time.sleep(0.1)


class ResourceSampler:
    """后台采集割草相关进程的 CPU / 内存占用（psutil）。"""

    MARKERS = ('mower_', 'scenario_runner', 'ros2 launch mower_bringup')

    def __init__(self, period=0.5):
        self.period = period
        self.samples = []
        self._stop = threading.Event()
        self._thread = None
        self._psutil = None

    def _sample(self):
        psutil = self._psutil
        rss_mb = 0.0
        cpu = 0.0
        processes = 0
        for proc in psutil.process_iter(['pid', 'cmdline', 'memory_info']):
            try:
                cmdline = proc.info.get('cmdline') or []
                cmd = ' '.join(cmdline)
                if not cmd or 'robot_console' in cmd or 'mower_console_bridge' in cmd:
                    continue
                if not any(marker in cmd for marker in self.MARKERS):
                    continue
                memory = proc.info.get('memory_info')
                if memory is not None:
                    rss_mb += memory.rss / 1.0e6
                try:
                    cpu += proc.cpu_percent(interval=None)
                except Exception:
                    pass
                processes += 1
            except Exception:
                continue
        return {
            'time': time.time(), 'processes': processes, 'rss_mb': round(rss_mb, 1),
            'cpu_percent': round(cpu, 1), 'system_cpu': psutil.cpu_percent(),
            'system_mem': psutil.virtual_memory().percent,
        }

    def _run(self):
        while not self._stop.is_set():
            try:
                self.samples.append(self._sample())
            except Exception:
                pass
            self._stop.wait(self.period)

    def start(self):
        try:
            import psutil
            self._psutil = psutil
        except Exception:
            self._psutil = None
            return
        self._stop.clear()
        self.samples = []
        try:
            self._sample()           # 先调用一次让 psutil 初始化每个进程的 cpu 计数
        except Exception:
            pass
        time.sleep(0.1)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1.5)

    def summary(self):
        samples = self.samples
        if not samples:
            return {'samples': 0}
        cpu = [s['cpu_percent'] for s in samples]
        rss = [s['rss_mb'] for s in samples]
        sys_cpu = [s['system_cpu'] for s in samples]
        return {
            'samples': len(samples), 'processes_max': max(s['processes'] for s in samples),
            'cpu_avg': round(sum(cpu) / len(cpu), 1), 'cpu_max': round(max(cpu), 1),
            'rss_avg_mb': round(sum(rss) / len(rss), 1), 'rss_max_mb': round(max(rss), 1),
            'system_cpu_avg': round(sum(sys_cpu) / len(sys_cpu), 1),
            'system_mem_max': max(s['system_mem'] for s in samples),
        }


class FaultWindow:
    """带倒计时的故障窗口：到期或取消时自动执行恢复动作。"""

    def __init__(self, service):
        self.service = service
        self._lock = threading.RLock()
        self._state = {
            'active': False, 'preset': None, 'duration': 0.0, 'started_at': None, 'deadline': None,
            'state': 'IDLE', 'recovery_errors': [], 'last_preset': None, 'last_state': 'IDLE',
        }
        self._cancel = threading.Event()
        self._thread = None

    def status(self):
        with self._lock:
            state = dict(self._state)
        if state['active'] and state['deadline'] is not None:
            state['remaining'] = round(max(0.0, state['deadline'] - time.monotonic()), 1)
        else:
            state['remaining'] = 0.0
        return state

    def start(self, preset_id, duration=None):
        preset = FAULT_WINDOW_PRESETS.get(preset_id)
        if preset is None:
            raise MowerError(404, 'mower_window_invalid_preset', preset=str(preset_id))
        seconds = float(preset['default_duration'] if duration is None else duration)
        if not math.isfinite(seconds) or not 1.0 <= seconds <= 120.0:
            raise MowerError(400, 'mower_window_invalid_duration')
        with self._lock:
            if self._state['active']:
                raise MowerError(409, 'mower_window_active', preset=self._state['preset'])
            self.service.ensure_bridge()
            self._cancel.clear()
            self._state.update(active=True, preset=preset_id, duration=seconds, started_at=time.time(),
                               deadline=time.monotonic() + seconds, state='RUNNING', recovery_errors=[],
                               last_preset=preset_id)
            thread = threading.Thread(target=self._run, args=(preset_id, preset, seconds), daemon=True)
            self._thread = thread
        try:
            self.service.apply_fault_actions(preset['start'], label=f'window:{preset_id}:start')
        except Exception:
            with self._lock:
                self._state.update(active=False, state='FAILED', last_state='FAILED')
            raise
        thread.start()
        return self.status()

    def _run(self, preset_id, preset, seconds):
        cancelled = self._cancel.wait(seconds)
        errors = []
        for action in preset['recovery']:
            try:
                self.service.apply_fault_action(action, label=f'window:{preset_id}:recovery')
            except Exception as exc:
                errors.append(str(exc))
        with self._lock:
            state = 'CANCELLED' if cancelled else 'COMPLETED'
            self._state.update(active=False, preset=None, deadline=None, state='IDLE',
                               last_state=state, recovery_errors=errors)
        self.service.log_audit('window', preset_id, not errors,
                               'fault window ' + ('cancelled' if cancelled else 'completed')
                               + (' with recovery errors' if errors else ''))

    def cancel(self):
        with self._lock:
            if not self._state['active']:
                return self.status()
            self._cancel.set()
            thread = self._thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=4.0)
        return self.status()

    def shutdown(self):
        try:
            self.cancel()
        except Exception:
            pass


class MowerService:
    def __init__(self, cfg, procs, control, logger=None):
        options = dict(cfg.get('mower') or {})
        self.enabled = bool(options.get('enabled', True))
        self.cfg = options
        self.procs = procs
        self.control = control
        self.logger = logger
        self.stack_name = options.get('stack', 'mower_sil')
        self.domain_id = int(options.get('ros_domain_id', 93))
        self.workspace = options.get('workspace', '')
        self.scenarios_dir = Path(options.get('scenarios_dir') or os.path.join(self.workspace, 'scenarios'))
        self.results_dir = Path(options.get('results_dir') or '/tmp/mower_results')
        self.runs_dir = Path(options.get('runs_dir') or '/tmp/mower_runs')
        self.reports_dir = Path(options.get('reports_dir') or '/tmp/mower_reports')
        self.map_cfg = options.get('map') or {
            'min_x': -4.0, 'min_y': -3.0, 'max_x': 4.0, 'max_y': 3.0,
            'dock_x': -3.5, 'dock_y': -2.5,
            'exclusions': [{'x': 1.2, 'y': 0.8, 'radius': 0.65}, {'x': -1.1, 'y': -0.5, 'radius': 0.40}],
        }
        self.models = list(options.get('models') or ['generic', 'orion_x7', 'orion_x7_research'])
        self.backends = list(options.get('backends') or ['nav2', 'deterministic'])
        self.default_model = options.get('default_model', self.models[0])
        self.default_backend = options.get('default_backend', self.backends[0])
        self.service_timeout = float(options.get('service_timeout', 8.0))
        self.scenario_timeout = float(options.get('scenario_timeout', 600.0))
        self._lock = threading.RLock()
        self._bridge = None
        self._bridge_error = None
        self._last_bridge_log = 0.0
        self.audit = deque(maxlen=300)
        self.window = FaultWindow(self)
        self._jobs_lock = threading.RLock()
        self._active_job_id = None
        self._job_cancel = threading.Event()
        self._job_proc = None
        self._job_thread = None
        self._jobs = self._load_jobs()
        self._log = getattr(logger, 'info', None) or (lambda text: None)

    # ---------------- 基础 ----------------

    def _log_info(self, text):
        if self.logger is not None:
            try:
                self.logger.info(text)
            except Exception:
                pass

    def _require_enabled(self):
        if not self.enabled:
            raise MowerError(404, 'mower_disabled')

    def ensure_bridge(self):
        self._require_enabled()
        with self._lock:
            if self._bridge is None:
                self._bridge = MowerBridge(self.domain_id, self.service_timeout, self.logger)
            bridge = self._bridge
        if not bridge.started:
            try:
                bridge.start()
                self._bridge_error = None
                self._log_info(f'割草 ROS 桥接已启动（ROS_DOMAIN_ID={self.domain_id}）')
            except MowerRosError as exc:
                self._bridge_error = exc
                now = time.monotonic()
                if now - self._last_bridge_log > 30.0:
                    self._last_bridge_log = now
                    self._log_info(f'割草 ROS 桥接不可用：{exc.params.get("reason", exc.code)}')
                raise
        return bridge

    def log_audit(self, action, target, ok, message=''):
        entry = {'time': time.time(), 'action': str(action), 'target': str(target),
                 'ok': bool(ok), 'message': str(message)[:300]}
        with self._lock:
            self.audit.append(entry)
        return entry

    def stack(self):
        return self.procs.get(self.stack_name) if self.procs is not None else None

    def stack_running(self):
        stack = self.stack()
        return stack is not None and stack.state() == 'running'

    def require_running(self):
        self._require_enabled()
        if self.stack() is None:
            raise MowerError(404, 'mower_stack_missing', name=self.stack_name)
        if not self.stack_running():
            raise MowerError(409, 'mower_not_running')

    def _call(self, action, target, method, *args, **kwargs):
        bridge = self.ensure_bridge()
        try:
            result = method(bridge, *args, **kwargs)
        except MowerRosError as exc:
            self.log_audit(action, target, False, exc.params.get('reason') or exc.params.get('service') or exc.code)
            raise
        ok = True
        message = ''
        if isinstance(result, dict):
            if 'success' in result:
                ok = bool(result['success'])
            message = str(result.get('message') or '')
        self.log_audit(action, target, ok, message)
        if isinstance(result, dict) and result.get('success') is False:
            raise MowerError(409, 'mower_action_rejected', reason=message or action)
        return result

    def apply_fault_action(self, action, label='fault'):
        kind = action[0]
        if kind == 'sensor':
            return self._call(f'{label}:{action[1]}', action[1], lambda b: b.set_sensor(action[1], action[2]))
        if kind == 'localization':
            return self._call(f'{label}:localization', action[1].get('mode', 'none'),
                              lambda b: b.set_localization_fault(action[1]))
        if kind == 'perception':
            return self._call(f'{label}:perception', action[1].get('mode', 'none'),
                              lambda b: b.set_perception_fault(action[1]))
        if kind == 'safety':
            return self._call(f'{label}:{action[1]}', action[1],
                              lambda b: self._set_safety_input(b, action[1], action[2]))
        if kind == 'reset_safety':
            return self._call(f'{label}:reset_safety', 'safety', lambda b: b.reset_safety())
        raise MowerError(400, 'mower_invalid_request', reason=str(kind))

    def apply_fault_actions(self, actions, label='fault'):
        results = []
        for index, action in enumerate(actions):
            try:
                results.append(self.apply_fault_action(action, label=label))
            except Exception:
                # 把已经执行的动作恢复回去，避免半注入状态
                for undo in reversed(actions[:index]):
                    try:
                        self.apply_fault_action(self._inverse_action(undo), label=f'{label}:rollback')
                    except Exception:
                        pass
                raise
        return results

    @staticmethod
    def _inverse_action(action):
        kind = action[0]
        if kind == 'sensor':
            return ('sensor', action[1], not action[2])
        if kind == 'localization':
            return ('localization', {'mode': 'none'})
        if kind == 'perception':
            return ('perception', {'mode': 'none'})
        if kind == 'safety':
            return ('safety', action[1], not action[2])
        return action

    def _set_safety_input(self, bridge, name, active):
        if name not in SAFETY_INPUTS:
            raise MowerError(400, 'mower_invalid_request', reason=f'safety input {name}')
        topic = {
            'emergency_stop': '/emergency_stop', 'bumper': '/bumper',
            'lifted': '/mower/lifted', 'tilted': '/mower/tilted',
        }[name]
        bridge.publish_bool(topic, bool(active))
        return {'success': True, 'message': f'{name} {"activated" if active else "released"}'}

    # ---------------- 仿真启停 ----------------

    def start_simulation(self, body):
        self._require_enabled()
        body = body if isinstance(body, dict) else {}
        model = str(body.get('model') or self.default_model)
        backend = str(body.get('backend') or self.default_backend)
        if model not in self.models:
            raise MowerError(400, 'mower_invalid_model', model=model)
        if backend not in self.backends:
            raise MowerError(400, 'mower_invalid_backend', backend=backend)
        sensors = _bool(body.get('sensors'), True)
        camera = _bool(body.get('camera'), True)
        voice = _bool(body.get('voice'), True)
        rviz = _bool(body.get('rviz'), False)
        voice_backend = str(body.get('voice_backend') or 'log')
        if voice_backend not in ('log', 'wav'):
            raise MowerError(400, 'mower_invalid_request', reason='voice_backend')
        if self.stack() is None:
            raise MowerError(404, 'mower_stack_missing', name=self.stack_name)
        if self.control is not None and getattr(self.control, 'restarting', None) is not None \
                and self.control.restarting.is_set():
            raise MowerError(409, 'console_restarting')
        extra = [
            f'mower_model:={model}', f'navigation_backend:={backend}', f'rviz:={str(rviz).lower()}',
            'panel:=false', f'sensors:={str(sensors).lower()}', f'camera:={str(camera).lower()}',
            f'voice:={str(voice).lower()}', f'voice_backend:={voice_backend}',
        ]
        from .process_manager import StackClosing, StackRunning
        try:
            info = self.procs.start(self.stack_name, extra, preset=model, origin='mower')
        except StackRunning:
            raise MowerError(409, 'mower_already_running')
        except StackClosing:
            raise MowerError(409, 'console_restarting')
        except OSError as exc:
            raise MowerError(500, 'start_failed', name=self.stack_name, reason=str(exc))
        # 启动仿真时如果桥接已经在运行就复位控制台任务句柄；桥接本身由状态轮询按需启动
        if self._bridge is not None and self._bridge.started:
            try:
                self._bridge.reset_console_mission()
            except Exception:
                pass
        self.log_audit('start_simulation', model, True, f'backend={backend}')
        return {'stack': info, 'model': model, 'backend': backend}

    def stop_simulation(self):
        self._require_enabled()
        stack = self.stack()
        if stack is None:
            raise MowerError(404, 'mower_stack_missing', name=self.stack_name)
        try:
            self.window.cancel()
        except Exception:
            pass
        if self._active_job_id is not None:
            try:
                self.cancel_job(self._active_job_id)
            except Exception:
                pass
        info = self.procs.request_stop(self.stack_name)
        self.log_audit('stop_simulation', self.stack_name, True, '')
        # 内存优化：仿真停止后释放割草 ROS 桥接节点与独立 DDS 上下文，避免后台空转占用内存
        self._release_bridge()
        return {'stack': info}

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

    def reset_simulation(self):
        result = self._call('reset_simulation', 'simulation', lambda b: b.reset_simulation())
        if self._bridge is not None:
            self._bridge.reset_console_mission()
        return result

    # ---------------- 状态 ----------------

    def snapshot(self):
        stack = self.stack()
        info = stack.info() if stack is not None else None
        running = bool(info and info['state'] == 'running')
        bridge_state = None
        bridge_error = None
        if self.enabled:
            # 内存优化：仅在割草仿真运行中或已有活动任务时启动/读取 ROS 桥接；未运行时不创建多余的 DDS 上下文与订阅
            if running or self._active_job_id is not None:
                try:
                    bridge_state = self.ensure_bridge().snapshot()
                except MowerRosError as exc:
                    bridge_error = {'code': exc.code, 'params': exc.params}
            elif self._bridge is not None and self._bridge.started:
                self._release_bridge()
        with self._jobs_lock:
            active = self._job_public(self._find_job(self._active_job_id)) if self._active_job_id else None
            latest = self._job_summary(self._jobs[0]) if self._jobs else None
        with self._lock:
            audit = list(self.audit)[-40:]
        install_ready = bool(self.workspace) and os.path.isfile(
            os.path.join(self.workspace, 'install', 'setup.bash'))
        return _finite({
            'enabled': self.enabled,
            'workspace': self.workspace,
            'install_ready': install_ready,
            'scenarios_ready': self.scenarios_dir.is_dir(),
            'ros_domain_id': self.domain_id,
            'stack_name': self.stack_name,
            'stack': info,
            'running': bool(info and info['state'] == 'running'),
            'models': self.models,
            'backends': self.backends,
            'default_model': self.default_model,
            'default_backend': self.default_backend,
            'map': self.map_cfg,
            'bridge': bridge_state,
            'bridge_error': bridge_error,
            'window': self.window.status(),
            'window_presets': [
                {'id': key, 'default_duration': value['default_duration']}
                for key, value in FAULT_WINDOW_PRESETS.items()
            ],
            'job': active,
            'latest_job': latest,
            'jobs_count': len(self._jobs),
            'audit': audit,
            'fault_types': list(FAULT_TYPES),
            'stress_kinds': list(STRESS_KINDS),
        })

    def map_snapshot(self):
        bridge = self.ensure_bridge()
        return bridge.map_snapshot()

    # ---------------- 任务与服务动作 ----------------

    def plan_coverage(self, body):
        body = body if isinstance(body, dict) else {}
        values = {
            'min_x': _finite_float(body.get('min_x', self.map_cfg['min_x']), 'min_x', -100.0, 100.0),
            'min_y': _finite_float(body.get('min_y', self.map_cfg['min_y']), 'min_y', -100.0, 100.0),
            'max_x': _finite_float(body.get('max_x', self.map_cfg['max_x']), 'max_x', -100.0, 100.0),
            'max_y': _finite_float(body.get('max_y', self.map_cfg['max_y']), 'max_y', -100.0, 100.0),
            'cutting_width': _finite_float(body.get('cutting_width', 0.42), 'cutting_width', 0.05, 5.0),
            'overlap_ratio': _finite_float(body.get('overlap_ratio', 0.10), 'overlap_ratio', 0.0, 0.9),
            'safety_margin': _finite_float(body.get('safety_margin', 0.25), 'safety_margin', 0.0, 5.0),
            'sweep_angle': _finite_float(body.get('sweep_angle', 0.0), 'sweep_angle', -math.pi, math.pi),
        }
        if values['max_x'] <= values['min_x'] or values['max_y'] <= values['min_y']:
            raise MowerError(400, 'mower_invalid_field', field='bounds')
        result = self._call('plan_coverage', 'coverage', lambda b: b.plan_coverage(values))
        return result

    def mission_goal(self, body):
        body = body if isinstance(body, dict) else {}
        lawn = str(body.get('lawn_id') or 'simple_lawn_v1').strip() or 'simple_lawn_v1'
        if len(lawn) > 60:
            raise MowerError(400, 'mower_invalid_field', field='lawn_id')
        return {
            'lawn_id': lawn,
            'target_coverage_ratio': _finite_float(body.get('target_coverage_ratio', 0.5),
                                                   'target_coverage_ratio', 0.0, 1.0),
            'cutting_width': _finite_float(body.get('cutting_width', 0.42), 'cutting_width', 0.05, 5.0),
            'overlap_ratio': _finite_float(body.get('overlap_ratio', 0.10), 'overlap_ratio', 0.0, 0.9),
            'sweep_angle': _finite_float(body.get('sweep_angle', 0.0), 'sweep_angle', -math.pi, math.pi),
            'include_edge_pass': _bool(body.get('include_edge_pass'), False),
            'enable_recharge': _bool(body.get('enable_recharge'), True),
        }

    def start_mission(self, body):
        goal = self.mission_goal(body)
        result = self._call('start_mission', goal['lawn_id'], lambda b: b.start_mission(goal))
        return {'accepted': True, 'goal': goal, **result}

    def control_mission(self, command):
        command = str(command or '').strip().lower()
        if command not in ('pause', 'resume', 'replan', 'skip'):
            raise MowerError(400, 'mower_invalid_request', reason='mission command')
        return self._call(f'mission_{command}', command, lambda b: b.control_mission(command))

    def cancel_mission(self):
        return self._call('cancel_mission', 'mission', lambda b: b.cancel_mission(wait=False))

    def set_battery(self, body):
        body = body if isinstance(body, dict) else {}
        percentage = _finite_float(body.get('percentage'), 'percentage', 0.0, 1.0)
        return self._call('set_battery', f'{percentage:.2f}', lambda b: b.set_battery(percentage))

    # ---------------- 故障注入 ----------------

    def set_sensor(self, body):
        body = body if isinstance(body, dict) else {}
        sensor = str(body.get('sensor') or '')
        if sensor not in SENSORS:
            raise MowerError(400, 'mower_sensor_invalid')
        enabled = _bool(body.get('enabled'), True)
        return self._call(f'sensor_{sensor}', 'on' if enabled else 'off',
                          lambda b: b.set_sensor(sensor, enabled))

    def set_safety(self, body):
        body = body if isinstance(body, dict) else {}
        name = str(body.get('input') or '')
        if name not in SAFETY_INPUTS:
            raise MowerError(400, 'mower_invalid_request', reason='safety input')
        active = _bool(body.get('active'), False)
        return self._call(f'safety_{name}', 'active' if active else 'release',
                          lambda b: self._set_safety_input(b, name, active))

    def reset_safety(self):
        return self._call('reset_safety', 'safety', lambda b: b.reset_safety())

    def set_localization_fault(self, body):
        body = body if isinstance(body, dict) else {}
        mode = str(body.get('mode') or 'none').strip().lower()
        if mode not in ('none', 'drift', 'jump'):
            raise MowerError(400, 'mower_invalid_request', reason='localization mode')
        values = {'mode': mode}
        for key in ('drift_x', 'drift_y', 'drift_yaw', 'jump_x', 'jump_y', 'jump_yaw'):
            if key in body and body.get(key) is not None:
                limit = 10.0 if key.startswith('jump') else 5.0
                values[key] = _finite_float(body.get(key, 0.0), key, -limit, limit)
        return self._call(f'localization_{mode}', mode, lambda b: b.set_localization_fault(values))

    def set_perception_fault(self, body):
        body = body if isinstance(body, dict) else {}
        mode = str(body.get('mode') or 'none').strip().lower()
        if mode not in ('none', 'blind_dynamic', 'blind_all', 'phantom'):
            raise MowerError(400, 'mower_invalid_request', reason='perception mode')
        values = {'mode': mode}
        if mode == 'phantom':
            values['phantom_x'] = _finite_float(body.get('phantom_x', 0.0), 'phantom_x', -20.0, 20.0)
            values['phantom_y'] = _finite_float(body.get('phantom_y', 0.0), 'phantom_y', -20.0, 20.0)
            values['phantom_radius'] = _finite_float(body.get('phantom_radius', 0.2),
                                                     'phantom_radius', 0.02, 3.0)
        return self._call(f'perception_{mode}', mode, lambda b: b.set_perception_fault(values))

    def obstacle_manage(self, body):
        body = body if isinstance(body, dict) else {}
        command = str(body.get('command') or '').strip().lower()
        if command == 'reset':
            return self.obstacle_reset()
        if command not in ('spawn', 'move', 'remove'):
            raise MowerError(400, 'mower_invalid_request', reason='obstacle command')
        obstacle_id = str(body.get('obstacle_id') or '').strip()
        if not NAME_RE.match(obstacle_id):
            raise MowerError(400, 'mower_invalid_field', field='obstacle_id')
        values = {'command': command, 'obstacle_id': obstacle_id,
                  'radius': 0.2, 'velocity_x': 0.0, 'velocity_y': 0.0}
        if command in ('spawn', 'move'):
            values['x'] = _finite_float(body.get('x'), 'x', -50.0, 50.0)
            values['y'] = _finite_float(body.get('y'), 'y', -50.0, 50.0)
            values['radius'] = _finite_float(body.get('radius', 0.2), 'radius', 0.02, 3.0)
            values['velocity_x'] = _finite_float(body.get('velocity_x', 0.0), 'velocity_x', -5.0, 5.0)
            values['velocity_y'] = _finite_float(body.get('velocity_y', 0.0), 'velocity_y', -5.0, 5.0)
        return self._call(f'obstacle_{command}', obstacle_id, lambda b: b.manage_obstacle(values))

    def obstacle_reset(self):
        return self._call('obstacles_reset', 'all', lambda b: b.reset_obstacles())

    def voice(self, body):
        body = body if isinstance(body, dict) else {}
        action = str(body.get('action') or '').strip().lower()
        if action not in ('enable', 'disable', 'test', 'stop'):
            raise MowerError(400, 'mower_voice_action_invalid')
        return self._call(f'voice_{action}', action, lambda b: b.voice_action(action))

    # ---------------- 场景库 ----------------

    def _load_scenario_yaml(self, path):
        try:
            data = yaml.safe_load(Path(path).read_text(encoding='utf-8')) or {}
        except (OSError, yaml.YAMLError):
            return None
        item = data.get('scenario') if isinstance(data, dict) else None
        return item if isinstance(item, dict) else None

    def list_scenarios(self):
        scenarios = []
        if not self.scenarios_dir.is_dir():
            return scenarios
        paths = sorted(self.scenarios_dir.glob('*.yaml'))
        abnormal_dir = self.scenarios_dir / 'abnormal'
        if abnormal_dir.is_dir():
            paths += sorted(abnormal_dir.glob('*.yaml'))
        custom_dir = self.reports_dir / 'abnormal'
        if custom_dir.is_dir():
            paths += sorted(custom_dir.glob('*.yaml'))
        seen = set()
        for path in paths:
            item = self._load_scenario_yaml(path)
            if item is None:
                continue
            scenario_id = str(item.get('id') or path.stem)
            if scenario_id in seen:
                continue
            seen.add(scenario_id)
            try:
                rel = path.resolve().relative_to(self.scenarios_dir.resolve()).as_posix()
                abnormal = rel.startswith('abnormal/')
            except ValueError:
                rel = path.name
                abnormal = True     # 用户自定义/生成的异常场景
            events = item.get('events') or []
            scenario = {
                'id': scenario_id,
                'file': str(path),
                'relative': rel,
                'abnormal': abnormal,
                'custom': abnormal and path.parent == custom_dir,
                'description': str(item.get('description') or ''),
                'timeout_sec': float(item.get('timeout_sec', 120.0)),
                'initial_battery': float(item.get('initial_battery', 1.0)),
                'goal': item.get('goal') or {},
                'expected': item.get('expected') or {},
                'events': [{'at_sec': float(e.get('at_sec', 0.0)), 'type': str(e.get('type', ''))}
                           for e in events if isinstance(e, dict)],
                'event_count': len(events),
            }
            scenarios.append(scenario)
        return scenarios

    def find_scenario(self, scenario_id):
        for scenario in self.list_scenarios():
            if scenario['id'] == scenario_id or Path(scenario['file']).name == scenario_id \
                    or scenario['relative'] == scenario_id:
                return scenario
        raise MowerError(404, 'mower_scenario_not_found', id=str(scenario_id))

    # ---------------- 测试任务框架 ----------------

    def _jobs_path(self):
        return self.runs_dir / 'jobs.json'

    def _load_jobs(self):
        path = self._jobs_path()
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            jobs = data.get('jobs') if isinstance(data, dict) else data
            if not isinstance(jobs, list):
                return []
            for job in jobs:
                if isinstance(job, dict) and job.get('state') == 'running':
                    job.update(state='failed', finished_at=time.time(),
                               error='控制台重启，任务被中断')
            return jobs[:40]
        except (OSError, ValueError):
            return []

    def _save_jobs(self):
        try:
            self.runs_dir.mkdir(parents=True, exist_ok=True)
            payload = json.dumps(_finite({'jobs': self._jobs[:40]}), ensure_ascii=False, indent=1)
            tmp = self._jobs_path().with_suffix('.json.tmp')
            tmp.write_text(payload, encoding='utf-8')
            os.replace(tmp, self._jobs_path())
        except OSError:
            pass

    def _find_job(self, job_id):
        return next((j for j in self._jobs if j.get('id') == job_id), None)

    @staticmethod
    def _job_summary(job):
        if job is None:
            return None
        return {
            'id': job['id'], 'kind': job['kind'], 'title': job.get('title', ''),
            'state': job.get('state'), 'started_at': job.get('started_at'),
            'finished_at': job.get('finished_at'), 'progress': dict(job.get('progress') or {}),
            'summary': job.get('summary') or {}, 'error': job.get('error'),
            'params': job.get('params') or {}, 'files': list(job.get('files') or []),
            'run_count': len(job.get('runs') or []),
        }

    def _job_public(self, job):
        if job is None:
            return None
        data = dict(job)
        data['run_count'] = len(job.get('runs') or [])
        return _finite(data)

    def list_jobs(self):
        with self._jobs_lock:
            return {'jobs': [self._job_summary(j) for j in self._jobs],
                    'active': self._active_job_id}

    def get_job(self, job_id):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is None:
                raise MowerError(404, 'mower_job_not_found', id=str(job_id))
            return self._job_public(job)

    def delete_job(self, job_id):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is None:
                raise MowerError(404, 'mower_job_not_found', id=str(job_id))
            if job_id == self._active_job_id:
                raise MowerError(409, 'mower_job_running', id=job_id)
            self._jobs.remove(job)
        self._save_jobs()
        return {'deleted': job_id}

    def _mutate(self, job_id, fn):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is not None:
                fn(job)
                return True
            return False

    def _append_log(self, job_id, line):
        text = str(line).rstrip('\n')
        if not text:
            return
        def update(job):
            log = job.setdefault('log', [])
            log.append(text[:400])
            if len(log) > 120:
                del log[:-120]
        self._mutate(job_id, update)

    def _start_job(self, kind, title, params, runner):
        with self._jobs_lock:
            if self._active_job_id is not None:
                raise MowerError(409, 'mower_job_running', id=self._active_job_id)
            job = {
                'id': uuid.uuid4().hex[:12], 'kind': kind, 'title': str(title), 'state': 'running',
                'started_at': time.time(), 'finished_at': None, 'params': params,
                'progress': {'done': 0, 'total': 1, 'phase': 'starting'}, 'runs': [],
                'summary': {}, 'error': None, 'log': [], 'files': [],
            }
            self._jobs.insert(0, job)
            self._active_job_id = job['id']
            self._job_cancel = threading.Event()
            job_id = job['id']

        def target():
            final_state = 'succeeded'
            error = None
            try:
                runner(job_id)
            except JobCancelled:
                final_state = 'canceled'
            except JobFailed as exc:
                final_state = 'failed'
                error = str(exc)
            except MowerError as exc:
                final_state = 'failed'
                error = exc.params.get('reason') or exc.code
            except MowerRosError as exc:
                final_state = 'failed'
                error = exc.params.get('reason') or exc.code
            except Exception as exc:      # 意外错误不能把活动任务标记留在 running
                final_state = 'failed'
                error = f'{type(exc).__name__}: {exc}'
            if self._job_cancel.is_set() and final_state == 'failed':
                final_state = 'canceled'
            def finish(job):
                job['state'] = final_state
                job['finished_at'] = time.time()
                if error and not job.get('error'):
                    job['error'] = error
                job.setdefault('summary', {})['wall_duration'] = round(
                    job['finished_at'] - job['started_at'], 2)
                if job['progress'].get('phase') == 'starting':
                    job['progress']['phase'] = final_state
            self._mutate(job_id, finish)
            self._save_jobs()
            with self._jobs_lock:
                if self._active_job_id == job_id:
                    self._active_job_id = None
                if self._job_proc is not None:
                    self._job_proc = None
            self._job_thread = None

        thread = threading.Thread(target=target, name=f'mower-job-{job_id}', daemon=True)
        with self._jobs_lock:
            self._job_thread = thread
        self._save_jobs()
        thread.start()
        with self._jobs_lock:
            return self._job_public(job)

    def cancel_job(self, job_id):
        with self._jobs_lock:
            job = self._find_job(job_id)
            if job is None:
                raise MowerError(404, 'mower_job_not_found', id=str(job_id))
            if job_id != self._active_job_id:
                raise MowerError(409, 'mower_job_not_running', id=str(job_id))
            self._job_cancel.set()
            proc = self._job_proc
            thread = self._job_thread
        if proc is not None and proc.poll() is None:
            _kill_process_group(proc, wait_sigint=2.0)
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=6.0)
        return self.get_job(job_id)

    # ---------------- 子进程执行一个场景 ----------------

    def _scenario_hard_timeout(self, scenario_meta):
        declared = float(scenario_meta.get('timeout_sec', 120.0))
        return min(self.scenario_timeout, max(30.0, declared + 45.0))

    def _execute_scenario(self, job_id, scenario_path, out_dir, meta=None):
        scenario_path = Path(scenario_path)
        item = meta or self._load_scenario_yaml(scenario_path) or {}
        scenario_id = str(item.get('id') or scenario_path.stem)
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        for suffix in ('.json', '.md', '.xml'):
            stale = out_dir / f'{scenario_id}{suffix}'
            if stale.exists():
                stale.unlink()
        env = dict(os.environ, ROS_DOMAIN_ID=str(self.domain_id), RCUTILS_COLORIZED_OUTPUT='0')
        cmd = ['ros2', 'run', 'mower_tests', 'scenario_runner',
               '--scenario', str(scenario_path), '--output', str(out_dir)]
        cwd = self.workspace if os.path.isdir(self.workspace) else '/tmp'
        try:
            proc = subprocess.Popen(
                cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1, start_new_session=True)
        except OSError as exc:
            return {
                'scenario_id': scenario_id, 'name': scenario_path.name, 'passed': False,
                'final_state': None, 'coverage_ratio': 0.0, 'duration_sec': 0.0,
                'contact_count': 0, 'message': f'无法启动场景进程：{exc}', 'exit_code': None,
                'error': f'无法启动场景进程：{exc}', 'files': {},
            }
        self._job_proc = proc
        lines = deque(maxlen=30)
        output = queue.Queue()

        def reader():
            try:
                for line in proc.stdout:
                    output.put(line.rstrip('\n'))
            except Exception:
                pass
            finally:
                output.put(None)

        threading.Thread(target=reader, daemon=True).start()
        started = time.monotonic()
        hard_timeout = self._scenario_hard_timeout(item)
        timed_out = False
        canceled = False
        stream_done = False
        while True:
            try:
                line = output.get(timeout=0.15)
            except queue.Empty:
                line = ''
            else:
                if line is None:
                    stream_done = True
                elif line.strip():
                    lines.append(line)
                    self._append_log(job_id, f'[{scenario_id}] {line}')
            if self._job_cancel.is_set():
                canceled = True
                _kill_process_group(proc, wait_sigint=2.0)
                break
            if time.monotonic() - started > hard_timeout:
                timed_out = True
                _kill_process_group(proc, wait_sigint=1.0)
                break
            if proc.poll() is not None and stream_done:
                break
            if proc.poll() is not None and output.empty():
                # 进程已退出，给读取线程一点时间收尾
                time.sleep(0.05)
                if output.empty():
                    break
        try:
            proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            _kill_process_group(proc, wait_sigint=1.0)
        self._job_proc = None
        if canceled:
            raise JobCancelled()
        result_path = out_dir / f'{scenario_id}.json'
        run = {
            'scenario_id': scenario_id, 'name': scenario_path.name, 'passed': False,
            'final_state': None, 'coverage_ratio': 0.0, 'duration_sec': 0.0,
            'traveled_distance': 0.0, 'contact_count': 0, 'return_count': 0,
            'replan_count': 0, 'recovery_count': 0, 'obstacle_stop_count': 0,
            'message': '', 'exit_code': proc.returncode, 'files': {}, 'error': None,
            'stdout_tail': list(lines)[-6:], 'wall_sec': round(time.monotonic() - started, 2),
        }
        if result_path.is_file():
            try:
                data = json.loads(result_path.read_text(encoding='utf-8'))
                run.update({
                    'passed': bool(data.get('passed')),
                    'final_state': data.get('final_state'),
                    'coverage_ratio': float(data.get('coverage_ratio', 0.0)),
                    'duration_sec': float(data.get('duration_sec', 0.0)),
                    'traveled_distance': float(data.get('traveled_distance', 0.0)),
                    'contact_count': int(data.get('contact_count', 0)),
                    'return_count': int(data.get('return_count', 0)),
                    'replan_count': int(data.get('replan_count', 0)),
                    'recovery_count': int(data.get('recovery_count', 0)),
                    'obstacle_stop_count': int(data.get('obstacle_stop_count', 0)),
                    'message': str(data.get('message', '')),
                    'mission_states': data.get('mission_states', []),
                    'voice_events': data.get('voice_events', []),
                    'missing_voice_events': data.get('missing_voice_events', []),
                    'missing_mission_states': data.get('missing_mission_states', []),
                    'result': data,
                    'files': {
                        suffix: str(out_dir / f'{scenario_id}.{suffix}')
                        for suffix in ('json', 'md', 'xml')
                        if (out_dir / f'{scenario_id}.{suffix}').is_file()
                    },
                })
                if not run['passed'] and not run['message']:
                    run['message'] = ('期望结果未满足：' + json.dumps(data.get('missing_mission_states') or [],
                                                                 ensure_ascii=False))
            except (OSError, ValueError) as exc:
                run['error'] = f'场景证据解析失败：{exc}'
        else:
            tail = ' | '.join(line for line in list(lines)[-3:] if line.strip())
            if timed_out:
                run['error'] = f'场景执行超时（{hard_timeout:.0f} s）'
            elif "Package 'mower_tests' not found" in tail:
                run['error'] = '未找到 mower_tests：请确认割草工作空间已构建并在环境变量中加载 (install/setup.bash)'
            else:
                run['error'] = f'场景进程退出（code={proc.returncode}）：{tail[:400] or "无输出"}'
            run['message'] = run['error']
        return _finite(run)

    # ---------------- 场景 / 异常任务 ----------------

    def _job_context(self, job_id, progress=None, phase=None):
        def update(job):
            if progress is not None:
                job['progress']['done'] = progress
            if phase is not None:
                job['progress']['phase'] = phase
        self._mutate(job_id, update)

    def start_scenario_job(self, scenario_id, kind='scenario'):
        self.require_running()
        scenario = self.find_scenario(scenario_id)
        path = Path(scenario['file'])

        def runner(job_id):
            out_dir = self.results_dir / f'{kind}_{job_id}'
            self._job_context(job_id, 0, scenario['id'])
            run = self._execute_scenario(job_id, path, out_dir, meta=self._load_scenario_yaml(path))
            def update(job):
                job['runs'] = [run]
                job['progress'].update(done=1, total=1, phase='finished')
                job['summary'] = {
                    'scenario_id': run['scenario_id'], 'passed': run['passed'],
                    'final_state': run.get('final_state'), 'coverage_ratio': run.get('coverage_ratio'),
                    'duration_sec': run.get('duration_sec'), 'contact_count': run.get('contact_count'),
                    'message': run.get('message'), 'files': run.get('files') or {},
                }
                if not run['passed']:
                    job['error'] = run.get('error') or run.get('message') or 'scenario failed'
            self._mutate(job_id, update)
            if not run['passed']:
                raise JobFailed(run.get('error') or run.get('message') or 'scenario failed')

        return self._start_job(kind, scenario['id'], {'scenario_id': scenario['id']}, runner)

    # ---------------- 可靠性测试 ----------------

    def start_reliability(self, body):
        self.require_running()
        body = body if isinstance(body, dict) else {}
        scenario_ids = body.get('scenarios')
        if not isinstance(scenario_ids, list) or not scenario_ids or len(scenario_ids) > 20:
            raise MowerError(400, 'mower_invalid_field', field='scenarios')
        selected = [self.find_scenario(str(sid)) for sid in scenario_ids]
        repeat = _clamp_int(body.get('repeat', 3), 'repeat', 1, 50)
        stop_on_failure = _bool(body.get('stop_on_failure'), False)
        settle = _finite_float(body.get('settle_sec', 1.0), 'settle_sec', 0.0, 10.0)
        total = len(selected) * repeat
        params = {'scenarios': [s['id'] for s in selected], 'repeat': repeat,
                  'stop_on_failure': stop_on_failure, 'settle_sec': settle}

        def runner(job_id):
            runs = []
            durations = []
            per = {}
            streak = 0
            longest = 0
            index = 0
            stopped_early = False
            for round_index in range(repeat):
                for scenario in selected:
                    if self._job_cancel.is_set():
                        raise JobCancelled()
                    index += 1
                    self._job_context(job_id, index - 1, f"{scenario['id']} #{round_index + 1}")
                    run_dir = self.results_dir / f'rel_{job_id}' / f'{index:03d}_{scenario["id"]}'
                    run = self._execute_scenario(job_id, Path(scenario['file']), run_dir,
                                                meta=self._load_scenario_yaml(Path(scenario['file'])))
                    run['index'] = index
                    run['round'] = round_index + 1
                    runs.append(run)
                    duration = float(run.get('duration_sec') or 0.0)
                    durations.append(duration)
                    bucket = per.setdefault(scenario['id'], {'runs': 0, 'passed': 0, 'durations': []})
                    bucket['runs'] += 1
                    bucket['passed'] += 1 if run['passed'] else 0
                    bucket['durations'].append(duration)
                    if run['passed']:
                        streak = 0
                    else:
                        streak += 1
                        longest = max(longest, streak)
                    self._mutate(job_id, lambda job, r=run: job['runs'].append(r))
                    if not run['passed'] and stop_on_failure:
                        stopped_early = True
                        break
                    if settle > 0 and self._job_cancel.wait(settle):
                        raise JobCancelled()
                if stopped_early:
                    break
            passed = sum(1 for r in runs if r['passed'])
            failed = len(runs) - passed
            ordered = sorted(durations)
            per_summary = {}
            for sid, bucket in per.items():
                per_summary[sid] = {
                    'runs': bucket['runs'], 'passed': bucket['passed'],
                    'failed': bucket['runs'] - bucket['passed'],
                    'pass_rate': round(bucket['passed'] / bucket['runs'], 4) if bucket['runs'] else 0.0,
                    'mean_duration': round(sum(bucket['durations']) / len(bucket['durations']), 2)
                    if bucket['durations'] else 0.0,
                }
            summary = {
                'planned': total, 'total': len(runs), 'passed': passed, 'failed': failed,
                'pass_rate': round(passed / len(runs), 4) if runs else 0.0,
                'mean_duration': round(sum(durations) / len(durations), 2) if durations else 0.0,
                'p95_duration': ordered[min(len(ordered) - 1, int(math.ceil(0.95 * len(ordered)) - 1))]
                if ordered else 0.0,
                'min_duration': ordered[0] if ordered else 0.0,
                'max_duration': ordered[-1] if ordered else 0.0,
                'longest_failure_streak': longest,
                'stopped_early': stopped_early,
                'per_scenario': per_summary,
                'failures': [
                    {'index': r['index'], 'scenario_id': r['scenario_id'],
                     'message': r.get('error') or r.get('message') or 'failed'}
                    for r in runs if not r['passed']
                ],
            }
            report_path = self.runs_dir / f'reliability_{job_id}.json'
            try:
                self.runs_dir.mkdir(parents=True, exist_ok=True)
                report_path.write_text(json.dumps(_finite({'summary': summary, 'runs': runs}),
                                                  ensure_ascii=False, indent=1), encoding='utf-8')
            except OSError:
                pass
            def update(job):
                job['summary'] = summary
                job['progress'].update(done=len(runs), total=total, phase='finished')
                job['files'] = [str(report_path)] if report_path.is_file() else []
                if failed:
                    job['error'] = f'{failed}/{len(runs)} 次运行未通过'
            self._mutate(job_id, update)
            if failed:
                raise JobFailed(f'{failed}/{len(runs)} 次运行未通过')

        title = f"{len(selected)} 个场景 × {repeat} 次"
        return self._start_job('reliability', title, params, runner)

    # ---------------- 压力测试 ----------------

    def start_stress(self, body):
        self.require_running()
        body = body if isinstance(body, dict) else {}
        kind = str(body.get('kind') or 'obstacle_storm').strip().lower()
        if kind not in STRESS_KINDS:
            raise MowerError(400, 'mower_invalid_request', reason='stress kind')
        if kind == 'obstacle_storm':
            params = {
                'kind': kind,
                'count': _clamp_int(body.get('count', 12), 'count', 1, 32),
                'move_rounds': _clamp_int(body.get('move_rounds', 2), 'move_rounds', 0, 10),
                'interval_sec': _finite_float(body.get('interval_sec', 0.05), 'interval_sec', 0.0, 2.0),
            }
        elif kind == 'sensor_storm':
            params = {
                'kind': kind,
                'cycles': _clamp_int(body.get('cycles', 5), 'cycles', 1, 100),
                'interval_sec': _finite_float(body.get('interval_sec', 0.1), 'interval_sec', 0.0, 2.0),
            }
        elif kind == 'mission_cycle':
            params = {
                'kind': kind,
                'cycles': _clamp_int(body.get('cycles', 3), 'cycles', 1, 20),
                'hold_sec': _finite_float(body.get('hold_sec', 1.5), 'hold_sec', 0.0, 10.0),
                'cancel_wait_sec': _finite_float(body.get('cancel_wait_sec', 5.0), 'cancel_wait_sec', 0.0, 15.0),
            }
        else:
            params = {
                'kind': kind,
                'rounds': _clamp_int(body.get('rounds', 3), 'rounds', 1, 10),
                'obstacles': _clamp_int(body.get('obstacles', 8), 'obstacles', 1, 24),
                'sensor_cycles': _clamp_int(body.get('sensor_cycles', 2), 'sensor_cycles', 1, 10),
                'interval_sec': _finite_float(body.get('interval_sec', 0.05), 'interval_sec', 0.0, 2.0),
            }
        titles = {
            'obstacle_storm': '动态障碍风暴', 'sensor_storm': '传感器断流风暴',
            'mission_cycle': '任务启动/取消循环', 'mixed': '混合压力',
        }

        def runner(job_id):
            sampler = ResourceSampler()
            sampler.start()
            try:
                if kind == 'obstacle_storm':
                    summary = self._stress_obstacles(job_id, params)
                elif kind == 'sensor_storm':
                    summary = self._stress_sensors(job_id, params)
                elif kind == 'mission_cycle':
                    summary = self._stress_mission_cycle(job_id, params)
                else:
                    summary = self._stress_mixed(job_id, params)
            finally:
                sampler.stop()
            summary['resources'] = sampler.summary()
            summary['kind'] = kind
            def update(job):
                job['summary'] = summary
                job['progress'].update(phase='finished')
                if summary.get('failed', 0):
                    job['error'] = f"{summary['failed']} 个步骤失败"
            self._mutate(job_id, update)
            if summary.get('failed', 0):
                raise JobFailed(f"{summary['failed']} 个步骤失败")

        return self._start_job('stress', titles[kind], params, runner)

    def _stress_call(self, bridge_method, *args, **kwargs):
        """执行一次压力步骤并返回 (ok, latency_ms, message)。"""
        started = time.monotonic()
        try:
            result = bridge_method(*args, **kwargs)
            ok = True if not isinstance(result, dict) else bool(result.get('success', True))
            message = str(result.get('message', '')) if isinstance(result, dict) else ''
            latency = (time.monotonic() - started) * 1000.0
            return ok, latency, message
        except MowerRosError as exc:
            return False, (time.monotonic() - started) * 1000.0, exc.params.get('reason') or exc.code
        except Exception as exc:
            return False, (time.monotonic() - started) * 1000.0, str(exc)

    @staticmethod
    def _obstacle_position(index, count):
        columns = max(1, int(math.ceil(math.sqrt(count))))
        rows = max(1, int(math.ceil(count / float(columns))))
        column = index % columns
        row = (index // columns) % rows
        x = -2.8 + (5.6 * (column + 0.5) / columns)
        y = -2.0 + (4.0 * (row + 0.5) / rows)
        return round(x, 3), round(y, 3)

    def _stress_obstacles(self, job_id, params):
        bridge = self.ensure_bridge()
        count = params['count']
        steps = 0
        succeeded = 0
        failed = 0
        latencies = []
        errors = []

        def record(ok, latency, message):
            nonlocal steps, succeeded, failed
            steps += 1
            latencies.append(latency)
            if ok:
                succeeded += 1
            else:
                failed += 1
                if len(errors) < 8:
                    errors.append(message)

        self._job_context(job_id, 0, 'reset')
        ok, latency, message = self._stress_call(bridge.reset_obstacles)
        record(ok, latency, message)
        # 1) 批量创建动态障碍，验证最大容量（默认 32）
        for index in range(count):
            if self._job_cancel.is_set():
                raise JobCancelled()
            x, y = self._obstacle_position(index, count)
            request = {'command': 'spawn', 'obstacle_id': f'stress_{index}', 'x': x, 'y': y,
                       'radius': 0.12 + 0.004 * (index % 5), 'velocity_x': 0.0, 'velocity_y': 0.0}
            ok, latency, message = self._stress_call(bridge.manage_obstacle, request)
            record(ok, latency, message)
            self._job_context(job_id, steps, f'spawn {index + 1}/{count}')
            if params['interval_sec'] > 0 and self._job_cancel.wait(params['interval_sec']):
                raise JobCancelled()
        # 2) 移动障碍
        for round_index in range(params['move_rounds']):
            for index in range(count):
                if self._job_cancel.is_set():
                    raise JobCancelled()
                x, y = self._obstacle_position(index, count)
                request = {'command': 'move', 'obstacle_id': f'stress_{index}',
                           'x': round(x + 0.2 * math.cos(round_index + index), 3),
                           'y': round(y + 0.2 * math.sin(round_index + index), 3),
                           'radius': 0.2, 'velocity_x': 0.1 * math.cos(index), 'velocity_y': 0.1 * math.sin(index)}
                ok, latency, message = self._stress_call(bridge.manage_obstacle, request)
                record(ok, latency, message)
                self._job_context(job_id, steps, f'move {round_index + 1}/{params["move_rounds"]} #{index + 1}')
                if params['interval_sec'] > 0 and self._job_cancel.wait(params['interval_sec']):
                    raise JobCancelled()
        if self._job_cancel.wait(0.4):
            raise JobCancelled()
        reported = list(bridge.snapshot().get('obstacles') or [])
        active_reported = sum(1 for item in reported if item.get('active'))
        # 3) 容量上限检查：超过 32 个应被拒绝
        overflow_rejected = None
        if count >= 32:
            request = {'command': 'spawn', 'obstacle_id': 'stress_overflow', 'x': 0.0, 'y': 0.0,
                       'radius': 0.2, 'velocity_x': 0.0, 'velocity_y': 0.0}
            ok, _latency, message = self._stress_call(bridge.manage_obstacle, request)
            overflow_rejected = (not ok)
        # 4) 删除并重置
        for index in range(count):
            if self._job_cancel.is_set():
                raise JobCancelled()
            ok, latency, message = self._stress_call(
                bridge.manage_obstacle, {'command': 'remove', 'obstacle_id': f'stress_{index}'})
            record(ok, latency, message)
        ok, latency, message = self._stress_call(bridge.reset_obstacles)
        record(ok, latency, message)
        return {
            'steps': steps, 'succeeded': succeeded, 'failed': failed,
            'success_rate': round(succeeded / steps, 4) if steps else 0.0,
            'latency_ms': latency_stats(latencies), 'errors': errors,
            'obstacles_spawned': count, 'obstacles_reported_active': active_reported,
            'overflow_rejected': overflow_rejected,
        }

    def _stress_sensors(self, job_id, params):
        bridge = self.ensure_bridge()
        cycles = params['cycles']
        steps = 0
        succeeded = 0
        failed = 0
        latencies = []
        errors = []
        skipped = []
        hardware = bridge.snapshot().get('hardware') or {}
        # 注意：不切换确定性近障（set_obstacle）：它开启后默认位置就在充电桩附近，
        # 压测结束时若被留在开启状态会让后续任务被误挡。
        sensors = ['lidar', 'ultrasonic', 'camera']
        if hardware.get('rtk_enabled'):
            sensors.append('rtk')
        else:
            skipped.append('rtk')
        total_estimate = cycles * len(sensors) * 2
        for cycle in range(cycles):
            for sensor in sensors:
                for enabled in (False, True):
                    if self._job_cancel.is_set():
                        raise JobCancelled()
                    started = time.monotonic()
                    try:
                        result = bridge.set_sensor(sensor, enabled)
                        ok = bool(result.get('success', True))
                        message = result.get('message', '')
                    except MowerRosError as exc:
                        ok = False
                        message = exc.params.get('reason') or exc.code
                    latency = (time.monotonic() - started) * 1000.0
                    steps += 1
                    latencies.append(latency)
                    if ok:
                        succeeded += 1
                    else:
                        failed += 1
                        if len(errors) < 8:
                            errors.append(f'{sensor}: {message}')
                    self._job_context(job_id, min(steps, total_estimate), f'cycle {cycle + 1}/{cycles} {sensor}')
                    if params['interval_sec'] > 0 and self._job_cancel.wait(params['interval_sec']):
                        raise JobCancelled()
        # 收尾：把所有传感器恢复为开启状态
        restore_failed = []
        for sensor in sensors:
            try:
                result = bridge.set_sensor(sensor, True)
                if not result.get('success', True):
                    restore_failed.append(sensor)
            except MowerRosError:
                restore_failed.append(sensor)
        return {
            'steps': steps, 'succeeded': succeeded, 'failed': failed,
            'success_rate': round(succeeded / steps, 4) if steps else 0.0,
            'latency_ms': latency_stats(latencies), 'errors': errors, 'skipped': skipped,
            'restore_failed': restore_failed, 'sensors': sensors,
        }

    def _wait_mission_state(self, bridge, predicate, timeout, cancel_event=None):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            snapshot = bridge.snapshot()
            mission = snapshot.get('mission') or {}
            console = snapshot.get('console_mission') or {}
            if predicate(mission, console, snapshot):
                return snapshot
            if cancel_event is not None and cancel_event.is_set():
                return snapshot
            time.sleep(0.15)
        return bridge.snapshot()

    def _stress_mission_cycle(self, job_id, params):
        bridge = self.ensure_bridge()
        cycles = params['cycles']
        runs = []
        latencies = []
        failed = 0
        # 未运行的常驻状态（若之前有任务在跑，先取消）
        if bridge.console_mission_active():
            try:
                bridge.cancel_mission(wait=True, timeout=4.0)
            except MowerRosError:
                pass
        bridge.reset_console_mission()
        for cycle in range(cycles):
            if self._job_cancel.is_set():
                raise JobCancelled()
            self._job_context(job_id, cycle, f'cycle {cycle + 1}/{cycles}: reset')
            bridge.reset_simulation()
            bridge.reset_safety()
            try:
                bridge.set_battery(1.0)
            except MowerRosError:
                pass
            time.sleep(0.3)
            started = time.monotonic()
            try:
                bridge.start_mission({
                    'lawn_id': 'simple_lawn_v1', 'target_coverage_ratio': 0.98,
                    'cutting_width': 0.42, 'overlap_ratio': 0.10, 'sweep_angle': 0.0,
                    'include_edge_pass': False, 'enable_recharge': False,
                })
                start_latency = (time.monotonic() - started) * 1000.0
                latencies.append(start_latency)
                snapshot = self._wait_mission_state(
                    bridge, lambda m, c, s: str(m.get('state') or '') in ACTIVE_MISSION_STATES
                    or (c.get('feedback') or {}).get('state') in ACTIVE_MISSION_STATES,
                    timeout=10.0, cancel_event=self._job_cancel)
                if self._job_cancel.is_set():
                    try:
                        bridge.cancel_mission(wait=True, timeout=5.0)
                    except MowerRosError:
                        pass
                    raise JobCancelled()
                reached_active = str((snapshot.get('mission') or {}).get('state') or '') in ACTIVE_MISSION_STATES
                if not reached_active:
                    failed += 1
                    runs.append({'cycle': cycle + 1, 'passed': False, 'start_ms': round(start_latency, 2),
                                 'message': '任务未进入执行状态'})
                    bridge.reset_console_mission()
                    continue
                if params['hold_sec'] > 0 and self._job_cancel.wait(params['hold_sec']):
                    try:
                        bridge.cancel_mission(wait=True, timeout=5.0)
                    except MowerRosError:
                        pass
                    raise JobCancelled()
                cancel_started = time.monotonic()
                cancel_result = bridge.cancel_mission(wait=True, timeout=max(1.0, params['cancel_wait_sec']))
                cancel_latency = (time.monotonic() - cancel_started) * 1000.0
                latencies.append(cancel_latency)
                snapshot = bridge.snapshot()
                console = snapshot.get('console_mission') or {}
                result = console.get('result') or {}
                final_state = str(result.get('final_state') or (snapshot.get('mission') or {}).get('state') or '')
                passed = bool(cancel_result.get('finished')) and (
                    final_state == 'CANCELED' or str((snapshot.get('mission') or {}).get('state') or '') == 'CANCELED'
                    or final_state in ('', 'IDLE'))
                if not passed:
                    failed += 1
                runs.append({
                    'cycle': cycle + 1, 'passed': passed, 'start_ms': round(start_latency, 2),
                    'cancel_ms': round(cancel_latency, 2), 'final_state': final_state,
                    'message': 'OK' if passed else f'取消未在预期时间内完成（state={final_state}）',
                })
            except MowerRosError as exc:
                failed += 1
                runs.append({'cycle': cycle + 1, 'passed': False,
                             'message': exc.params.get('reason') or exc.code})
            # 等待上一个任务彻底退出
            self._wait_mission_state(
                bridge, lambda m, c, s: str(m.get('state') or 'NOT_ACTIVE') not in ACTIVE_MISSION_STATES
                and not (c.get('state') not in ('finished', None) and c.get('result') is None),
                timeout=8.0, cancel_event=self._job_cancel)
            bridge.reset_console_mission()
        steps = len(runs)
        summary = {
            'steps': steps, 'succeeded': steps - failed, 'failed': failed,
            'success_rate': round((steps - failed) / steps, 4) if steps else 0.0,
            'latency_ms': latency_stats(latencies), 'runs': runs,
        }
        self._mutate(job_id, lambda job: job.update(runs=[{'scenario_id': f'cycle_{r["cycle"]}',
                                                            'passed': r['passed'], 'message': r.get('message', ''),
                                                            'duration_sec': 0.0} for r in runs]))
        return summary

    def _stress_mixed(self, job_id, params):
        bridge = self.ensure_bridge()
        steps = 0
        succeeded = 0
        failed = 0
        latencies = []
        errors = []
        snapshots = []
        rounds = params['rounds']
        obstacles = params['obstacles']
        for round_index in range(rounds):
            if self._job_cancel.is_set():
                raise JobCancelled()
            # 障碍风暴片段
            for index in range(obstacles):
                if self._job_cancel.is_set():
                    raise JobCancelled()
                x, y = self._obstacle_position(index, obstacles)
                request = {'command': 'spawn', 'obstacle_id': f'mix_{round_index}_{index}',
                           'x': round(x + 0.1 * round_index, 3), 'y': y, 'radius': 0.15,
                           'velocity_x': 0.05, 'velocity_y': 0.0}
                ok, latency, message = self._stress_call(bridge.manage_obstacle, request)
                steps += 1
                latencies.append(latency)
                if ok:
                    succeeded += 1
                else:
                    failed += 1
                    if len(errors) < 8:
                        errors.append(message)
            # 传感器风暴片段
            hardware = bridge.snapshot().get('hardware') or {}
            sensors = ['lidar', 'ultrasonic', 'camera']
            if hardware.get('rtk_enabled'):
                sensors.append('rtk')
            for cycle in range(params['sensor_cycles']):
                for sensor in sensors:
                    for enabled in (False, True):
                        if self._job_cancel.is_set():
                            raise JobCancelled()
                        ok, latency, message = self._stress_call(bridge.set_sensor, sensor, enabled)
                        steps += 1
                        latencies.append(latency)
                        if ok:
                            succeeded += 1
                        else:
                            failed += 1
                            if len(errors) < 8:
                                errors.append(message)
                        if params['interval_sec'] > 0 and self._job_cancel.wait(params['interval_sec']):
                            raise JobCancelled()
            for sensor in sensors:
                self._stress_call(bridge.set_sensor, sensor, True)
            snapshot = bridge.snapshot()
            snapshots.append({
                'round': round_index + 1, 'nodes': len(snapshot.get('nodes') or []),
                'rates': snapshot.get('rates') or {},
                'obstacles_active': sum(1 for o in snapshot.get('obstacles') or [] if o.get('active')),
                'ages': snapshot.get('ages') or {},
            })
            self._stress_call(bridge.reset_obstacles)
            self._job_context(job_id, round_index + 1, f'round {round_index + 1}/{rounds}')
        return {
            'steps': steps, 'succeeded': succeeded, 'failed': failed,
            'success_rate': round(succeeded / steps, 4) if steps else 0.0,
            'latency_ms': latency_stats(latencies), 'errors': errors, 'rounds': snapshots,
        }

    # ---------------- 性能测试 ----------------

    def start_performance(self, body):
        self.require_running()
        body = body if isinstance(body, dict) else {}
        goal = self.mission_goal({**body, 'enable_recharge': _bool(body.get('enable_recharge'), False)})
        timeout_sec = _finite_float(body.get('timeout_sec', 300.0), 'timeout_sec', 30.0, 1800.0)
        label = str(body.get('name') or '').strip()[:60]
        params = {**goal, 'timeout_sec': timeout_sec, 'name': label}

        def runner(job_id):
            bridge = self.ensure_bridge()
            sampler = ResourceSampler()
            sampler.start()
            try:
                self._job_context(job_id, 0, 'reset')
                bridge.reset_console_mission()
                bridge.reset_simulation()
                try:
                    bridge.reset_safety()
                except MowerRosError:
                    pass
                bridge.set_battery(1.0)
                time.sleep(0.4)
                # 让上一次任务的仿真指标时间戳过期，便于判断新指标是否到达
                time.sleep(0.2)
                bridge.start_mission(goal)
                started = time.monotonic()
                deadline = started + timeout_sec
                result = None
                while time.monotonic() < deadline:
                    if self._job_cancel.is_set():
                        try:
                            bridge.cancel_mission(wait=True, timeout=5.0)
                        except MowerRosError:
                            pass
                        raise JobCancelled()
                    snapshot = bridge.snapshot()
                    console = snapshot.get('console_mission') or {}
                    result = console.get('result')
                    mission = snapshot.get('mission') or {}
                    elapsed = time.monotonic() - started
                    ratio = float(mission.get('coverage_ratio') or 0.0)
                    self._job_context(job_id, int(min(99.0, 100.0 * ratio / max(goal['target_coverage_ratio'], 0.01))),
                                      f"{mission.get('state') or console.get('state') or 'running'} "
                                      f"{ratio * 100:.1f}% / {goal['target_coverage_ratio'] * 100:.0f}%")
                    if result is not None:
                        break
                    time.sleep(0.25)
                if result is None:
                    raise JobFailed(f'任务未在 {timeout_sec:.0f} s 内结束')
                # 等待 mower_metrics 发布本次任务指标
                metrics = None
                for _ in range(12):
                    snapshot = bridge.snapshot()
                    age = (snapshot.get('ages') or {}).get('metrics', 999.0)
                    candidate = snapshot.get('metrics') or {}
                    if age < 3.0 and candidate.get('final_state'):
                        metrics = candidate
                        break
                    time.sleep(0.25)
                snapshot = bridge.snapshot()
                coverage = snapshot.get('coverage') or {}
                duration = float(result.get('duration_sec') or 0.0)
                distance = float(result.get('traveled_distance') or 0.0)
                covered_area = float(coverage.get('covered_area') or 0.0)
                kpi = {
                    'name': label or goal['lawn_id'],
                    'goal': goal,
                    'success': bool(result.get('success')),
                    'final_state': result.get('final_state'),
                    'duration_sec': round(duration, 2),
                    'traveled_distance': round(distance, 2),
                    'coverage_ratio': round(float(result.get('final_coverage_ratio') or 0.0), 4),
                    'missed_ratio': round(float((metrics or {}).get('missed_ratio', 0.0)), 4),
                    'repeated_coverage_ratio': round(float((metrics or {}).get('repeated_coverage_ratio', 0.0)), 4),
                    'energy_consumed': round(float((metrics or {}).get('energy_consumed', 0.0)), 4),
                    'blade_work_time': round(float((metrics or {}).get('blade_work_time', 0.0)), 2),
                    'initial_battery': float((metrics or {}).get('initial_battery', 1.0)),
                    'final_battery': round(float(result.get('final_battery', 0.0)
                                                if 'final_battery' in result
                                                else (metrics or {}).get('final_battery', 0.0)), 4),
                    'return_count': int(result.get('return_count') or 0),
                    'replan_count': int(result.get('replan_count') or 0),
                    'recovery_count': int(result.get('recovery_count') or 0),
                    'obstacle_stop_count': int(result.get('obstacle_stop_count') or 0),
                    'skipped_segment_count': int(result.get('skipped_segment_count') or 0),
                    'blocked_duration': round(float(result.get('blocked_duration') or 0.0), 2),
                    'avg_speed_mps': round(distance / duration, 3) if duration > 0 else 0.0,
                    'area_rate_mps': round(covered_area / duration, 4) if duration > 0 else 0.0,
                    'covered_area_m2': round(covered_area, 3),
                    'metrics_received': metrics is not None,
                    'metrics': metrics,
                    'rates': snapshot.get('rates') or {},
                    'report_json': result.get('json_report_path'),
                    'report_markdown': result.get('markdown_report_path'),
                    'message': result.get('message'),
                }
            finally:
                sampler.stop()
            kpi['resources'] = sampler.summary()
            report_path = self.runs_dir / f'performance_{job_id}.json'
            try:
                self.runs_dir.mkdir(parents=True, exist_ok=True)
                report_path.write_text(json.dumps(_finite(kpi), ensure_ascii=False, indent=1),
                                       encoding='utf-8')
            except OSError:
                pass
            def update(job):
                job['summary'] = kpi
                job['progress'].update(done=1, total=1, phase='finished')
                job['runs'] = [{'scenario_id': kpi['name'], 'passed': kpi['success'],
                                'final_state': kpi['final_state'], 'coverage_ratio': kpi['coverage_ratio'],
                                'duration_sec': kpi['duration_sec'], 'contact_count': 0,
                                'message': kpi['message'], 'files': {'json': str(report_path)}
                                if report_path.is_file() else {}}]
                job['files'] = [str(report_path)] if report_path.is_file() else []
                if not kpi['success']:
                    job['error'] = f"任务未成功完成（{kpi['final_state']}）"
            self._mutate(job_id, update)
            if not kpi['success']:
                raise JobFailed(f"任务未成功完成（{kpi['final_state']}）")

        return self._start_job('performance', label or '割草性能测试', params, runner)

    # ---------------- 异常场景仿真 ----------------

    def start_abnormal(self, body):
        self.require_running()
        body = body if isinstance(body, dict) else {}
        if body.get('scenario_id'):
            scenario = self.find_scenario(str(body['scenario_id']))
            if not scenario.get('abnormal'):
                raise MowerError(400, 'mower_abnormal_invalid', reason='not an abnormal scenario')
            return self.start_scenario_job(scenario['id'], kind='abnormal')
        custom = body.get('custom')
        if not isinstance(custom, dict):
            raise MowerError(400, 'mower_abnormal_invalid', reason='missing custom')
        spec = self._build_custom_abnormal(custom)

        def runner(job_id):
            folder = self.reports_dir / 'abnormal'
            folder.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime('%Y%m%d_%H%M%S')
            path = folder / f'{spec["id"]}_{stamp}.yaml'
            path.write_text(yaml.safe_dump({'scenario': spec['scenario']}, allow_unicode=True,
                                           sort_keys=False), encoding='utf-8')
            run = self._execute_scenario(job_id, path, self.results_dir / f'abnormal_{job_id}',
                                         meta=spec['scenario'])
            run['custom'] = True
            run['generated_file'] = str(path)
            def update(job):
                job['runs'] = [run]
                job['progress'].update(done=1, total=1, phase='finished')
                job['summary'] = {
                    'scenario_id': run['scenario_id'], 'passed': run['passed'],
                    'final_state': run.get('final_state'), 'coverage_ratio': run.get('coverage_ratio'),
                    'duration_sec': run.get('duration_sec'), 'contact_count': run.get('contact_count'),
                    'message': run.get('message'), 'files': {**(run.get('files') or {}), 'yaml': str(path)},
                }
                if not run['passed']:
                    job['error'] = run.get('error') or run.get('message') or 'scenario failed'
            self._mutate(job_id, update)
            if not run['passed']:
                raise JobFailed(run.get('error') or run.get('message') or 'scenario failed')

        return self._start_job('abnormal', spec['id'], {'custom': spec['public']}, runner)

    def _build_custom_abnormal(self, custom):
        name = str(custom.get('name') or '').strip()
        if not NAME_RE.match(name):
            raise MowerError(400, 'mower_invalid_field', field='name')
        fault_type = str(custom.get('fault_type') or '').strip().lower()
        if fault_type not in FAULT_TYPES:
            raise MowerError(400, 'mower_abnormal_invalid', reason='fault_type')
        raw = custom.get('params') if isinstance(custom.get('params'), dict) else {}
        expected_raw = custom.get('expected') if isinstance(custom.get('expected'), dict) else {}
        goal = self.mission_goal({'target_coverage_ratio': 0.05, 'cutting_width': 0.42,
                                  'overlap_ratio': 0.10, 'sweep_angle': 0.0,
                                  'include_edge_pass': False, 'enable_recharge': False,
                                  **(custom.get('goal') if isinstance(custom.get('goal'), dict) else {})})
        events = []
        public_params = {}
        if fault_type in ('localization_drift', 'localization_jump'):
            at_sec = _finite_float(raw.get('at_sec', 1.0), 'at_sec', 0.0, 300.0)
            if fault_type == 'localization_drift':
                values = {
                    'mode': 'drift',
                    'drift_x': _finite_float(raw.get('drift_x', 0.0), 'drift_x', -2.0, 2.0),
                    'drift_y': _finite_float(raw.get('drift_y', 0.10), 'drift_y', -2.0, 2.0),
                    'drift_yaw': _finite_float(raw.get('drift_yaw', 0.0), 'drift_yaw', -2.0, 2.0),
                }
            else:
                values = {
                    'mode': 'jump',
                    'jump_x': _finite_float(raw.get('jump_x', 1.5), 'jump_x', -10.0, 10.0),
                    'jump_y': _finite_float(raw.get('jump_y', 1.2), 'jump_y', -10.0, 10.0),
                    'jump_yaw': _finite_float(raw.get('jump_yaw', 0.6), 'jump_yaw', -6.0, 6.0),
                }
            events.append({'at_sec': at_sec, 'type': 'set_localization_fault', **values})
            public_params = {'at_sec': at_sec, **values}
        elif fault_type in ('perception_blind_dynamic', 'perception_blind_all'):
            at_sec = _finite_float(raw.get('at_sec', 0.5), 'at_sec', 0.0, 300.0)
            spawn_at = _finite_float(raw.get('spawn_at', 4.0), 'spawn_at', at_sec, 300.0)
            distance = _finite_float(raw.get('distance', 0.40), 'distance', 0.25, 2.0)
            radius = _finite_float(raw.get('radius', 0.18), 'radius', 0.05, 1.0)
            mode = 'blind_dynamic' if fault_type == 'perception_blind_dynamic' else 'blind_all'
            events.append({'at_sec': at_sec, 'type': 'set_perception_fault', 'mode': mode})
            events.append({'at_sec': spawn_at, 'type': 'spawn_obstacle_ahead', 'obstacle_id': 'blind_box',
                           'distance': distance, 'radius': radius, 'velocity_x': 0.0, 'velocity_y': 0.0})
            events.append({'at_sec': round(spawn_at + 8.0, 2), 'type': 'remove_obstacle',
                           'obstacle_id': 'blind_box'})
            public_params = {'at_sec': at_sec, 'spawn_at': spawn_at, 'distance': distance, 'radius': radius}
        elif fault_type == 'phantom_obstacle':
            at_sec = _finite_float(raw.get('at_sec', 3.0), 'at_sec', 0.0, 300.0)
            hold_sec = _finite_float(raw.get('hold_sec', 2.5), 'hold_sec', 0.5, 60.0)
            distance = _finite_float(raw.get('distance', 0.20), 'distance', 0.1, 2.0)
            radius = _finite_float(raw.get('radius', 0.25), 'radius', 0.05, 2.0)
            events.append({'at_sec': at_sec, 'type': 'set_perception_fault', 'mode': 'phantom',
                           'phantom_ahead': distance, 'phantom_radius': radius})
            events.append({'at_sec': round(at_sec + hold_sec, 2), 'type': 'set_perception_fault', 'mode': 'none'})
            public_params = {'at_sec': at_sec, 'hold_sec': hold_sec, 'distance': distance, 'radius': radius}
        else:
            at_sec = _finite_float(raw.get('at_sec', 3.0), 'at_sec', 0.0, 300.0)
            event_type = {'estop': 'set_estop', 'bumper': 'set_bumper', 'tilted': 'set_tilted'}[fault_type]
            events.append({'at_sec': at_sec, 'type': event_type, 'value': True})
            public_params = {'at_sec': at_sec}
            goal = self.mission_goal({'target_coverage_ratio': 0.98, 'cutting_width': 0.42,
                                      'overlap_ratio': 0.10, 'sweep_angle': 0.0,
                                      'include_edge_pass': False, 'enable_recharge': False,
                                      **(custom.get('goal') if isinstance(custom.get('goal'), dict) else {})})
        final_state = str(expected_raw.get('final_state') or 'COMPLETED').strip().upper()
        if final_state not in ('COMPLETED', 'ABORTED', 'CANCELED'):
            raise MowerError(400, 'mower_abnormal_invalid', reason='final_state')
        expected = {
            'final_state': final_state,
            'minimum_coverage_ratio': _finite_float(
                expected_raw.get('minimum_coverage_ratio', 0.0), 'minimum_coverage_ratio', 0.0, 1.0),
            'minimum_contact_count': _clamp_int(
                expected_raw.get('minimum_contact_count', 0), 'minimum_contact_count', 0, 1000),
        }
        if expected_raw.get('maximum_contact_count') is not None:
            expected['maximum_contact_count'] = _clamp_int(
                expected_raw.get('maximum_contact_count'), 'maximum_contact_count', 0, 1000)
        default_timeout = 90.0 if fault_type in ('estop', 'bumper', 'tilted') else 150.0
        timeout_sec = _finite_float(raw.get('timeout_sec', default_timeout), 'timeout_sec', 10.0, 600.0)
        scenario = {
            'id': f'{name}_{fault_type}'[:60],
            'description': str(custom.get('description') or f'自定义异常场景：{fault_type}'),
            'initial_battery': 1.0,
            'timeout_sec': timeout_sec,
            'goal': goal,
            'events': events,
            'expected': expected,
        }
        public = {'name': name, 'fault_type': fault_type, 'params': public_params,
                  'expected': expected, 'goal': goal, 'description': scenario['description']}
        return {'id': scenario['id'], 'scenario': scenario, 'public': public}

    # ---------------- 证据文件 ----------------

    def evidence_path(self, raw_path):
        if not raw_path:
            raise MowerError(400, 'mower_invalid_field', field='path')
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = self.results_dir / candidate
        resolved = candidate.resolve()
        allowed = [self.results_dir.resolve(), self.runs_dir.resolve(), self.reports_dir.resolve()]
        if not any(resolved == root or root in resolved.parents for root in allowed):
            raise MowerError(403, 'mower_file_forbidden')
        if not resolved.is_file():
            raise MowerError(404, 'mower_file_not_found')
        return resolved

    def emergency_stop(self):
        """控制台急停时同步触发割草 SIL 急停并取消控制台发起的任务（未运行时静默忽略）。"""
        if not self.enabled or not self.stack_running():
            return
        try:
            bridge = self.ensure_bridge()
            bridge.publish_bool('/emergency_stop', True)
            if bridge.console_mission_active():
                try:
                    bridge.cancel_mission(wait=False)
                except MowerRosError:
                    pass
            self.log_audit('console_estop', 'mower', True, 'emergency stop input sent')
        except Exception:
            pass

    # ---------------- 关闭 ----------------

    def shutdown(self):
        try:
            self.window.shutdown()
        except Exception:
            pass
        job_id = self._active_job_id
        if job_id is not None:
            try:
                self._job_cancel.set()
                proc = self._job_proc
                if proc is not None and proc.poll() is None:
                    _kill_process_group(proc, wait_sigint=1.0)
                thread = self._job_thread
                if thread is not None and thread.is_alive():
                    thread.join(timeout=4.0)
                if self._bridge is not None and self._bridge.console_mission_active():
                    self._bridge.cancel_mission(wait=False)
            except Exception:
                pass
        bridge = self._bridge
        self._bridge = None
        if bridge is not None:
            try:
                bridge.stop()
            except Exception:
                pass
        self._save_jobs()
