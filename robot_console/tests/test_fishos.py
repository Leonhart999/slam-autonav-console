"""fishos-main 适配层测试：用假的 tools 脚本验证进程协议、心跳、看门狗和工具封装，不依赖 ROS。"""
import json
import os
from pathlib import Path
import sys
import textwrap
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import fishos
from robot_console.fishos import FishosControl, FishosError, initial_robot_state

FAKE_BRIDGE = textwrap.dedent('''\
    import json, sys, threading, time
    protocol = %(protocol)r
    log_path = %(log)r
    ready = dict(protocol['state'], bridge='ready')
    def emit(kind, **data):
        print(json.dumps({'type': kind, **data}), flush=True)
    def log(method):
        with open(log_path, 'a') as f:
            f.write(method + '\\n')
    def loop():
        n = 0
        while True:
            time.sleep(0.05)
            n += 1
            if n %% 2 == 0:
                emit('state', state=ready)
    threading.Thread(target=loop, daemon=True).start()
    emit('state', state=ready)
    for line in sys.stdin:
        request = json.loads(line)
        method, params, rid = request.get('method'), request.get('params') or {}, request.get('id')
        log(method)
        result = None
        error = None
        if method == 'connect':
            protocol['calls'].append('connect')
        elif method == 'arm':
            result = 'a' * 32
        elif method == 'mapping.start':
            emit('map', map={'revision': 1, 'contentId': 'x', 'width': 2, 'height': 2,
                             'resolution': 0.1, 'origin': {'x': 0, 'y': 0, 'yaw': 0}, 'image': 'data:'})
        elif method == 'mapping.save':
            result = {'name': params['name'], 'path': '/tmp/map', 'savedAt': 'now', 'contentId': 'c'}
        elif method == 'navigation.goal':
            result = 'task-1'
        elif method == 'diagnostics.get-incident':
            result = {'id': params['id'], 'time': 1, 'task': {}, 'snapshot': {}, 'timeline': []}
        elif method == 'chassis-config.read':
            result = {'success': True, 'key': params['key'], 'value': '1', 'restartRequired': False, 'message': ''}
        elif method == 'stop' and params == {}:
            pass
        elif method == 'devices.discover':
            result = None
        elif method == 'shutdown':
            break
        if rid is not None:
            emit('reply', id=rid, result=result, error=error)
    ''')

FAKE_REGION = textwrap.dedent('''\
    import json, sys
    request = json.loads(sys.stdin.read())
    method = request['method']
    if method == 'list':
        print(json.dumps({'result': [{'path': '/maps/a.yaml', 'name': 'a.yaml', 'modified': 1}]}))
    elif method == 'load':
        if not request['path'].endswith('a.yaml'):
            print(json.dumps({'error': '未知地图'}))
            sys.exit(1)
        print(json.dumps({'result': {'path': request['path'], 'regionsPath': '/maps/a.regions.json',
                                     'mapRevision': 'm1', 'revision': 'missing', 'mapSignature': 's',
                                     'frame': {'revision': 0, 'contentId': 'c', 'width': 2, 'height': 2,
                                               'resolution': 0.1, 'origin': {'x': 0, 'y': 0, 'yaw': 0},
                                               'image': 'data:'},
                                     'regions': [], 'issues': []}}))
    elif method == 'save':
        print(json.dumps({'result': {'path': request['path'], 'regionsPath': '/maps/a.regions.json',
                                     'mapRevision': request['mapRevision'], 'revision': 'r2',
                                     'mapSignature': 's', 'frame': {'revision': 0, 'contentId': 'c',
                                     'width': 2, 'height': 2, 'resolution': 0.1,
                                     'origin': {'x': 0, 'y': 0, 'yaw': 0}, 'image': 'data:'},
                                     'regions': request['regions'], 'issues': []}}))
    ''')


def make_root(tmp_path, protocol=None, with_workspace=True):
    root = tmp_path / 'fishos'
    (root / 'tools').mkdir(parents=True)
    log = tmp_path / 'calls.log'
    script = root / 'tools' / 'fake_bridge.py'
    script.write_text(FAKE_BRIDGE % {'protocol': protocol if protocol is not None else {'state': {}, 'calls': []},
                                     'log': str(log)})
    launcher = root / 'tools' / 'run-backend.sh'
    launcher.write_text(f'#!/usr/bin/env bash\nexec /usr/bin/python3 {script}\n')
    launcher.chmod(0o755)
    region_py = root / 'tools' / 'fake_region.py'
    region_py.write_text(FAKE_REGION)
    region = root / 'tools' / 'run-region-store.sh'
    region.write_text(f'#!/usr/bin/env bash\nexec /usr/bin/python3 {region_py}\n')
    region.chmod(0o755)
    if with_workspace:
        (tmp_path / 'fishbot_ws' / 'bin').mkdir(parents=True)
        (tmp_path / 'fishbot_ws' / 'bin' / 'env.sh').write_text('# env\n')
    cfg = {'fishos': {'root': str(root), 'workspace': str(tmp_path / 'fishbot_ws'),
                      'maps_dir': str(tmp_path / 'maps'), 'data_dir': str(tmp_path / 'data')}}
    return cfg, log


def wait_for(predicate, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return False


def test_bridge_protocol_heartbeat_and_map(tmp_path):
    cfg, log = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        snap = control.start_bridge()
        assert snap['process'] == 'starting'
        control.bridge.wait_ready(5)
        assert control.bridge.snapshot_state()['state']['bridge'] == 'ready'

        control.bridge.connect()
        session = control.bridge.arm()
        assert session == 'a' * 32
        now = fishos._now_ms()
        assert control.bridge.drive({'session': session, 'sequence': 0, 'linear': 0.05,
                                     'angular': 0.0, 'sentAt': now}) is True
        # 不合法（超过线速度上限 / 过期时间戳）会让桥接立即停止
        assert control.bridge.drive({'session': session, 'sequence': 1, 'linear': 0.5,
                                     'angular': 0.0, 'sentAt': now}) is False
        assert control.bridge.drive({'session': session, 'sequence': 2, 'linear': 0.05,
                                     'angular': 0.0, 'sentAt': now - 5000}) is False

        control.bridge.start_mapping(False)
        assert wait_for(lambda: control.current_map() is not None)
        assert control.current_map()['revision'] == 1
        saved = control.bridge.save_map('测试地图')
        assert saved['name'] == '测试地图'
        assert control.bridge.send_goal({'path': '/maps/a.yaml', 'mapRevision': 'm1'}) == 'task-1'
        incident = control.bridge.get_incident('task-9')
        assert incident['id'] == 'task-9'
        result = control.bridge.read_chassis_parameter('pid_kp')
        assert result['key'] == 'pid_kp'
        with pytest.raises(FishosError):
            control.bridge.read_chassis_parameter('not_a_key')

        # 心跳线程会在每 0.3 s 发 navigation.heartbeat（fishos 导航依赖它保持会话）
        assert wait_for(lambda: 'navigation.heartbeat' in log.read_text().splitlines(), 3)
        calls = log.read_text().splitlines()
        assert 'connect' in calls and 'drive' in calls
    finally:
        control.shutdown()
    assert control.bridge.snapshot_state()['process'] == 'stopped'
    assert control.current_map() is None


def test_unavailable_root_is_reported_without_spawning(tmp_path):
    control = FishosControl({'fishos': {'root': str(tmp_path / 'missing'),
                                        'workspace': str(tmp_path / 'ws')}})
    snap = control.snapshot()
    assert snap['available']['ok'] is False
    assert any('fishos 目录不存在' in item for item in snap['available']['missing'])
    with pytest.raises(FishosError) as err:
        control.start_bridge()
    assert err.value.code == 'fishos_unavailable'
    assert err.value.status == 503
    control.shutdown()


def test_watchdog_locks_output_when_bridge_stops_emitting_state(tmp_path, monkeypatch):
    monkeypatch.setattr(fishos, 'HEARTBEAT_INTERVAL', 0.05)
    monkeypatch.setattr(fishos, 'STATE_TIMEOUT_STARTING', 0.3)
    monkeypatch.setattr(fishos, 'STATE_TIMEOUT_READY', 0.3)
    root = tmp_path / 'fishos'
    (root / 'tools').mkdir(parents=True)
    script = root / 'tools' / 'silent.py'
    script.write_text(textwrap.dedent('''\
        import json, sys, time
        print(json.dumps({'type': 'state', 'state': {'bridge': 'ready', 'connected': True,
            'logs': [], 'mapping': {'status': 'idle'}, 'navigation': {'status': 'idle'},
            'odom': {'fresh': True}, 'scan': {'fresh': True}}}), flush=True)
        for line in sys.stdin:
            if 'shutdown' in line:
                break
        '''))
    launcher = root / 'tools' / 'run-backend.sh'
    launcher.write_text(f'#!/usr/bin/env bash\nexec /usr/bin/python3 {script}\n')
    (tmp_path / 'fishbot_ws' / 'bin').mkdir(parents=True)
    (tmp_path / 'fishbot_ws' / 'bin' / 'env.sh').write_text('# env\n')
    control = FishosControl({'fishos': {'root': str(root), 'workspace': str(tmp_path / 'fishbot_ws')}})
    try:
        control.start_bridge()
        control.bridge.wait_ready(5)
        assert wait_for(lambda: control.bridge.snapshot_state()['state']['bridge'] == 'error', 3)
        snap = control.bridge.snapshot_state()
        assert snap['process'] == 'error'
        assert '无响应' in snap['state']['blockReason']
        assert snap['state']['armed'] is False
        assert snap['state']['connected'] is False
    finally:
        control.shutdown()


def test_regions_tool_and_allowlist(tmp_path):
    cfg, _ = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        maps = control.list_maps()
        assert maps[0]['name'] == 'a.yaml'
        document = control.load_regions('/maps/a.yaml')
        assert document['revision'] == 'missing'
        saved = control.save_regions({'path': '/maps/a.yaml', 'mapRevision': 'm1',
                                      'revision': 'missing', 'regions': []})
        assert saved['revision'] == 'r2'
        with pytest.raises(FishosError):
            control.load_regions('/maps/other.yaml')
        with pytest.raises(FishosError):
            control.allow_map('/maps/missing.yaml')
    finally:
        control.shutdown()


def test_initial_state_shape_matches_desktop_contract():
    state = initial_robot_state()
    for key in ('bridge', 'connected', 'odom', 'scan', 'armed', 'mapping', 'navigation', 'logs'):
        assert key in state
    assert state['mapping']['status'] == 'idle'
    assert state['navigation']['history'] == []


class _UnixCameraServer:
    """测试用的最小 fanmao_camera 本地 socket 服务：按 /stream?ip= 返回 MJPEG。"""

    def __init__(self, path, jpeg=b'\xff\xd8TESTJPEG\xff\xd9'):
        import http.server
        import socketserver
        import threading
        import time
        from urllib.parse import urlsplit

        self.path = path
        self.jpeg = jpeg
        self.requests = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                url = urlsplit(self.path)
                outer.requests.append((url.path, self.path))
                if url.path != '/stream':
                    self.send_response(404); self.end_headers(); return
                self.send_response(200)
                self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
                self.end_headers()
                try:
                    while True:
                        self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: '
                                         + str(len(outer.jpeg)).encode() + b'\r\n\r\n' + outer.jpeg + b'\r\n')
                        self.wfile.flush()
                        time.sleep(0.03)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

        class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
            daemon_threads = True

        if Path(path).exists():
            Path(path).unlink()
        self.server = Server(str(path), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        try:
            Path(self.path).unlink()
        except OSError:
            pass


def test_camera_preview_stream_and_validation(tmp_path):
    from robot_console.fishos import FishosCamera
    socket_path = tmp_path / 'camera-0.sock'
    server = _UnixCameraServer(socket_path)
    camera = FishosCamera(None, socket_path)
    try:
        camera.start('192.168.1.20')
        assert wait_for(lambda: camera.state()['status'] == 'live', 3)
        state = camera.state()
        assert state['ip'] == '192.168.1.20'
        assert state['lastFrameAt'] is not None
        assert state['fps'] >= 1
        frame = next(camera.frames(state['session']))
        assert b'image/jpeg' in frame and b'\xff\xd8TESTJPEG\xff\xd9' in frame
        assert server.requests[0][0] == '/stream'
        assert 'ip=192.168.1.20' in server.requests[0][1]

        # 非法地址与回环/组播地址被拒绝（与 desktop_app CameraService / hub 一致）
        for bad in ('', 'not-an-ip', '127.0.0.1', '0.0.0.0', '239.1.2.3', '255.255.255.255'):
            with pytest.raises(FishosError):
                camera.start(bad)

        session = camera.state()['session']
        camera.stop()
        stopped = camera.state()
        assert stopped['status'] == 'idle' and stopped['session'] == session + 1
        # 停止后原来订阅的帧流立即结束
        assert list(camera.frames(session)) == []
    finally:
        camera.close()
        server.close()


def test_camera_reports_missing_service(tmp_path):
    from robot_console.fishos import FishosCamera
    camera = FishosCamera(None, tmp_path / 'missing.sock')
    try:
        camera.start('192.168.1.20')
        assert wait_for(lambda: camera.state()['status'] == 'error', 3)
        assert '摄像头服务未启动' in camera.state()['message']
        assert camera.state()['fps'] == 0
    finally:
        camera.close()


CACHED_STATE = {
    'bridge': 'ready', 'connected': False,
    'config': {'robotIp': '192.168.10.108', 'cameraIp': '', 'cameraIpSource': 'unknown',
               'lidarIp': '', 'lidarIpSource': 'unknown', 'discovering': False, 'discoveryMessage': ''},
    'logs': [], 'mapping': {'status': 'idle'}, 'navigation': {'status': 'idle'},
    'odom': {'fresh': False}, 'scan': {'fresh': False},
}


def test_device_cache_survives_restart_and_merges_into_state(tmp_path):
    cfg, _ = make_root(tmp_path, protocol={'state': CACHED_STATE, 'calls': []})
    control = FishosControl(cfg)
    again = None
    try:
        assert control.bridge.remember_devices(camera_ip='192.168.10.105', lidar_ip='192.168.10.106')
        cache_file = Path(cfg['fishos']['data_dir']) / 'console-devices.json'
        assert json.loads(cache_file.read_text()) == {'cameraIp': '192.168.10.105', 'lidarIp': '192.168.10.106'}
        assert oct(cache_file.stat().st_mode & 0o777) == '0o600'
        env = control.bridge._env()
        assert env['FISHBOT_CAMERA_IP'] == '192.168.10.105'
        assert env['FISHBOT_LIDAR_IP'] == '192.168.10.106'

        again = FishosControl(cfg)
        assert again.bridge.cached_devices() == {'cameraIp': '192.168.10.105', 'lidarIp': '192.168.10.106'}

        control.start_bridge()
        control.bridge.wait_ready(5)
        config = control.snapshot_state()['state']['config']
        assert config['cameraIp'] == '192.168.10.105' and config['cameraIpSource'] == 'cached'
        assert config['lidarIp'] == '192.168.10.106' and config['lidarIpSource'] == 'cached'
        # 无效地址不会被缓存
        assert control.bridge.remember_devices(camera_ip='127.0.0.1', lidar_ip='bad') is False
        assert control.bridge.cached_devices()['cameraIp'] == '192.168.10.105'
    finally:
        if again is not None:
            again.shutdown()
        control.shutdown()


def test_lan_scan_updates_cache_and_merges_camera_ip(tmp_path, monkeypatch):
    import threading
    cfg, _ = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        monkeypatch.setattr(control, '_scan_camera_network',
                            lambda: ('192.168.10.105', '已通过局域网扫描发现摄像头 IP'))
        original = control._camera_scan_worker
        done = threading.Event()
        monkeypatch.setattr(control, '_camera_scan_worker',
                            lambda: (original(), done.set()))
        assert control.start_camera_scan() is True
        assert control.start_camera_scan() is False       # 扫描进行中不重复启动
        assert done.wait(3)
        assert control.bridge.cached_devices()['cameraIp'] == '192.168.10.105'
        snap = {'state': {'config': {'cameraIp': '', 'cameraIpSource': 'unknown',
                                     'discovering': False, 'discoveryMessage': ''}}}
        control._merge_scan_state(snap)
        config = snap['state']['config']
        assert config['cameraIp'] == '192.168.10.105'
        assert config['cameraIpSource'] == 'discovery'
        assert '扫描' in config['discoveryMessage']
        # 同一扫描结果不会覆盖 fishos 自己发现的新地址
        snap2 = {'state': {'config': {'cameraIp': '192.168.10.120',
                                      'cameraIpSource': 'discovery', 'discovering': False}}}
        control._merge_scan_state(snap2)
        assert snap2['state']['config']['cameraIp'] == '192.168.10.120'
    finally:
        control.shutdown()


def test_lan_scan_targets_include_private_subnet_hosts(tmp_path):
    control = FishosControl({'fishos': {'root': str(tmp_path / 'x'), 'workspace': str(tmp_path / 'w')}})
    targets = control._lan_scan_targets({'robotIp': '192.168.10.109', 'cameraIp': '', 'lidarIp': ''})
    assert '192.168.10.105' in targets
    assert '192.168.10.1' in targets and '192.168.10.254' in targets
    assert '192.168.10.255' not in targets
    assert len(targets) <= 600


def test_agent_session_log_identifies_robot_ip(tmp_path):
    from types import SimpleNamespace
    cfg, _ = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        agent = control.agent
        child = SimpleNamespace(stdout=[
            '\x1b[32m[1797706378] info | Root.cpp | set_verbose_level | logger setup\x1b[0m\n',
            '[1797706378] info | session established | client_key: 0x12345678, address: 192.168.10.109:8888\n',
        ])
        agent._child = child
        agent._read(child)
        snap = agent.snapshot()
        assert snap['ip'] == '192.168.10.109'
        assert 'Agent 会话' in snap['message']
        assert control.bridge.cached_devices()['robotIp'] == '192.168.10.109'
        # 重新建立会话到新地址时更新
        child2 = SimpleNamespace(stdout=[
            '[1797706400] info | session re-established | client_key: 0x12345678, address: 192.168.10.120:9999\n'])
        agent._child = child2
        agent._read(child2)
        assert agent.snapshot()['ip'] == '192.168.10.120'
        assert control.bridge.cached_devices()['robotIp'] == '192.168.10.120'
    finally:
        control.shutdown()


def test_link_state_restores_robot_and_local_ip_after_connect(tmp_path, monkeypatch):
    cfg, _ = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        # 先模拟“发现 IP”阶段学到的底盘地址（真实底盘 192.168.10.109，而 workspace 配置误写成电脑 IP .108）
        control.bridge.remember_devices(robot_ip='192.168.10.109')
        monkeypatch.setattr(control, '_local_ipv4_addresses', lambda: {'192.168.10.108'})
        monkeypatch.setattr(control, '_local_ip_for', lambda target: '192.168.10.108' if target == '192.168.10.109' else '')
        snap = {'state': {'config': {
            'robotIp': '192.168.10.108', 'robotIpSource': 'config', 'localIp': '',
            'robotDiscoveryMessage': '正在等待底盘连接 Agent，连接后自动识别小车 IP',
        }}}
        control._merge_link_state(snap)
        config = snap['state']['config']
        assert config['robotIp'] == '192.168.10.109'
        assert config['robotIpSource'] == 'cached'
        assert config['localIp'] == '192.168.10.108'
        assert '上次发现' in config['robotDiscoveryMessage']
        # 常驻 Agent 报告会话地址时优先使用实时会话地址
        monkeypatch.setattr(control.agent, 'snapshot',
                            lambda: {'running': True, 'external': False, 'ip': '192.168.10.111',
                                     'message': '已从 Agent 会话识别小车 IP（最近发现）'})
        monkeypatch.setattr(control, '_local_ip_for', lambda target: '192.168.10.108' if target == '192.168.10.111' else '')
        snap2 = {'state': {'config': {'robotIp': '192.168.10.108', 'robotIpSource': 'config',
                                      'localIp': '', 'robotDiscoveryMessage': ''}}}
        control._merge_link_state(snap2)
        c2 = snap2['state']['config']
        assert c2['robotIp'] == '192.168.10.111' and c2['robotIpSource'] == 'discovery'
        assert c2['localIp'] == '192.168.10.108'
    finally:
        control.shutdown()


def test_merge_scan_skips_discovery_override_when_bridge_already_discovered(tmp_path):
    cfg, _ = make_root(tmp_path)
    control = FishosControl(cfg)
    try:
        with control._scan_lock:
            control._scan = {'running': False, 'message': '已通过局域网扫描发现摄像头 IP',
                             'cameraIp': '192.168.10.105', 'finishedAt': __import__('time').monotonic()}
        snap = {'state': {'config': {'cameraIp': '192.168.10.120', 'cameraIpSource': 'discovery',
                                      'discovering': False}}}
        control._merge_scan_state(snap)
        assert snap['state']['config']['cameraIp'] == '192.168.10.120'
    finally:
        control.shutdown()
