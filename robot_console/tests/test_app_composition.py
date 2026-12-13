"""通过同一个真实 FastAPI 应用验证核心路由、插件、设置和 WebSocket 的装配。"""
import io
import sys
import threading
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from test_console_restart import _FakeLibrary, _FakeMapping, _FakeNode, _FakePlayback, _FakeTeleop
from robot_console import config, plugins, server
from robot_console.batch import BatchRunner
from robot_console.navigation import NavigationMaps
from robot_console.process_manager import ProcessManager


@pytest.fixture
def assembled(tmp_path, monkeypatch):
    monkeypatch.setenv('ROBOT_CONSOLE_USER_CONFIG', str(tmp_path / 'user.yaml'))
    monkeypatch.setenv(plugins.NO_PLUGINS_ENV, '')
    monkeypatch.setattr(server, 'get_package_share_directory', lambda name: str(tmp_path))
    web = tmp_path / 'web'
    web.mkdir()
    (web / 'index.html').write_text('console page')
    (tmp_path / 'stacks.yaml').write_text(''.join(
        f'{name}: {{cmd: [unused]}}\n' for name in ('sim', 'navigation', 'waypoints', 'fastlio')))
    (tmp_path / 'presets.yaml').write_text('office: {label: Office, args: {}}\n')
    shipped = tmp_path / 'console.yaml'
    shipped.write_text(f"""
paths: {{data_root: {tmp_path}/data}}
server: {{host: 127.0.0.1, port: 8000, venv: {sys.prefix}, web_dist: {web}}}
mapping: {{presets_file: presets.yaml}}
navigation: {{params_file: {tmp_path}/params.yaml}}
plugins: {{shipped: false}}
teleop: {{max_v: 5.0, recommended_v: [0.5, 3]}}
""")
    cfg = config.load(str(shipped))
    cfg['plugins']['market'] = {'index_urls': [str(tmp_path / 'missing.json'), str(tmp_path / 'index.json')]}
    folder = Path(cfg['plugins']['dirs'][0]) / 'example'
    (folder / 'ui').mkdir(parents=True)
    (folder / 'ui' / 'app.js').write_text('// test')
    (folder / 'plugin.yaml').write_text('id: example\napi: 1\nversion: 1.0.0\nname: Example\n'
                                        'backend: {module: backend}\nfrontend: {script: app.js}\n')
    (folder / 'backend.py').write_text("""
def setup(ctx):
    @ctx.router.get('/snapshot')
    async def snapshot():
        settings = await ctx.api.get('/api/settings')
        presets = await ctx.api.get('/api/mapping/presets')
        return {'pending': settings['pending_restart'], 'first': presets[0]['name']}
""")
    module = plugins.MODULE_PREFIX + '.example'
    monkeypatch.delitem(sys.modules, module, raising=False)
    manager = plugins.PluginManager(cfg)
    manager.set_enabled('example', True)
    node = _FakeNode()
    node.set_waypoint_speed = Mock()
    procs = ProcessManager(cfg['stacks'], cfg['server']['log_dir'], node)
    mapping = _FakeMapping(cfg['mapping']['runs_dir'])
    mapping.pull = lambda cursor: []
    teleop = _FakeTeleop()
    teleop.release = Mock()
    maps = NavigationMaps(cfg['mapping']['maps_dir'], None)
    try:
        app = server.create_app(cfg, node, procs, mapping, teleop, _FakeLibrary(), maps, Mock(),
                                _FakePlayback(tmp_path / 'bags'), plugins=manager, boot_id='boot')
        yield app, teleop
    finally:
        manager.shutdown()
        procs.stop_all()
        sys.modules.pop(module, None)


def test_plugin_reaches_same_settings_and_mapping_routes_before_web_mount(assembled):
    app, _ = assembled
    with TestClient(app) as client:
        assert client.get('/').text == 'console page'
        assert client.get('/ext/example/app.js').text == '// test'
        assert client.get('/api/ext/example/snapshot').json() == {'pending': False, 'first': 'office'}
        assert client.put('/api/settings', json={'set': {'teleop.max_v': 4}}).status_code == 200
        assert client.get('/api/ext/example/snapshot').json()['pending'] is True
        assert client.get('/api/navigation/status').json()['state'] == 'idle'
        assert client.get('/api/tasks').json() == {'tasks': []}
        assert client.get('/api/plugins').json()['plugins'][0]['state'] == 'active'
        about = client.get('/api/settings/about').json()
        assert (about['plugins_enabled'], about['plugins_total']) == (1, 1)
        assert client.put('/api/plugins/example/enabled', json={'enabled': False}).status_code == 200
        assert client.get('/api/settings/about').json()['plugins_enabled'] == 0
        # 关闭开关先改变配置；已经挂载的插件在重启前仍然有效。
        assert client.get('/api/ext/example/snapshot').json()['pending'] is True
        rejected = client.post('/api/navigation/goal?x=1&y=1&yaw=0')
        assert rejected.status_code == 409
        assert rejected.json()['detail']['code'] == 'navigation_not_running'


def test_websocket_shares_waypoint_speed_and_releases_teleop(assembled):
    app, teleop = assembled
    with TestClient(app) as client:
        assert client.post('/api/mapping/waypoints/speed?speed=1.25').status_code == 200
        with client.websocket_connect('/ws') as ws:
            ws.send_json({'type': 'subscribe', 'streams': ['mapping']})
            for _ in range(5):
                msg = ws.receive_json()
                if 'waypoints' in msg:
                    break
            assert msg['waypoints']['speed'] == 1.25
    teleop.release.assert_called_once()


def test_map_goals_and_nav_batch_share_validation_and_preserve_saved_route(assembled, tmp_path):
    app, _ = assembled
    folder = tmp_path / 'data/maps/office'
    folder.mkdir(parents=True)
    (folder / 'map.yaml').write_text('image: map.pgm\nresolution: 1.0\norigin: [0, 0, 0]\n')
    (folder / 'map.pgm').write_bytes(b'P5\n2 2\n255\n' + bytes([254]) * 4)
    (folder / 'meta.json').write_text('{"preset":"office"}')
    path = '/api/navigation/maps/office/goals'
    with TestClient(app) as client:
        assert client.get(path).json() == {'goals': [], 'saved': None}
        saved = client.put(path, json={'goals': [{'x': 1.25, 'y': 1, 'yaw': 0}]})
        assert saved.status_code == 200, saved.text
        assert saved.json()['goals'] == [{'x': 1.25, 'y': 1, 'yaw': 0}]
        bad = {'goals': [{'x': 3, 'y': 1, 'yaw': 0}]}
        edit = client.put(path, json=bad)
        batch = client.post('/api/nav-batch/start', json={**bad, 'map': 'office', 'n': 1})
        assert edit.status_code == batch.status_code == 400
        assert edit.json() == batch.json()
        assert edit.json()['detail']['code'] == 'navigation_pose_outside'
        assert client.get(path).json() == saved.json()
        assert client.post('/api/navigation/start?name=office').json()['detail']['code'] == 'navigation_needs_sim'


def test_settings_probe_and_market_use_the_same_local_index(assembled, tmp_path):
    app, _ = assembled
    missing = tmp_path / 'missing.json'
    index = tmp_path / 'index.json'
    index.write_text('{"format": 1, "name": "local", "plugins": []}')

    # 不进行网络访问，只让版本检查与 PyPI 探测读取内存应答。
    def reply(url, proxy, timeout):
        response = io.BytesIO(b'{"tag_name":"v999.0.0"}')
        response.status = 200
        return response

    with TestClient(app) as client, patch('robot_console.settings.urlopen', side_effect=reply), \
            patch('socket.create_connection', side_effect=AssertionError('unexpected external request')):
        response = client.post('/api/settings/network_test', json={
            'market_index_urls': [str(missing), str(index)]})
        assert response.status_code == 200, response.text
        first, pip, github = response.json()['results']
        assert first['ok'] and first['url'] == str(index)
        assert [x['ok'] for x in first['attempts']] == [False, True]
        assert pip['ok'] and github['ok']
        assert client.get('/api/settings/update').json()['newer'] is True
        market = client.get('/api/plugins/market?refresh=true')
        assert market.status_code == 200, market.text
        assert market.json()['source'] == str(index)


def test_active_batch_excludes_manual_routes_and_stops_on_interrupt(assembled, monkeypatch):
    app, _ = assembled
    running, release = threading.Event(), threading.Event()
    workers = []

    def wait_for_stop(runner):
        workers.append(runner)
        running.set()
        release.wait(10)

    monkeypatch.setattr(BatchRunner, '_main', wait_for_stop)
    with TestClient(app) as client:
        try:
            res = client.post('/api/batch/start', json={'preset': 'office', 'slam': 'fastlio', 'n': 1})
            assert res.status_code == 200 and running.wait(2)
            for path in ('/api/mapping/waypoints/speed?speed=1', '/api/navigation/start?name=office',
                         '/api/navigation/sim/restart?name=office', '/api/stacks/sim/start',
                         '/api/playback/start?bag=missing', '/api/nav-batch/start'):
                rejected = client.post(path, json={})
                assert rejected.status_code == 409, (path, rejected.text)
                assert rejected.json()['detail']['code'] == 'batch_running'
            assert client.post('/api/interrupt').status_code == 200
            assert workers[0].abort_evt.is_set()
        finally:
            release.set()
            for runner in workers:
                runner.thread.join(timeout=3)
        assert client.post('/api/mapping/waypoints/speed?speed=1').status_code == 200
