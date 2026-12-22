"""实车控制路由与 WebSocket 数据流的测试（使用假适配层，不启动 fishos 进程）。"""
from pathlib import Path
import sys
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import server
from robot_console.fishos import FishosError, FishosControl, initial_robot_state
from robot_console.robot_routes import register_robot_routes


class FakeBridge:
    def __init__(self):
        self.calls = []

    def cached_devices(self):
        return {}

    def __getattr__(self, name):
        def call(*args, **kwargs):
            self.calls.append((name, args, kwargs))
            if name == 'arm':
                return 'b' * 32
            if name == 'save_map':
                if args[0] == 'bad':
                    raise FishosError('地图名称已存在')
                return {'name': args[0], 'path': '/maps/x', 'savedAt': 'now', 'contentId': 'c'}
            if name == 'send_goal':
                return 'task-42'
            if name == 'drive':
                return bool(args[0].get('session'))
            if name == 'start_navigation':
                return None
            if name == 'read_chassis_parameter':
                return {'success': True, 'key': args[0], 'value': '1'}
            return None
        return call


class FakeCamera:
    def __init__(self):
        from robot_console.fishos import FishosCamera
        self._validate = FishosCamera.validate_ip
        self._state = {'session': 0, 'status': 'idle', 'ip': '', 'message': '', 'fps': 0, 'lastFrameAt': None}
        self.started = []

    def state(self):
        return dict(self._state)

    def start(self, ip):
        ip = self._validate(ip)
        self.started.append(ip)
        self._state = {'session': self._state['session'] + 1, 'status': 'live', 'ip': ip,
                       'message': '', 'fps': 5, 'lastFrameAt': 1}
        return self.state()

    def stop(self):
        self._state = {'session': self._state['session'] + 1, 'status': 'idle', 'ip': '',
                       'message': '', 'fps': 0, 'lastFrameAt': None}
        return self.state()

    def frames(self, session):
        if session == self._state['session'] and self._state['status'] in ('connecting', 'live'):
            yield b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: 4\r\n\r\n\xff\xd8\xff\xd9\r\n'


class FakeControl:
    def __init__(self):
        self.bridge = FakeBridge()
        self.camera = FakeCamera()
        self.monitor = SimpleNamespace(read=lambda selection, refresh: {'resources': [], 'detail': None},
                                       stop=lambda: None)
        self.environment = SimpleNamespace(check=lambda: {'supported': True, 'items': []},
                                           state=lambda: {'status': 'idle', 'message': '', 'log': ''},
                                           install=lambda: {'status': 'running'})
        self.allowed = {'/maps/a.yaml'}
        self.scans = 0

    def start_camera_scan(self):
        self.scans += 1
        return True

    def ensure_agent(self):
        self.agent_ensured = getattr(self, 'agent_ensured', 0) + 1
        return 'started'

    def snapshot(self):
        return {'state': initial_robot_state(), 'map': None, 'process': 'stopped', 'error': '',
                'started': False, 'available': {'ok': False, 'missing': ['x']}, 'stderr': []}

    def snapshot_state(self):
        snap = self.snapshot()
        snap.pop('map')
        return snap

    def current_map(self):
        return None

    def map_seq(self):
        return 0

    def start_bridge(self):
        return self.snapshot()

    def stop_bridge(self):
        return self.snapshot()

    def require_allowed(self, path):
        if path not in self.allowed:
            raise FishosError('请先选择地图')
        return path

    def list_maps(self):
        return [{'path': '/maps/a.yaml', 'name': 'a.yaml', 'modified': 1}]

    def allow_map(self, path):
        if not isinstance(path, str):
            raise FishosError('地图路径无效')
        self.allowed.add(path)
        return path

    def load_regions(self, path):
        return {'path': path, 'regions': [], 'mapRevision': 'm1', 'revision': 'r1'}

    def save_regions(self, document):
        return {**document, 'revision': 'r2'}

    def backup_export(self, paths, routes, destination):
        return {'path': destination, 'maps': [], 'routeCount': 0, 'warnings': []}

    def backup_inspect(self, path):
        return {'token': 't', 'filename': path, 'maps': [], 'routeCount': 0, 'warnings': []}

    def backup_restore(self, token):
        return {'directory': '/maps', 'maps': [], 'routes': [], 'warnings': []}


def make_client():
    app = FastAPI()
    control = FakeControl()
    register_robot_routes(app, control)
    return TestClient(app), control


def test_state_and_device_commands():
    client, control = make_client()
    assert client.get('/api/robot/state').json()['process'] == 'stopped'
    assert client.post('/api/robot/connect').json() == {'ok': True}
    assert client.post('/api/robot/arm').json() == {'session': 'b' * 32}
    body = {'session': 'b' * 32, 'sequence': 1, 'linear': 0.05, 'angular': 0.0, 'sentAt': 1}
    assert client.post('/api/robot/drive', json=body).json() == {'accepted': True}
    assert client.post('/api/robot/stop').json() == {'ok': True}
    assert ('connect', (), {}) in control.bridge.calls
    # FishosError → HTTP 400 + {code, params.message}（网页按 message 原样显示 fishos 的提示）
    expect_error(lambda: client.post('/api/robot/regions/allow', json={'path': 7}))


def expect_error(call, code='fishos_error', status=400):
    response = call()
    assert response.status_code == status, response.text
    detail = response.json()['detail']
    assert detail['code'] == code, detail
    assert 'message' in detail['params'], detail


def test_regions_allowlist_and_mapping_errors():
    client, control = make_client()
    assert client.get('/api/robot/regions/maps').json()[0]['name'] == 'a.yaml'
    assert client.post('/api/robot/regions/load', json={'path': '/maps/a.yaml'}).status_code == 200
    expect_error(lambda: client.post('/api/robot/regions/load', json={'path': '/maps/secret.yaml'}))
    expect_error(lambda: client.post('/api/robot/regions/allow', json={'path': 3}))
    assert client.post('/api/robot/regions/allow', json={'path': '/maps/b.yaml'}).json()['path'] == '/maps/b.yaml'
    assert client.post('/api/robot/mapping/save', json={'name': 'ok'}).json()['saved']['name'] == 'ok'
    expect_error(lambda: client.post('/api/robot/mapping/save', json={'name': 'bad'}))
    assert client.post('/api/robot/mapping/start', json={'discard_unsaved': True}).status_code == 200
    assert ('start_mapping', (True,), {}) in control.bridge.calls


def test_navigation_requires_loaded_map_and_forwards_goal():
    client, control = make_client()
    expect_error(lambda: client.post('/api/robot/navigation/start', json={'path': '/maps/b.yaml'}))
    client.post('/api/robot/regions/allow', json={'path': '/maps/b.yaml'})
    client.post('/api/robot/regions/load', json={'path': '/maps/b.yaml'})
    assert client.post('/api/robot/navigation/start',
                       json={'path': '/maps/b.yaml', 'mapRevision': 'm1', 'autoLocalize': True}).status_code == 200
    assert ('start_navigation', ('/maps/b.yaml', 'm1', True), {}) in control.bridge.calls
    goal = {'path': '/maps/a.yaml', 'mapRevision': 'm1', 'revision': 'r1', 'regionName': 'A', 'timeout': 180}
    assert client.post('/api/robot/navigation/goal', json=goal).json() == {'id': 'task-42'}
    expect_error(lambda: client.post('/api/robot/navigation/goal',
                                     json={**goal, 'path': '/maps/nope.yaml'}))
    assert client.post('/api/robot/navigation/initial-pose',
                       json={'pose': {'x': 1, 'y': 2, 'yaw': 0}}).status_code == 200
    assert client.post('/api/robot/navigation/route-action', json={'action': 'skip'}).status_code == 200
    assert client.post('/api/robot/monitor/snapshot', json={'selection': None, 'refresh': True}).status_code == 200
    assert client.get('/api/robot/environment').json()['supported'] is True
    assert client.post('/api/robot/backup/preview', json={'path': '/tmp/a.zip'}).json()['token'] == 't'


def test_camera_routes_start_stream_stop():
    client, control = make_client()
    assert client.get('/api/robot/camera/state').json()['status'] == 'idle'
    expect_error(lambda: client.post('/api/robot/camera/start', json={'ip': '127.0.0.1'}))
    started = client.post('/api/robot/camera/start', json={'ip': '192.168.1.50'})
    assert started.status_code == 200
    state = started.json()
    assert state['status'] == 'live' and state['ip'] == '192.168.1.50'
    assert control.camera.started == ['192.168.1.50']
    stream = client.get(f"/api/robot/camera/stream?session={state['session']}")
    assert stream.status_code == 200
    assert stream.headers['content-type'].startswith('multipart/x-mixed-replace')
    assert b'--frame' in stream.content and b'\xff\xd8\xff\xd9' in stream.content
    expect_error(lambda: client.get('/api/robot/camera/stream?session=999'), status=409)
    stopped = client.post('/api/robot/camera/stop').json()
    assert stopped['status'] == 'idle'
    expect_error(lambda: client.get('/api/robot/camera/stream'), status=409)


def test_config_parses_fishos_section(tmp_path, monkeypatch):
    from robot_console import config
    monkeypatch.delenv('ROBOT_CONSOLE_USER_CONFIG', raising=False)
    (tmp_path / 'console.yaml').write_text(f"""
paths: {{data_root: {tmp_path}/data}}
server: {{web_dist: {tmp_path}/missing}}
""")
    (tmp_path / 'stacks.yaml').write_text('sim: {cmd: [unused]}\n')
    cfg = config.load(str(tmp_path / 'console.yaml'))
    assert cfg['fishos']['root'].endswith('/fishos')
    assert cfg['fishos']['workspace'].endswith('/fishbot_ws')
    assert cfg['fishos']['enabled'] is True
    assert cfg['fishos']['request_timeout'] == 15.0


def test_websocket_robot_stream_only_when_subscribed():
    class FakeRobot:
        def __init__(self):
            self.seq = 0

        def snapshot_state(self):
            return {'state': initial_robot_state(), 'process': 'stopped', 'error': '',
                    'started': False, 'available': {'ok': False}, 'stderr': []}

        def map_seq(self):
            return self.seq

        def current_map(self):
            return {'revision': 1, 'contentId': 'x', 'width': 2, 'height': 2, 'resolution': 0.1,
                    'origin': {'x': 0, 'y': 0, 'yaw': 0}, 'image': 'data:'}

    app = FastAPI()
    robot = FakeRobot()
    mapping = SimpleNamespace(pull=lambda cursor: [])
    teleop = SimpleNamespace(command=lambda *a, **k: None, release=lambda *a, **k: None)
    server.register_streams(app, lambda: {'type': 'status', 'time': 1, 'clock': None, 'topics': [],
                                          'tf': {'expected': [], 'other': []}, 'nodes': [], 'stacks': [],
                                          'resources': {'cpu': 0, 'mem': 0}},
                            0.05, mapping, lambda: {'type': 'mapping', 'seq': 0}, teleop, robot=robot)
    with TestClient(app).websocket_connect('/ws') as ws:
        first = ws.receive_json()
        assert first['type'] == 'status'
        ws.send_json({'type': 'subscribe', 'streams': ['robot']})
        types = []
        messages = {}
        for _ in range(6):
            msg = ws.receive_json()
            types.append(msg['type'])
            messages[msg['type']] = msg
            if 'robot' in messages and 'robot_map' in messages:
                break
        assert 'robot' in messages and 'robot_map' in messages
        assert messages['robot']['state']['bridge'] == 'starting'
        assert messages['robot_map']['map']['revision'] == 1
