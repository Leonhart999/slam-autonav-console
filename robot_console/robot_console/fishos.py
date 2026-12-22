"""fishos-main 实车控制适配层。

控制小车的逻辑全部复用 fishos-main，不在这里重写：
  * 实时控制：启动 fishos-main/tools/run-backend.sh（fanmao_bringup.supervisor →
    fanmao_device.bridge），通过它原有的 JSON-lines 协议（state / map / reply + method 请求）
    完成连接、遥控看门狗、建图、定位、导航任务、底盘参数、故障快照；本模块按 Electron 主进程
    RobotService 的方式补上心跳（navigation.heartbeat）、状态超时看门狗和遥控参数校验。
  * 离线工具：tools/run-region-store.sh（区域文件）、tools/run-monitor.sh（ROS 只读监视）、
    tools/run-map-backup.sh（地图/路线备份）、tools/check-desktop-environment.py（环境检查）。

这里只做进程和协议适配，供 robot_routes.py（HTTP/WebSocket）调用。
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import http.client
import ipaddress
import json
import logging
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import socket
import subprocess
import tempfile
import threading
import time
import urllib.parse

LOG = logging.getLogger(__name__)

HEARTBEAT_INTERVAL = 0.3          # 和 desktop_app RobotService 的 300 ms 心跳一致
STATE_TIMEOUT_STARTING = 15.0
STATE_TIMEOUT_READY = 1.5
MONITOR_TIMEOUT = 10.0
CHASSIS_KEYS = ('pid_kp', 'pid_ki', 'pid_kd', 'pid_outlimit',
                'wheel_distance', 'wheel_diameter', 'reducate_ration', 'pulse_ration')
ENV_ACTION_ORDER = ('ros', 'system', 'nav', 'agent', 'lidar', 'interfaces')


class FishosError(Exception):
    """fishos 适配层错误；文字来自 fishos 原逻辑，网页原样显示。"""

    def __init__(self, message, status=400, code='fishos_error'):
        super().__init__(message)
        self.message = str(message)
        self.status = status
        self.code = code


def _now_ms():
    return int(time.time() * 1000)


def _clock():
    return time.strftime('%H:%M:%S')


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def initial_robot_state():
    """和 desktop_app/src/shared/robot.ts 的 initialRobotState 对应的初始状态。"""
    return {
        'bridge': 'starting', 'connected': False, 'config': None,
        'odom': {'fresh': False, 'valid': False, 'ageMs': None, 'hz': 0},
        'scan': {'fresh': False, 'valid': False, 'ageMs': None, 'hz': 0},
        'pose': None, 'nearest': None, 'armed': False, 'canArm': False,
        'blockReason': '正在加载设备服务', 'stopReason': '遥控未启用',
        'command': {'linear': 0.0, 'angular': 0.0},
        'services': {'agent': 'stopped', 'lidar': 'stopped'},
        'limits': {'linear': 0.1, 'angular': 0.4, 'clearance': 0.1},
        'logs': [],
        'mapping': {
            'status': 'idle', 'error': '', 'unsaved': False, 'saving': False, 'hasMap': False,
            'mapFresh': False, 'mapAgeMs': None, 'pose': None, 'mapsDirectory': '',
            'lastSaved': None, 'startBlockReason': '请先连接设备',
        },
        'navigation': {
            'status': 'idle', 'error': '', 'autoStatus': 'idle', 'autoMessage': '',
            'mapPath': None, 'mapRevision': None, 'confirmed': False, 'pose': None,
            'scanPoints': [], 'path': [], 'canConfirm': False,
            'localizationReason': '请先启动定位', 'canNavigate': False,
            'blockReason': '请先启动定位导航环境', 'task': None, 'history': [],
            'historyError': '',
        },
        'incidents': [], 'incidentError': '',
    }


def _fail_state(state, reason):
    """和 desktop_app RobotService.fail 一致的失败状态。"""
    out = copy.deepcopy(state)
    out.update(bridge='error', armed=False, canArm=False, connected=False, blockReason=reason,
               pose=None, nearest=None, command={'linear': 0.0, 'angular': 0.0})
    out['odom'] = {**out.get('odom', {}), 'fresh': False}
    out['scan'] = {**out.get('scan', {}), 'fresh': False}
    mapping = out.get('mapping') or initial_robot_state()['mapping']
    out['mapping'] = {
        **mapping, 'mapFresh': False, 'pose': None,
        'status': 'idle' if mapping.get('status') == 'idle' else 'error', 'error': reason,
    }
    nav = out.get('navigation') or initial_robot_state()['navigation']
    out['navigation'] = {
        **nav, 'status': 'idle' if nav.get('status') == 'idle' else 'error', 'pose': None,
        'scanPoints': [], 'canNavigate': False, 'canConfirm': False, 'confirmed': False,
        'error': reason, 'blockReason': reason,
    }
    return out


class _Pending:
    __slots__ = ('event', 'result', 'error')

    def __init__(self):
        self.event = threading.Event()
        self.result = None
        self.error = None


def _fishos_config(cfg):
    raw = (cfg or {}).get('fishos') or {}
    env = os.environ

    def pick(key, env_name, default):
        value = env.get(env_name) or raw.get(key) or default
        return os.path.expanduser(str(value))

    camera_socket = env.get('FANMAO_CAMERA_SOCKET') or os.path.join(
        tempfile.gettempdir(), f'fanmao-{os.getuid()}', f'camera-{os.getpid()}.sock')
    return {
        'enabled': bool(raw.get('enabled', True)),
        'root': pick('root', 'FISHOS_ROOT', default_fishos_root()),
        'workspace': pick('workspace', 'FISHBOT_DESKTOP_WS', '~/fishbot_ws'),
        'maps_dir': pick('maps_dir', 'FANMAO_MAPS_DIR', '~/fishbot_maps'),
        'data_dir': pick('data_dir', 'FANMAO_DATA_DIR', '~/.local/share/fanmao'),
        'launcher': str(raw.get('launcher') or 'tools/run-backend.sh'),
        'request_timeout': float(raw.get('request_timeout') or 15),
        'camera_socket': os.path.expanduser(str(camera_socket)),
    }


def default_fishos_root():
    """fishos 目录：优先合并工程内的 fishos/（源码为 <repo>/fishos，安装包为 resources/runtime/fishos），
    找不到才回退 ~/fishos。Keep in sync with config.default_fishos_root()."""
    bundled = Path(__file__).resolve().parents[2] / 'fishos'
    if bundled.is_dir():
        return str(bundled)
    return os.path.expanduser('~/fishos')


class FishosBridge:
    """fishos 设备桥接进程（fanmao_bringup.supervisor）的 JSON-lines 客户端。"""

    def __init__(self, options):
        self.options = options
        self.root = options['root']
        self.workspace = options['workspace']
        self.maps_dir = options['maps_dir']
        self.data_dir = options['data_dir']
        self.launcher = options['launcher']
        self.request_timeout = options['request_timeout']
        self.camera_socket = options['camera_socket']
        self._lock = threading.RLock()
        self._write_lock = threading.Lock()
        self._pending = {}
        self._seq = 0
        self._child = None
        self._stdout_thread = None
        self._stderr_thread = None
        self._watchdog_thread = None
        self._state = initial_robot_state()
        self._map = None
        self._map_seq = 0
        self._process = 'stopped'
        self._error = ''
        self._last_state_at = 0.0
        self._stderr = deque(maxlen=20)
        self._closing = False
        self._device_cache_lock = threading.Lock()
        self._device_cache = self._load_device_cache()

    # ---------------- 发现结果缓存（摄像头 / 雷达 IP） ----------------

    def _device_cache_file(self):
        return os.path.join(self.data_dir, 'console-devices.json')

    @staticmethod
    def _valid_device_ip(value):
        if not isinstance(value, str) or not value:
            return ''
        try:
            address = ipaddress.IPv4Address(value.strip())
        except ValueError:
            return ''
        if address.is_loopback or address.is_unspecified or address.is_multicast or address.is_reserved:
            return ''
        return str(address)

    def _load_device_cache(self):
        try:
            raw = json.loads(Path(self._device_cache_file()).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return {}
        if not isinstance(raw, dict):
            return {}
        cache = {}
        for key in ('cameraIp', 'lidarIp', 'robotIp'):
            ip = self._valid_device_ip(raw.get(key))
            if ip:
                cache[key] = ip
        return cache

    def cached_devices(self):
        with self._device_cache_lock:
            return dict(self._device_cache)

    def remember_devices(self, camera_ip=None, lidar_ip=None, robot_ip=None):
        changed = False
        with self._device_cache_lock:
            cache = dict(self._device_cache)
            for key, value in (('cameraIp', camera_ip), ('lidarIp', lidar_ip), ('robotIp', robot_ip)):
                ip = self._valid_device_ip(value)
                if ip and cache.get(key) != ip:
                    cache[key] = ip
                    changed = True
            if changed:
                self._device_cache = cache
                try:
                    Path(self.data_dir).mkdir(parents=True, exist_ok=True)
                    target = self._device_cache_file()
                    temporary = target + '.tmp'
                    Path(temporary).write_text(json.dumps(cache, ensure_ascii=False, indent=2) + '\n',
                                               encoding='utf-8')
                    os.chmod(temporary, 0o600)
                    os.replace(temporary, target)
                except OSError:
                    LOG.warning('无法保存发现过的摄像头/雷达 IP 缓存：%s', self._device_cache_file())
        return changed

    # ---------------- 可用性与状态 ----------------

    def availability(self):
        missing = []
        if not self.options.get('enabled', True):
            missing.append('fishos 已在配置中禁用（fishos.enabled: false）')
        launcher = os.path.join(self.root, self.launcher)
        if not os.path.isdir(self.root):
            missing.append(f'fishos 目录不存在：{self.root}')
        elif not os.path.isfile(launcher):
            missing.append(f'缺少启动脚本：{launcher}')
        env_sh = os.path.join(self.workspace, 'bin', 'env.sh')
        if not os.path.isfile(env_sh):
            missing.append(f'底盘工作空间未安装：{env_sh}')
        return {'ok': not missing, 'root': self.root, 'launcher': launcher,
                'workspace': self.workspace, 'maps_dir': self.maps_dir,
                'data_dir': self.data_dir, 'missing': missing}

    def _env(self):
        env = dict(os.environ)
        env.update({
            'FISHBOT_DESKTOP_WS': self.workspace,
            'FANMAO_MAPS_DIR': self.maps_dir,
            'FANMAO_DATA_DIR': self.data_dir,
            # 和 Electron desktop_app 一样固定本控制台自己的摄像头 socket，
            # 使 supervisor 启动的 fanmao_camera.node 与这里的预览客户端始终一致
            'FANMAO_CAMERA_SOCKET': self.camera_socket,
            'PYTHONUNBUFFERED': '1',
            'RCUTILS_LOGGING_USE_STDOUT': '0',
        })
        # 把上次发现过的摄像头/雷达 IP 作为初始配置传给 fishos 桥接（工作区 env.sh 不会覆盖这两个变量），
        # 这样重启控制台或重新连接时不必等广播/连接建立就能显示并使用上次的地址。
        cached = self.cached_devices()
        if not env.get('FISHBOT_CAMERA_IP') and cached.get('cameraIp'):
            env['FISHBOT_CAMERA_IP'] = cached['cameraIp']
        if not env.get('FISHBOT_LIDAR_IP') and cached.get('lidarIp'):
            env['FISHBOT_LIDAR_IP'] = cached['lidarIp']
        return env

    def _process_alive_locked(self):
        return self._child is not None and self._child.poll() is None

    def snapshot_state(self):
        with self._lock:
            snapshot = {
                'state': copy.deepcopy(self._state),
                'process': self._process,
                'error': self._error,
                'started': self._child is not None and self._child.poll() is None,
                'available': self.availability(),
                'stderr': list(self._stderr),
            }
        config = snapshot['state'].get('config')
        if isinstance(config, dict):
            cached = self.cached_devices()
            if not config.get('cameraIp') and cached.get('cameraIp'):
                config['cameraIp'] = cached['cameraIp']
                config['cameraIpSource'] = 'cached'
            if not config.get('lidarIp') and cached.get('lidarIp'):
                config['lidarIp'] = cached['lidarIp']
                config['lidarIpSource'] = 'cached'
            if not config.get('robotIp') and cached.get('robotIp'):
                config['robotIp'] = cached['robotIp']
                config['robotIpSource'] = 'cached'
        return snapshot

    def current_map(self):
        with self._lock:
            return copy.deepcopy(self._map)

    def map_seq(self):
        with self._lock:
            return self._map_seq

    # ---------------- 进程管理 ----------------

    def start(self):
        with self._lock:
            if self._closing:
                raise FishosError('设备服务正在关闭', 503)
            if self._process_alive_locked():
                return
            avail = self.availability()
            if not avail['ok']:
                raise FishosError('fishos 运行环境不完整：' + '；'.join(avail['missing']), 503,
                                  'fishos_unavailable')
            self._state = initial_robot_state()
            self._state['blockReason'] = '正在加载 ROS 设备服务'
            self._map = None
            self._map_seq += 1                      # 让网页清掉旧地图
            self._process = 'starting'
            self._error = ''
            self._stderr.clear()
            self._last_state_at = time.monotonic()
            try:
                child = subprocess.Popen(
                    ['bash', avail['launcher']], cwd=self.root, stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1,
                    encoding='utf-8', errors='replace', env=self._env())
            except OSError as exc:
                self._process = 'error'
                self._error = f'设备服务启动失败：{exc}'
                self._state = _fail_state(self._state, self._error)
                raise FishosError(self._error, 503, 'fishos_unavailable') from exc
            self._child = child
            self._stdout_thread = threading.Thread(target=self._read_stdout, args=(child,),
                                                   name='fishos-bridge-out', daemon=True)
            self._stderr_thread = threading.Thread(target=self._read_stderr, args=(child,),
                                                   name='fishos-bridge-err', daemon=True)
            self._stdout_thread.start()
            self._stderr_thread.start()
            if self._watchdog_thread is None or not self._watchdog_thread.is_alive():
                self._watchdog_thread = threading.Thread(target=self._watchdog,
                                                         name='fishos-bridge-watchdog', daemon=True)
                self._watchdog_thread.start()

    def stop_bridge(self, timeout=6.5):
        with self._lock:
            child = self._child
            self._child = None
            self._reject_pending_locked('设备服务已停止')
        if child is not None:
            if child.poll() is None:
                try:
                    self._write(child, {'method': 'shutdown', 'params': {}})
                except Exception:
                    try:
                        child.terminate()
                    except OSError:
                        pass
                try:
                    child.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    try:
                        child.terminate()
                        child.wait(timeout=2)
                    except (subprocess.TimeoutExpired, OSError):
                        try:
                            child.kill()
                            child.wait(timeout=2)
                        except (subprocess.TimeoutExpired, OSError):
                            pass
        with self._lock:
            self._process = 'stopped'
            self._error = ''
            self._map = None
            self._map_seq += 1
            self._state = initial_robot_state()
            self._state['blockReason'] = '设备服务已停止'

    def shutdown(self):
        with self._lock:
            self._closing = True
        self.stop_bridge()
        with self._lock:
            self._closing = False

    def _reject_pending_locked(self, reason):
        for rid, pending in list(self._pending.items()):
            pending.error = FishosError(reason, 503, 'fishos_disconnected')
            pending.event.set()
        self._pending.clear()

    def _read_stdout(self, child):
        try:
            for line in child.stdout:
                try:
                    message = json.loads(line)
                except ValueError:
                    self._append_log(line.rstrip())
                    continue
                if not isinstance(message, dict):
                    continue
                kind = message.get('type')
                if kind == 'state' and isinstance(message.get('state'), dict):
                    with self._lock:
                        if self._child is not child:
                            continue
                        self._last_state_at = time.monotonic()
                        self._state = message['state']
                        if self._state.get('bridge') == 'ready':
                            self._process = 'ready'
                            self._error = ''
                    config = message['state'].get('config')
                    if isinstance(config, dict):
                        self.remember_devices(
                            camera_ip=config.get('cameraIp'), lidar_ip=config.get('lidarIp'),
                            robot_ip=config.get('robotIp') if config.get('robotIpSource') == 'discovery' else None)
                elif kind == 'map':
                    with self._lock:
                        if self._child is not child:
                            continue
                        self._map = message.get('map')
                        self._map_seq += 1
                elif kind == 'reply':
                    with self._lock:
                        pending = self._pending.pop(message.get('id'), None)
                    if pending is not None:
                        if message.get('error'):
                            pending.error = FishosError(str(message['error']), 400)
                        else:
                            pending.result = message.get('result')
                        pending.event.set()
        finally:
            self._handle_exit(child, child.poll())

    def _read_stderr(self, child):
        try:
            for line in child.stderr:
                text = line.rstrip()
                if not text:
                    continue
                with self._lock:
                    if self._child is child:
                        self._stderr.append(text[-600:])
                self._append_log(text)
        except Exception:  # pragma: no cover - 进程退出时的管道关闭
            pass

    def _append_log(self, message):
        message = message[-600:]
        with self._lock:
            logs = list(self._state.get('logs') or [])
            logs.append({'time': _clock(), 'message': message})
            self._state['logs'] = logs[-12:]

    def _handle_exit(self, child, code):
        with self._lock:
            if self._child is not child:
                return                              # 主动 stop_bridge 已经清理
            self._child = None
            reason = f'设备服务已退出（{code if code is not None else "signal"}）；请查看下方日志并重新连接'
            self._reject_pending_locked('设备服务已退出')
            self._process = 'error'
            self._error = reason
            self._state = _fail_state(self._state, reason)

    def _watchdog(self):
        while True:
            time.sleep(HEARTBEAT_INTERVAL)
            with self._lock:
                closing = self._closing
                child = self._child
                alive = child is not None and child.poll() is None
                process = self._process
                last = self._last_state_at
            if closing or not alive:
                continue
            now = time.monotonic()
            if now - last > (STATE_TIMEOUT_STARTING if process == 'starting' else STATE_TIMEOUT_READY):
                self.halt()
                with self._lock:
                    if self._child is not child:
                        continue
                    reason = '设备服务无响应，遥控已锁定；请检查小车是否停稳'
                    self._process = 'error'
                    self._error = reason
                    self._state = _fail_state(self._state, reason)
                continue
            if process == 'ready':
                try:
                    self._write(child, {'method': 'navigation.heartbeat',
                                        'params': {'sentAt': _now_ms()}})
                except Exception:
                    pass                                # 桥接离线时由状态超时处理

    # ---------------- 协议收发 ----------------

    def _write(self, child, payload):
        data = json.dumps(payload, ensure_ascii=False, allow_nan=False) + '\n'
        with self._write_lock:
            if child.stdin is None:
                raise FishosError('设备服务通信中断', 503, 'fishos_disconnected')
            child.stdin.write(data)
            child.stdin.flush()

    def _send(self, method, params=None, request_id=None):
        with self._lock:
            child = self._child
            if child is None or child.poll() is not None:
                raise FishosError('设备服务尚未就绪', 503, 'fishos_unavailable')
        payload = {'method': method, 'params': params if params is not None else {}}
        if request_id is not None:
            payload['id'] = request_id
        try:
            self._write(child, payload)
        except FishosError:
            raise
        except (OSError, ValueError) as exc:
            raise FishosError('设备服务通信中断', 503, 'fishos_disconnected') from exc

    def request(self, method, params=None, timeout=None, halt_on_timeout=True):
        timeout = self.request_timeout if timeout is None else timeout
        with self._lock:
            if not self._process_alive_locked():
                raise FishosError('设备服务尚未就绪', 503, 'fishos_unavailable')
            self._seq += 1
            rid = self._seq
            pending = _Pending()
            self._pending[rid] = pending
        try:
            self._send(method, params, rid)
        except Exception:
            with self._lock:
                self._pending.pop(rid, None)
            raise
        done = pending.event.wait(timeout)
        with self._lock:
            popped = self._pending.pop(rid, None)
        if not done and popped is not None:
            if halt_on_timeout:
                self.halt()
            raise FishosError('设备操作超时，请检查连接', 504, 'fishos_timeout')
        if not done:
            pending.event.wait(0.1)
        if pending.error is not None:
            raise pending.error
        return pending.result

    def _require_ready(self):
        with self._lock:
            if self._process != 'ready' or self._state.get('bridge') != 'ready':
                detail = self._error or self._state.get('blockReason') or '设备服务尚未就绪'
                raise FishosError(detail, 503, 'fishos_unavailable')

    def wait_ready(self, timeout=15.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self._lock:
                if self._process == 'ready' and self._state.get('bridge') == 'ready':
                    return
                if self._process == 'error' or self._child is None or self._child.poll() is not None:
                    detail = self._error or self._state.get('blockReason') or '设备服务启动失败'
                    raise FishosError(detail, 503, 'fishos_unavailable')
            time.sleep(0.05)
        with self._lock:
            detail = self._state.get('blockReason') or '设备服务启动超时'
        raise FishosError(detail, 504, 'fishos_timeout')

    # ---------------- 设备操作 ----------------

    def connect(self):
        self.start()
        self.wait_ready(15.0)
        self.request('connect')

    def disconnect(self):
        self.halt()
        try:
            if self._process_alive_locked():
                self.request('disconnect', timeout=15.0, halt_on_timeout=False)
        except FishosError:
            if self._process_alive_locked():
                raise

    def discover(self):
        self._require_ready()
        self.request('devices.discover')

    def arm(self):
        self._require_ready()
        session = self.request('arm', {'sentAt': _now_ms()}, timeout=15.0)
        if not isinstance(session, str) or len(session) != 32:
            raise FishosError('设备服务返回了无效的遥控会话', 502)
        return session

    def drive(self, command):
        """和 RobotService.drive 相同的严格校验；任何不合法都立即锁定输出。"""
        ok = (
            isinstance(command, dict)
            and self._process_alive_locked()
            and self._state.get('bridge') == 'ready'
            and isinstance(command.get('session'), str) and len(command['session']) == 32
            and type(command.get('sequence')) is int and command['sequence'] >= 0
            and all(_finite(command.get(k)) for k in ('linear', 'angular', 'sentAt'))
            and abs(command['linear']) <= 0.1 and abs(command['angular']) <= 0.4
            and -100 <= _now_ms() - command['sentAt'] <= 300
        )
        if not ok:
            self.stop_fast()
            return False
        try:
            self._send('drive', {k: command[k] for k in ('session', 'sequence', 'linear',
                                                         'angular', 'sentAt')})
            return True
        except FishosError:
            self.stop_fast()
            return False

    def stop_fast(self):
        try:
            self._send('stop')
        except Exception:
            pass

    def halt(self):
        self.stop_fast()
        try:
            self._send('navigation.cancel')
        except Exception:
            pass

    def stop_and_confirm(self):
        self._require_ready()
        return self.request('stop', {}, timeout=3.0, halt_on_timeout=False)

    # ---------------- 建图 ----------------

    def start_mapping(self, discard_unsaved=False):
        self._require_ready()
        self.stop_fast()
        self.request('mapping.start', {'discardUnsaved': bool(discard_unsaved)})

    def stop_mapping(self):
        self._require_ready()
        self.stop_fast()
        self.request('mapping.stop')

    def save_map(self, name):
        if not isinstance(name, str) or not name or len(name) > 64:
            raise FishosError('地图名称无效')
        self._require_ready()
        self.stop_fast()
        return self.request('mapping.save', {'name': name}, timeout=60.0)

    # ---------------- 定位与导航 ----------------

    def start_navigation(self, path, map_revision, auto_localize=False):
        self._require_ready()
        self.stop_fast()
        self.request('navigation.start', {'path': path, 'mapRevision': map_revision,
                                         'autoLocalize': bool(auto_localize)})

    def auto_localize(self):
        self._require_ready()
        self.request('navigation.auto-localize')

    def initial_pose(self, pose):
        self._require_ready()
        if not isinstance(pose, dict) or not all(_finite(pose.get(k)) for k in ('x', 'y', 'yaw')):
            raise FishosError('初始位置坐标无效')
        self.request('navigation.initial-pose',
                     {'pose': {k: float(pose[k]) for k in ('x', 'y', 'yaw')}})

    def confirm_localization(self):
        self._require_ready()
        self.request('navigation.confirm')

    def send_goal(self, goal):
        self._require_ready()
        if not isinstance(goal, dict):
            raise FishosError('导航目标格式无效')
        payload = copy.deepcopy(goal)
        payload['sentAt'] = _now_ms()
        return self.request('navigation.goal', payload)

    def pause_route(self):
        self._require_ready()
        self.request('navigation.pause')

    def resume_route(self):
        self._require_ready()
        self.request('navigation.resume')

    def route_action(self, action):
        if action not in ('retry', 'skip'):
            raise FishosError('无效巡航操作')
        self._require_ready()
        self.request('navigation.route-action', {'action': action})

    def cancel_navigation(self):
        self._require_ready()
        self.request('navigation.cancel')

    def stop_navigation(self):
        self._require_ready()
        self.request('navigation.stop')

    # ---------------- 诊断 ----------------

    def get_incident(self, incident_id):
        if not isinstance(incident_id, str) or not incident_id or len(incident_id) > 64:
            raise FishosError('无效的故障记录标识')
        return self.request('diagnostics.get-incident', {'id': incident_id},
                            timeout=5.0, halt_on_timeout=False)

    def read_chassis_parameter(self, key):
        if key not in CHASSIS_KEYS:
            raise FishosError('该底盘参数不在白名单中')
        return self.request('chassis-config.read', {'key': key}, timeout=7.0,
                            halt_on_timeout=False)

    def write_chassis_parameter(self, key, value):
        if key not in CHASSIS_KEYS:
            raise FishosError('该底盘参数不在白名单中')
        if not _finite(value):
            raise FishosError('无效的底盘参数写入请求')
        return self.request('chassis-config.write', {'key': key, 'value': float(value)},
                            timeout=7.0, halt_on_timeout=False)


class FishosMonitor:
    """fishos tools/run-monitor.sh（fanmao_device.monitor）的只读快照客户端。"""

    def __init__(self, control):
        self.control = control
        self._lock = threading.RLock()
        self._child = None
        self._seq = 0
        self._pending = None
        self._diagnostic = ''

    def _start_locked(self):
        if self._child is not None and self._child.poll() is None:
            return
        root = self.control.root
        script = os.path.join(root, 'tools', 'run-monitor.sh')
        if not os.path.isfile(script):
            raise FishosError(f'缺少运行监视脚本：{script}', 503, 'fishos_unavailable')
        self._diagnostic = ''
        env = self.control._env()
        try:
            child = subprocess.Popen(['bash', script], cwd=root, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                     bufsize=1, encoding='utf-8', errors='replace', env=env)
        except OSError as exc:
            raise FishosError(f'无法启动运行监视：{exc}', 503) from exc
        self._child = child
        threading.Thread(target=self._read_stdout, args=(child,), daemon=True).start()
        threading.Thread(target=self._read_stderr, args=(child,), daemon=True).start()

    def _read_stderr(self, child):
        try:
            for line in child.stderr:
                self._diagnostic = (self._diagnostic + '\n' + line.rstrip())[-1500:]
        except Exception:
            pass

    def _read_stdout(self, child):
        try:
            for line in child.stdout:
                if self._child is not child or len(line) > 2_000_000:
                    continue
                try:
                    message = json.loads(line)
                except ValueError:
                    self._diagnostic = '监视进程返回了无效数据'
                    continue
                with self._lock:
                    pending = self._pending
                    if pending is None or message.get('id') != pending[0]:
                        continue
                    self._pending = None
                if message.get('error'):
                    pending[1].error = FishosError(str(message['error']), 502)
                else:
                    pending[1].result = message.get('result')
                pending[1].event.set()
        finally:
            self._failed(child, f'运行监视已退出，请检查运行环境。{self._diagnostic}')

    def _failed(self, child, message):
        with self._lock:
            if self._child is not child:
                return
            self._child = None
            pending = self._pending
            self._pending = None
        if pending is not None:
            pending[1].error = FishosError(message, 503)
            pending[1].event.set()
        try:
            child.terminate()
        except OSError:
            pass

    def read(self, selection=None, refresh=False):
        if selection is not None:
            if (not isinstance(selection, dict)
                    or selection.get('kind') not in ('node', 'topic', 'service', 'action')
                    or not isinstance(selection.get('name'), str)
                    or not selection['name'].startswith('/') or len(selection['name']) > 256):
                raise FishosError('无效资源标识')
        with self._lock:
            if self._pending is not None:
                raise FishosError('正在读取监视数据，请稍候', 409)
            self._start_locked()
            self._seq += 1
            rid = self._seq
            pending = (rid, _Pending())
            self._pending = pending
            child = self._child
        payload = json.dumps({'id': rid, 'method': 'snapshot', 'selection': selection,
                              'refresh': bool(refresh)}, ensure_ascii=False) + '\n'
        try:
            with self._lock:
                child.stdin.write(payload)
                child.stdin.flush()
        except (OSError, ValueError):
            self._failed(child, '监视通信已中断')
            raise FishosError('监视通信已中断', 503)
        if not pending[1].event.wait(MONITOR_TIMEOUT):
            self.stop('运行监视响应超时，请刷新重试')
            raise FishosError('运行监视响应超时，请刷新重试', 504)
        if pending[1].error is not None:
            raise pending[1].error
        return pending[1].result

    def stop(self, reason='已退出运行监视'):
        with self._lock:
            child = self._child
            self._child = None
            pending = self._pending
            self._pending = None
        if pending is not None:
            pending[1].error = FishosError(reason, 503)
            pending[1].event.set()
        if child is not None and child.poll() is None:
            try:
                child.terminate()
            except OSError:
                pass
            timer = threading.Timer(1.5, lambda: child.poll() is None and child.kill())
            timer.daemon = True
            timer.start()


class FishosEnvironment:
    """desktop_app environment-service.ts 的 Python 对应实现（检查 + 启动安装终端）。"""

    LABELS = {'ros': 'ROS 2 Humble', 'system': '系统工具', 'nav': 'Nav2 导航', 'agent': '底盘 Agent',
              'lidar': '雷达与建图', 'interfaces': '自定义接口', 'verify': '完整环境验证'}

    def __init__(self, control):
        self.control = control
        self._lock = threading.RLock()
        self._job = {'status': 'idle', 'message': '尚未安装', 'log': ''}
        self._directory = ''
        self._starting = False
        self._started_at = 0.0
        self._restore()

    def _restore(self):
        marker = os.path.join(self.control.data_dir, 'environment-job')
        try:
            directory = Path(marker).read_text(encoding='utf-8').strip()
        except OSError:
            return
        tmp = tempfile.gettempdir()
        if directory.startswith(os.path.join(tmp, 'fanmao-environment-')) and '..' not in directory:
            self._directory = directory
            self._started_at = time.time()
            self._job = {'status': 'running', 'message': '正在读取上次安装结果', 'log': '',
                         'logPath': os.path.join(directory, 'install.log')}

    def check(self):
        script = os.path.join(self.control.root, 'tools', 'check-desktop-environment.py')
        if not os.path.isfile(script):
            raise FishosError(f'缺少环境检查脚本：{script}', 503, 'fishos_unavailable')
        env = self.control._env()
        try:
            result = subprocess.run(['/usr/bin/python3', script], env=env, capture_output=True,
                                    text=True, timeout=35)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise FishosError(f'环境检查失败：{exc}', 502) from exc
        if result.returncode != 0:
            raise FishosError(f'环境检查失败：{result.stderr.strip() or result.returncode}', 502)
        try:
            return json.loads(result.stdout)
        except ValueError as exc:
            raise FishosError('环境检查返回格式错误', 502) from exc

    def state(self):
        with self._lock:
            directory = self._directory
            if directory:
                progress_file = os.path.join(directory, 'progress.json')
                try:
                    progress = json.loads(Path(progress_file).read_text(encoding='utf-8'))
                    label = self.LABELS.get(progress.get('action'))
                    step, total = progress.get('step'), progress.get('total')
                    if (label and type(step) is int and type(total) is int and 0 < step <= total <= 7):
                        self._job['progress'] = {'step': step, 'total': total, 'label': label}
                except (OSError, ValueError):
                    pass
                try:
                    log_file = os.path.join(directory, 'install.log')
                    size = os.path.getsize(log_file)
                    with open(log_file, 'rb') as stream:
                        stream.seek(max(0, size - 24000))
                        self._job['log'] = stream.read().decode('utf-8', 'replace')
                except OSError:
                    pass
                if self._job['status'] == 'running':
                    result_file = os.path.join(directory, 'result')
                    try:
                        code = Path(result_file).read_text(encoding='utf-8').strip()
                        ok = code == '0'
                        self._job['status'] = 'success' if ok else 'error'
                        self._job['message'] = ('安装完成，请重新检查并重启控制台' if ok
                                                else f'安装未完成（退出码 {code}），请查看日志后重试')
                    except OSError:
                        started = None
                        try:
                            started = int(Path(os.path.join(directory, 'started')).read_text().strip())
                        except (OSError, ValueError):
                            pass
                        alive = False
                        if started and started >= 2:
                            try:
                                os.kill(started, 0)
                                alive = True
                            except ProcessLookupError:
                                alive = False
                            except PermissionError:
                                alive = True
                        if not alive and (started is None and time.time() - self._started_at > 15
                                          or started is not None):
                            self._job['status'] = 'error'
                            self._job['message'] = '安装进程已退出，未收到完成结果，请查看日志后重新检查'
            return copy.deepcopy(self._job)

    @property
    def busy(self):
        with self._lock:
            return self._starting or self._job.get('status') == 'running'

    def install(self):
        with self._lock:
            if self._starting:
                raise FishosError('安装正在进行，请勿重复启动')
            if os.geteuid() == 0:
                raise FishosError('请以普通用户运行控制台，安装时由 sudo 单独提权')
            self._starting = True
        try:
            if self.state().get('status') == 'running':
                raise FishosError('安装正在进行，请勿重复启动')
            report = self.check()
            if not report.get('supported'):
                raise FishosError('自动安装仅支持 Ubuntu 22.04 amd64/arm64')
            actions = [item['action'] for item in report.get('items', [])
                       if item.get('status') == 'missing']
            if not actions:
                raise FishosError('环境检查已通过，无需安装')
            actions = sorted(set(actions),
                             key=lambda a: ENV_ACTION_ORDER.index(a)
                             if a in ENV_ACTION_ORDER else len(ENV_ACTION_ORDER))
            directory = tempfile.mkdtemp(prefix='fanmao-environment-')
            with self._lock:
                self._directory = directory
                self._started_at = time.time()
                self._job = {'status': 'running',
                             'message': '请在弹出的系统终端中完成 sudo 验证；可在此查看日志',
                             'log': '', 'logPath': os.path.join(directory, 'install.log')}
                try:
                    Path(self.control.data_dir).mkdir(parents=True, exist_ok=True)
                    marker = os.path.join(self.control.data_dir, 'environment-job')
                    Path(marker).write_text(directory, encoding='utf-8')
                    os.chmod(marker, 0o600)
                except OSError:
                    pass
            script = os.path.join(self.control.root, 'scripts', 'install-desktop-environment.sh')
            try:
                subprocess.Popen(['/usr/bin/x-terminal-emulator', '-e', '/bin/bash', script,
                                  directory, *actions], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
            except OSError as exc:
                with self._lock:
                    self._job['status'] = 'error'
                    self._job['message'] = (f'无法打开安装终端：{exc}；若缺少终端，'
                                            '请手动执行 sudo apt install xterm')
                raise FishosError(self._job['message'], 500) from exc
            return self.state()
        finally:
            with self._lock:
                self._starting = False


class FishosAgent:
    """常驻的 micro-ROS Agent 进程。

    与 fishos 文档推荐的外部 Agent 终端等价：端口 8888 空闲时由控制台自己启动并保持运行，
    fishos 桥接在 connect 时检测到端口已占用会复用（agent='external'），断开连接时不会关闭它，
    这样底盘的 micro-ROS 会话在多次连接/断开之间保持不变，里程计与雷达数据不会每次重连都丢失。
    Agent 的会话日志同时用于识别小车 IP（session established ... address: IP:port）。
    """

    ANSI = re.compile(r'\x1b\[[0-9;]*m')
    SESSION = re.compile(r'session (?:re-)?established.*?client_key:\s*(0x[0-9a-fA-F]+),\s*address:\s*([0-9.]+):([0-9]+)')

    def __init__(self, control, workspace, default_port=8888):
        self.control = control
        self.workspace = workspace
        self.default_port = default_port
        self._lock = threading.RLock()
        self._child = None
        self._external = False
        self._clients = {}
        self._session_ip = ''
        self._session_message = ''
        self._logs = deque(maxlen=30)

    @property
    def port(self):
        try:
            config = self.control.bridge.snapshot_state()['state'].get('config') or {}
            value = int(config.get('agentPort') or self.default_port)
            if 0 < value < 65536:
                return value
        except (TypeError, ValueError):
            pass
        return self.default_port

    def _port_busy(self, port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.bind(('0.0.0.0', port))
                return False
        except OSError:
            return True

    def _script(self):
        return os.path.join(self.workspace, 'bin', 'start-agent.sh')

    @staticmethod
    def _alive(child):
        return child is not None and getattr(child, 'poll', lambda: None)() is None

    def running(self):
        with self._lock:
            return self._alive(self._child)

    def snapshot(self):
        with self._lock:
            return {
                'running': self._alive(self._child),
                'external': self._external,
                'ip': self._session_ip,
                'message': self._session_message,
            }

    def start(self):
        with self._lock:
            if self._alive(self._child):
                return 'started'
            port = self.port
            if self._port_busy(port):
                self._external = True
                self._append_log(f'检测到端口 {port} 已有 Agent 在运行，复用现有服务')
                return 'external'
            script = self._script()
            if not os.path.isfile(script):
                self._external = False
                return 'failed'
            try:
                child = subprocess.Popen(
                    ['bash', script], cwd=self.workspace, stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                    encoding='utf-8', errors='replace', env=self.control._env(),
                    start_new_session=True)
            except OSError:
                self._external = False
                return 'failed'
            self._child = child
            self._external = False
            self._clients = {}
            self._session_ip = ''
            self._session_message = ''
            threading.Thread(target=self._read, args=(child,), name='fishos-agent-out', daemon=True).start()
            return 'started'

    def start_and_wait(self, timeout=5.0):
        status = self.start()
        if status != 'started':
            return status
        deadline = time.monotonic() + timeout
        port = self.port
        while time.monotonic() < deadline:
            with self._lock:
                child = self._child
            if child is None or child.poll() is not None:
                return 'failed'
            if self._port_busy(port):
                return 'started'
            time.sleep(0.04)
        # 自己启动的 Agent 没有及时绑定端口：清理后交由 fishos 桥接自行启动
        self.stop()
        return 'failed'

    def _append_log(self, message):
        self._logs.append(message)
        try:
            self.control.bridge._append_log(message)
        except Exception:
            pass

    def _read(self, child):
        try:
            for line in child.stdout:
                text = self.ANSI.sub('', line).strip()
                if not text:
                    continue
                self._append_log(f'[agent] {text}')
                match = self.SESSION.search(text)
                if not match:
                    continue
                client_key, address, port = match.group(1), match.group(2), match.group(3)
                try:
                    ip = str(ipaddress.IPv4Address(address))
                    if not 0 < int(port) < 65536:
                        continue
                except ValueError:
                    continue
                with self._lock:
                    if self._child is not child:
                        continue
                    if len(self._clients) < 64 or client_key in self._clients:
                        self._clients[client_key] = ip
                    peers = set(self._clients.values())
                    if len(peers) > 1:
                        self._session_ip = ''
                        self._session_message = '发现多个底盘通信地址，无法确定当前小车'
                    elif peers:
                        self._session_ip = next(iter(peers))
                        self._session_message = '已从 Agent 会话识别小车 IP（最近发现）'
                if len(peers) == 1:
                    self.control.bridge.remember_devices(robot_ip=next(iter(peers)))
        except Exception:  # pragma: no cover - 进程退出时的管道关闭
            pass

    def stop(self):
        with self._lock:
            child = self._child
            self._child = None
            self._external = False
        if self._alive(child) and callable(getattr(child, 'terminate', None)):
            # 独立会话进程组：bash/ros2 run 会再派生 micro_ros_agent 二进制，必须整组结束，避免残留占用 8888
            def signal_group(sig):
                try:
                    os.killpg(os.getpgid(child.pid), sig)
                except (ProcessLookupError, PermissionError, OSError, AttributeError):
                    try:
                        if sig == signal.SIGKILL:
                            child.kill()
                        else:
                            child.terminate()
                    except (OSError, AttributeError):
                        pass
            try:
                signal_group(signal.SIGTERM)
                if callable(getattr(child, 'wait', None)):
                    child.wait(timeout=2)
            except (subprocess.TimeoutExpired, OSError, AttributeError):
                signal_group(signal.SIGKILL)
            time.sleep(0.05)
            # 即使包装进程已退出，也清理可能残留的同组子进程
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError, OSError, AttributeError):
                pass

    def close(self):
        self.stop()


class _UnixHTTPConnection(http.client.HTTPConnection):
    """连接本机 Unix socket 上的 HTTP 服务（fanmao_camera.server）。"""

    def __init__(self, socket_path, timeout=7):
        super().__init__('localhost', timeout=timeout)
        self.socket_path = str(socket_path)

    def connect(self):
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect(self.socket_path)
        self.sock = sock


class FishosCamera:
    """前视摄像头预览：移植自 desktop_app camera-service / camera-worker。

    上游连接由 fishos supervisor 启动的 fanmao_camera.node 持有（本地 Unix socket /stream?ip=）；
    本类像一个桌面 worker：按 JPEG 起止标记切帧、统计 FPS、超时判定，并把最新帧提供给
    网页的 MJPEG 代理接口（`/api/robot/camera/stream`）。
    """

    FRAME_LIMIT = 1024 * 1024
    STALL_TIMEOUT_MS = 2000
    CONNECT_TIMEOUT_MS = 5000

    def __init__(self, control, socket_path):
        self.control = control
        self.socket_path = str(socket_path)
        self._cond = threading.Condition(threading.RLock())
        self._session = 0
        self._generation = 0
        self._status = 'idle'
        self._ip = ''
        self._message = ''
        self._fps = 0
        self._last_frame_at = None
        self._sequence = 0
        self._jpeg = None
        self._conn = None
        self._frames = deque(maxlen=120)
        self._closed = False

    def state(self):
        with self._cond:
            return {'session': self._session, 'status': self._status, 'ip': self._ip,
                    'message': self._message, 'fps': self._fps, 'lastFrameAt': self._last_frame_at}

    @staticmethod
    def validate_ip(ip):
        if not isinstance(ip, str) or not ip:
            raise FishosError('请先发现摄像头或配置有效的摄像头 IPv4 地址')
        try:
            address = ipaddress.IPv4Address(ip)
        except ValueError:
            raise FishosError('请先发现摄像头或配置有效的摄像头 IPv4 地址') from None
        first = int(ip.split('.')[0])
        if first in (0, 127) or first >= 224 or address.is_multicast or address.is_unspecified \
                or address.is_reserved or address.is_loopback:
            raise FishosError('摄像头地址无效')
        return str(address)

    @staticmethod
    def _close_conn(conn):
        if conn is None:
            return
        try:
            conn.close()
        except Exception:
            pass

    def _fail_locked(self, generation, message):
        """调用方需持有 self._cond。返回需要关闭的连接（可能在锁外关闭）。"""
        if generation != self._generation:
            return None
        self._generation += 1
        self._status = 'interrupted' if self._last_frame_at is not None else 'error'
        self._message = message
        self._fps = 0
        conn = self._conn
        self._conn = None
        self._cond.notify_all()
        return conn

    def start(self, ip):
        ip = self.validate_ip(ip)
        with self._cond:
            if self._closed:
                raise FishosError('摄像头服务已关闭', 503)
        self.stop()
        with self._cond:
            self._generation += 1
            generation = self._generation
            session = self._session
            started_ms = _now_ms()
            self._status = 'connecting'
            self._ip = ip
            self._message = '正在连接摄像头…'
            self._fps = 0
            self._last_frame_at = None
            self._frames.clear()
            self._sequence = 0
            self._jpeg = None
            threading.Thread(target=self._read_stream, args=(ip, generation),
                             name='fishos-camera', daemon=True).start()
            threading.Thread(target=self._watch, args=(generation, started_ms),
                             name='fishos-camera-watch', daemon=True).start()
            self._cond.notify_all()

    def stop(self):
        with self._cond:
            self._generation += 1
            self._session += 1
            self._status = 'idle'
            self._ip = ''
            self._message = ''
            self._fps = 0
            self._last_frame_at = None
            self._sequence = 0
            self._jpeg = None
            self._frames.clear()
            conn = self._conn
            self._conn = None
            self._cond.notify_all()
        self._close_conn(conn)

    def close(self):
        with self._cond:
            self._closed = True
        self.stop()

    def _watch(self, generation, started_ms):
        while True:
            time.sleep(0.25)
            close = None
            with self._cond:
                if generation != self._generation or self._status not in ('connecting', 'live'):
                    return
                now = _now_ms()
                base = self._last_frame_at if self._last_frame_at is not None else started_ms
                limit = self.STALL_TIMEOUT_MS if self._last_frame_at is not None else self.CONNECT_TIMEOUT_MS
                if now - base > limit:
                    message = ('画面已中断，请重连' if self._last_frame_at is not None
                               else '未收到有效画面，请检查摄像头并重连')
                    close = self._fail_locked(generation, message)
                else:
                    cutoff = time.monotonic() - 1.0
                    while self._frames and self._frames[0] < cutoff:
                        self._frames.popleft()
                    self._fps = len(self._frames)
            if close is not None:
                self._close_conn(close)
                return

    def _read_stream(self, ip, generation):
        conn = None
        try:
            conn = _UnixHTTPConnection(self.socket_path, timeout=5)
            conn.request('GET', '/stream?' + urllib.parse.urlencode({'ip': ip}))
            response = conn.getresponse()
            content_type = (response.getheader('Content-Type') or '').lower()
            if response.status != 200 or not content_type.startswith('multipart/x-mixed-replace'):
                body = b''
                try:
                    body = response.read(65536)
                except Exception:
                    pass
                detail = ''
                try:
                    parsed = json.loads(body.decode('utf-8', 'replace'))
                    if isinstance(parsed, dict) and parsed.get('error'):
                        detail = str(parsed['error'])
                except ValueError:
                    pass
                message = detail or (
                    f'摄像头未返回 MJPEG 视频流（HTTP {response.status}）' if response.status != 200
                    else '摄像头未返回 MJPEG 视频流')
                with self._cond:
                    pending = self._fail_locked(generation, message)
                self._close_conn(pending)
                return
            with self._cond:
                if generation != self._generation:
                    self._close_conn(conn)
                    return
                self._conn = conn
            buffer = bytearray()
            while True:
                with self._cond:
                    if generation != self._generation:
                        return
                try:
                    chunk = response.read1(8192)
                except (socket.timeout, TimeoutError):
                    with self._cond:
                        pending = self._fail_locked(generation, '摄像头连接超时，请检查网络并重连')
                    self._close_conn(pending)
                    return
                except (OSError, http.client.HTTPException):
                    with self._cond:
                        pending = self._fail_locked(generation, '摄像头视频连接中断，请重连')
                    self._close_conn(pending)
                    return
                if not chunk:
                    with self._cond:
                        pending = self._fail_locked(generation, '摄像头视频连接已结束，请重连')
                    self._close_conn(pending)
                    return
                buffer.extend(chunk)
                if len(buffer) > self.FRAME_LIMIT:
                    with self._cond:
                        pending = self._fail_locked(generation, '摄像头单帧过大或数据格式异常')
                    self._close_conn(pending)
                    return
                while True:
                    start = buffer.find(b'\xff\xd8')
                    if start < 0:
                        buffer = bytearray(buffer[-1:]) if buffer else bytearray()
                        break
                    if start > 0:
                        del buffer[:start]
                    end = buffer.find(b'\xff\xd9', 2)
                    if end < 0:
                        break
                    jpeg = bytes(buffer[:end + 2])
                    del buffer[:end + 2]
                    now_ms = _now_ms()
                    mono = time.monotonic()
                    with self._cond:
                        if generation != self._generation:
                            return
                        self._sequence += 1
                        self._jpeg = jpeg
                        self._last_frame_at = now_ms
                        self._status = 'live'
                        self._message = ''
                        self._frames.append(mono)
                        cutoff = mono - 1.0
                        while self._frames and self._frames[0] < cutoff:
                            self._frames.popleft()
                        self._fps = len(self._frames)
                        self._cond.notify_all()
        except (FileNotFoundError, ConnectionRefusedError):
            with self._cond:
                pending = self._fail_locked(generation, '摄像头服务未启动，请先启动设备服务')
            self._close_conn(pending)
        except (OSError, http.client.HTTPException):
            with self._cond:
                pending = self._fail_locked(generation, '无法连接摄像头服务，请重启设备服务')
            self._close_conn(pending)
        finally:
            with self._cond:
                if self._conn is conn:
                    self._conn = None
            self._close_conn(conn)

    def frames(self, session):
        """给 HTTP MJPEG 代理用的生成器：只发送最新帧，慢客户端会自动跳帧。"""
        last = 0
        while True:
            with self._cond:
                while True:
                    if self._session != session or self._status not in ('connecting', 'live'):
                        return
                    if self._jpeg is not None and self._sequence > last:
                        last = self._sequence
                        jpeg = self._jpeg
                        break
                    self._cond.wait(0.5)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: '
                   + str(len(jpeg)).encode() + b'\r\n\r\n' + jpeg + b'\r\n')


def _probe_camera(ip, port=80, timeout=0.45):
    """Verify a FishBotCamera /status endpoint without opening the video stream."""
    try:
        address = ipaddress.IPv4Address(ip)
        if not address.is_private or address.is_loopback or address.is_unspecified or address.is_multicast:
            return False
    except ValueError:
        return False
    connection = http.client.HTTPConnection(str(address), port, timeout=timeout)
    try:
        connection.request('GET', '/status')
        response = connection.getresponse()
        if response.status != 200:
            return False
        data = json.loads(response.read(16385))
        return (isinstance(data, dict)
                and all(type(data.get(key)) is int for key in ('framesize', 'quality', 'hmirror'))
                and data['hmirror'] in (0, 1)
                and ('vflip' not in data or (type(data['vflip']) is int and data['vflip'] in (0, 1))))
    except (OSError, ValueError, http.client.HTTPException):
        return False
    finally:
        try:
            connection.close()
        except Exception:
            pass


class FishosControl:
    """网页控制台访问 fishos-main 实车能力的统一入口。"""

    def __init__(self, cfg=None):
        self.options = _fishos_config(cfg)
        self.root = self.options['root']
        self.workspace = self.options['workspace']
        self.maps_dir = self.options['maps_dir']
        self.data_dir = self.options['data_dir']
        self.bridge = FishosBridge(self.options)
        self.agent = FishosAgent(self, self.workspace)
        self.camera = FishosCamera(self, self.options['camera_socket'])
        self.monitor = FishosMonitor(self)
        self.environment = FishosEnvironment(self)
        self._regions_lock = threading.Lock()
        self._allowed = set()
        self._saving = False
        self._backup_busy = False
        self._backup_preview = None
        self._scan_lock = threading.Lock()
        self._scan = {'running': False, 'message': '', 'cameraIp': '', 'finishedAt': 0.0}
        self._auto_scan_started = False
        self._net_lock = threading.Lock()
        self._local_ips_cache = (0.0, set())
        self._local_target_cache = {}

    # ---------------- 状态快照 ----------------

    def _env(self):
        return self.bridge._env()

    def availability(self):
        return self.bridge.availability()

    def snapshot_state(self):
        snap = self.bridge.snapshot_state()
        snap['camera'] = self.camera.state()
        self._merge_link_state(snap)
        self._merge_scan_state(snap)
        if snap.get('process') == 'ready' and not self._auto_scan_started:
            self._auto_scan_started = True
            config = (snap.get('state') or {}).get('config') or {}
            if not config.get('cameraIp'):
                LOG.debug('设备服务就绪且尚无摄像头地址，自动开始局域网摄像头扫描')
                self.start_camera_scan()
        return snap

    def _merge_scan_state(self, snap):
        config = (snap.get('state') or {}).get('config')
        if not isinstance(config, dict):
            return
        with self._scan_lock:
            scan = dict(self._scan)
        finished = scan.get('finishedAt') or 0.0
        fresh = scan.get('cameraIp') and time.monotonic() - finished < 120
        if fresh and config.get('cameraIpSource') != 'discovery':
            config['cameraIp'] = scan['cameraIp']
            config['cameraIpSource'] = 'discovery'
            if not config.get('discovering'):
                config['discoveryMessage'] = scan.get('message') or ''
        if scan.get('running'):
            if not config.get('discovering'):
                config['discovering'] = True
                if not config.get('discoveryMessage'):
                    config['discoveryMessage'] = scan.get('message') or '正在扫描局域网发现摄像头…'
        elif scan.get('message') and not config.get('cameraIp') and not config.get('discovering'):
            if not config.get('discoveryMessage'):
                config['discoveryMessage'] = scan['message']

    def ensure_agent(self):
        """连接设备前确保本机 micro-ROS Agent 已在端口 8888 上常驻（或复用已有外部 Agent）。"""
        status = self.agent.start_and_wait(5.0)
        if status == 'started':
            LOG.debug('常驻 micro-ROS Agent 已启动（端口 %s）', self.agent.port)
        elif status == 'external':
            LOG.debug('复用已运行的外部 micro-ROS Agent（端口 %s）', self.agent.port)
        else:
            LOG.warning('无法启动独立 Agent，将由 fishos 桥接自行启动')
        return status

    def _local_ipv4_addresses(self):
        with self._net_lock:
            stamp, values = self._local_ips_cache
            if time.monotonic() - stamp < 5.0:
                return values
        result = set()
        try:
            output = subprocess.run(['ip', '-j', '-4', 'addr', 'show', 'up'], capture_output=True,
                                    text=True, timeout=1.5)
            for link in json.loads(output.stdout or '[]'):
                for info in link.get('addr_info', []):
                    local = info.get('local')
                    if local:
                        result.add(local)
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
        with self._net_lock:
            self._local_ips_cache = (time.monotonic(), result)
        return result

    def _local_ip_for(self, target):
        try:
            address = ipaddress.IPv4Address(str(target))
        except ValueError:
            return ''
        if not address.is_private or address.is_loopback or address.is_multicast or address.is_unspecified:
            return ''
        with self._net_lock:
            cached = self._local_target_cache.get(str(address))
            if cached and time.monotonic() - cached[0] < 5.0:
                return cached[1]
        local = ''
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(0.2)
                sock.connect((str(address), 9))
                candidate = sock.getsockname()[0]
                if candidate and candidate != str(address):
                    parsed = ipaddress.IPv4Address(candidate)
                    if not parsed.is_loopback:
                        local = candidate
        except (OSError, ValueError):
            local = ''
        with self._net_lock:
            self._local_target_cache[str(address)] = (time.monotonic(), local)
        return local

    def _merge_link_state(self, snap):
        """在 fishos 桥接状态上补齐底盘连接信息。

        连接设备后 fishos 桥接会停止 UDP 发现并等待 Agent 会话，期间机器人地址会退回
        workspace 里可能过期的配置值（本机就存在配置 IP 恰好是电脑自身 IP 的情况），
        导致「电脑 IP」消失、里程计不可用。这里优先使用常驻 Agent 会话地址 / 已发现地址，
        并在缺失时用路由表重新计算本机应通告给底盘的 IP。
        """
        state = snap.get('state') or {}
        config = state.get('config')
        if not isinstance(config, dict):
            return
        cached = self.bridge.cached_devices()
        if config.get('robotIpSource') == 'discovery':
            discovered = FishosBridge._valid_device_ip(config.get('robotIp'))
            if discovered:
                self.bridge.remember_devices(robot_ip=discovered)
        agent = self.agent.snapshot()
        agent_ip = FishosBridge._valid_device_ip(agent.get('ip'))
        if agent_ip:
            self.bridge.remember_devices(robot_ip=agent_ip)
            config['robotIp'] = agent_ip
            config['robotIpSource'] = 'discovery'
            config['robotDiscoveryMessage'] = agent.get('message') or '已从 Agent 会话识别小车 IP（最近发现）'
        else:
            local_ips = self._local_ipv4_addresses()
            current = FishosBridge._valid_device_ip(config.get('robotIp'))
            message_text = str(config.get('robotDiscoveryMessage') or '')
            if (not current or current in local_ips) and cached.get('robotIp') \
                    and cached['robotIp'] not in local_ips:
                config['robotIp'] = cached['robotIp']
                config['robotIpSource'] = 'cached'
                config['robotDiscoveryMessage'] = '已沿用上次发现的底盘 IP'
            elif config.get('robotIpSource') == 'cached' and '端口已占用' in message_text:
                config['robotDiscoveryMessage'] = '已沿用上次发现的底盘 IP'
            if agent.get('message') and not agent_ip:
                config['robotDiscoveryMessage'] = agent['message']
        if not config.get('localIp'):
            target = FishosBridge._valid_device_ip(config.get('robotIp'))
            local_ips = self._local_ipv4_addresses()
            if target and target not in local_ips:
                local = self._local_ip_for(target)
                if local:
                    config['localIp'] = local

    # ---------------- 稳定的设备地址发现 ----------------

    def start_camera_scan(self):
        """后台扫描本机所在的 /24 局域网，验证并记住 FishBotCamera /status 地址。"""
        with self._scan_lock:
            if self._scan.get('running'):
                return False
            self._scan = {'running': True, 'message': '正在扫描局域网发现摄像头…',
                          'cameraIp': '', 'finishedAt': 0.0}
        threading.Thread(target=self._camera_scan_worker, name='fishos-camera-scan', daemon=True).start()
        return True

    def _camera_scan_worker(self):
        try:
            ip, message = self._scan_camera_network()
        except Exception as exc:  # pragma: no cover - 防御性
            LOG.exception('Camera LAN scan failed')
            ip, message = '', f'摄像头局域网扫描失败：{exc}'
        if ip:
            self.bridge.remember_devices(camera_ip=ip)
        with self._scan_lock:
            self._scan = {'running': False, 'message': message, 'cameraIp': ip,
                          'finishedAt': time.monotonic()}

    @staticmethod
    def _lan_scan_targets(config):
        """Return candidate IPv4 addresses (known ARP peers first, then /24 hosts)."""
        networks = []
        own = set()

        def add_network(ip):
            try:
                address = ipaddress.IPv4Address(str(ip))
            except ValueError:
                return
            if (not address.is_private or address.is_loopback or address.is_link_local
                    or address.is_multicast or address.is_unspecified or address.is_reserved):
                return
            network = ipaddress.IPv4Network(f'{address}/24', strict=False)
            if network not in networks and len(networks) < 2:
                networks.append(network)

        for key in ('robotIp', 'cameraIp', 'lidarIp'):
            add_network((config or {}).get(key))
        try:
            result = subprocess.run(['ip', '-j', '-4', 'addr', 'show', 'up'], capture_output=True,
                                    text=True, timeout=1.5)
            for link in json.loads(result.stdout or '[]'):
                for info in link.get('addr_info', []):
                    local = info.get('local')
                    own.add(local)
                    add_network(local)
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
        targets = []
        try:
            for line in Path('/proc/net/arp').read_text().splitlines()[1:]:
                fields = line.split()
                if len(fields) >= 4 and fields[3] != '00:00:00:00:00:00':
                    ip = FishosBridge._valid_device_ip(fields[0])
                    if ip and ip not in own and ip not in targets:
                        targets.append(ip)
        except OSError:
            pass
        for network in networks:
            for host in network.hosts():
                ip = str(host)
                if ip in own or ip in targets:
                    continue
                targets.append(ip)
                if len(targets) >= 600:
                    break
            if len(targets) >= 600:
                break
        return targets

    def _scan_camera_network(self):
        config = self.bridge.snapshot_state()['state'].get('config') or {}
        targets = self._lan_scan_targets(config)
        found = []
        if not targets:
            return '', '未找到可扫描的局域网地址段，请确认电脑已连接局域网'
        workers = min(64, max(8, len(targets)))
        with ThreadPoolExecutor(max_workers=workers, thread_name_prefix='camera-scan') as pool:
            futures = {pool.submit(_probe_camera, ip): ip for ip in targets}
            for future in as_completed(futures):
                try:
                    if future.result():
                        ip = futures[future]
                        if ip not in found:
                            found.append(ip)
                        if len(found) >= 2:
                            break
                except Exception:
                    continue
        if len(found) == 1:
            return found[0], '已通过局域网扫描发现摄像头 IP'
        if len(found) > 1:
            return '', '发现多台摄像头，请配置指定 IP'
        return '', '未通过局域网扫描发现摄像头，请确认摄像头已联网并与电脑处于同一局域网'



    def snapshot(self):
        snap = self.snapshot_state()
        snap['map'] = self.bridge.current_map()
        return snap

    def current_map(self):
        return self.bridge.current_map()

    def map_seq(self):
        return self.bridge.map_seq()

    def start_bridge(self):
        self.bridge.start()
        return self.snapshot()

    def stop_bridge(self):
        try:
            self.camera.stop()
        except Exception:
            LOG.exception('Stopping fishos camera failed')
        self.monitor.stop()
        self.bridge.stop_bridge()
        self._auto_scan_started = False
        with self._scan_lock:
            self._scan = {'running': False, 'message': '', 'cameraIp': '', 'finishedAt': 0.0}
        return self.snapshot()

    def shutdown(self):
        try:
            self.camera.close()
        except Exception:
            LOG.exception('Stopping fishos camera failed')
        try:
            self.monitor.stop()
        except Exception:
            LOG.exception('Stopping fishos monitor failed')
        try:
            self.bridge.shutdown()
        except Exception:
            LOG.exception('Stopping fishos bridge failed')
        try:
            self.agent.close()
        except Exception:
            LOG.exception('Stopping fishos agent failed')

    # ---------------- 离线工具 ----------------

    def _tool(self, script, payload, timeout=30, max_output=32 * 1024 * 1024, unavailable='服务'):
        path = os.path.join(self.root, 'tools', script)
        if not os.path.isfile(path):
            raise FishosError(f'缺少 fishos 工具脚本：{path}', 503, 'fishos_unavailable')
        try:
            result = subprocess.run(['bash', path], input=json.dumps(payload, ensure_ascii=False),
                                    cwd=self.root, capture_output=True, text=True, timeout=timeout,
                                    encoding='utf-8', errors='replace', env=self._env())
        except subprocess.TimeoutExpired as exc:
            raise FishosError(f'{unavailable}操作超时', 504) from exc
        except OSError as exc:
            raise FishosError(f'{unavailable}不可用：{exc}', 503, 'fishos_unavailable') from exc
        if len(result.stdout) > max_output:
            raise FishosError(f'{unavailable}返回数据过大', 502)
        try:
            response = json.loads(result.stdout)
        except ValueError as exc:
            raise FishosError(f'{unavailable}不可用，请检查 Python3、python3-yaml 和 python3-pil',
                              503, 'fishos_unavailable') from exc
        if not isinstance(response, dict):
            raise FishosError(f'{unavailable}返回格式错误', 502)
        if response.get('error'):
            raise FishosError(str(response['error']))
        if result.returncode != 0:
            raise FishosError(f'{unavailable}执行失败（{result.returncode}）', 502)
        return response.get('result')

    # ---------------- 区域文件（fanmao_navigation.region_store） ----------------

    def _allow(self, path):
        self._allowed.add(str(Path(path).expanduser().resolve()))

    def require_allowed(self, path):
        if not isinstance(path, str):
            raise FishosError('请先选择地图')
        resolved = str(Path(path).expanduser().resolve())
        if resolved not in self._allowed:
            raise FishosError('请先选择地图')
        return resolved

    def list_maps(self):
        maps = self._tool('run-region-store.sh', {'method': 'list', 'directory': self.maps_dir},
                          unavailable='区域文件服务')
        if not isinstance(maps, list):
            raise FishosError('区域文件服务返回格式错误', 502)
        for entry in maps:
            if isinstance(entry, dict) and isinstance(entry.get('path'), str):
                self._allow(entry['path'])
        return maps

    def allow_map(self, path):
        if not isinstance(path, str) or not path or len(path) > 4096 or '\x00' in path:
            raise FishosError('地图路径无效')
        resolved = Path(path).expanduser()
        if resolved.suffix.lower() not in ('.yaml', '.yml') or not resolved.is_file():
            raise FishosError('请选择存在的 YAML 地图文件')
        self._allow(resolved)
        return str(resolved.resolve())

    def load_regions(self, path):
        path = self.require_allowed(path)
        document = self._tool('run-region-store.sh', {'method': 'load', 'path': path},
                              unavailable='区域文件服务')
        if not isinstance(document, dict):
            raise FishosError('区域文件服务返回格式错误', 502)
        if isinstance(document.get('path'), str):
            self._allow(document['path'])
        return document

    def save_regions(self, document):
        if not isinstance(document, dict) or not isinstance(document.get('path'), str):
            raise FishosError('地图尚未打开')
        path = self.require_allowed(document['path'])
        if len(json.dumps(document, ensure_ascii=False)) > 1_000_000:
            raise FishosError('区域数据过大')
        with self._regions_lock:
            if self._saving:
                raise FishosError('区域正在保存，请稍候', 409)
            self._saving = True
        try:
            payload = {**document, 'path': path, 'method': 'save'}
            return self._tool('run-region-store.sh', payload, unavailable='区域文件服务')
        finally:
            with self._regions_lock:
                self._saving = False

    # ---------------- 地图与路线备份（fanmao_navigation.backup） ----------------

    def _backup_call(self, payload):
        with self._regions_lock:
            if self._backup_busy:
                raise FishosError('备份或恢复正在进行，请稍候', 409)
            self._backup_busy = True
        try:
            return self._tool('run-map-backup.sh', payload, timeout=180, max_output=8 * 1024 * 1024,
                              unavailable='备份服务')
        finally:
            with self._regions_lock:
                self._backup_busy = False

    def backup_export(self, paths, routes, destination):
        if not isinstance(paths, list) or not 1 <= len(paths) <= 100:
            raise FishosError('请选择 1～100 张地图')
        paths = [self.require_allowed(p) for p in paths]
        if not isinstance(routes, list) or len(json.dumps(routes, ensure_ascii=False)) > 2_000_000:
            raise FishosError('路线数据过多或格式无效')
        if not isinstance(destination, str) or not destination.endswith('.zip'):
            raise FishosError('请填写以 .zip 结尾的备份文件路径')
        return self._backup_call({'method': 'export', 'paths': paths, 'routes': routes,
                                  'destination': os.path.expanduser(destination)})

    def backup_inspect(self, path):
        if not isinstance(path, str) or not path:
            raise FishosError('请选择备份文件')
        result = self._backup_call({'method': 'preview', 'path': os.path.expanduser(path)})
        if not isinstance(result, dict) or 'digest' not in result:
            raise FishosError('备份服务返回格式错误', 502)
        digest = result.pop('digest')
        token = secrets.token_hex(16)
        self._backup_preview = {'token': token, 'path': os.path.expanduser(path), 'digest': digest}
        return {**result, 'token': token, 'filename': path}

    def backup_restore(self, token):
        selected = self._backup_preview
        if not selected or not isinstance(token, str) or selected['token'] != token:
            raise FishosError('请重新选择并预览备份文件')
        result = self._backup_call({'method': 'restore', 'path': selected['path'],
                                    'digest': selected['digest'], 'directory': self.maps_dir})
        self._backup_preview = None
        if isinstance(result, dict):
            for path in result.get('maps') or []:
                if isinstance(path, str):
                    self._allow(path)
        return result
