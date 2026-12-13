"""控制台装配回归：使用临时配置与进程替身，不依赖浏览器或正在运行的 ROS。"""
import asyncio
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import sys
import threading
from unittest.mock import Mock, patch

import pytest
import yaml
from fastapi import HTTPException, WebSocketDisconnect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import config, server
from robot_console.map_library import SaveError
from robot_console.nav_mission import NavMissionEstopError
from robot_console.navigation import NavigationError
from robot_console.playback import PlaybackError
from robot_console.process_manager import ProcessManager
from test_console_restart import _FakeMapping, _FakeNode, _FakePlayback, _FakeTeleop


@dataclass
class Console:
    routes: dict
    procs: ProcessManager
    node: _FakeNode
    mapping: _FakeMapping
    teleop: _FakeTeleop
    library: Mock
    maps: Mock
    playback: _FakePlayback
    mission: Mock
    configs: Mock


@pytest.fixture
def console(tmp_path, monkeypatch):
    monkeypatch.delenv('ROBOT_CONSOLE_USER_CONFIG', raising=False)
    (tmp_path / 'console.yaml').write_text(f"""
paths: {{data_root: {tmp_path}/data}}
server: {{web_dist: {tmp_path}/missing}}
mapping: {{presets_file: presets.yaml, default_preset: office}}
navigation: {{params_file: {tmp_path}/params.yaml}}
""")
    (tmp_path / 'presets.yaml').write_text('office: {args: {sim: ["world:=office"], waypoints: ["--ros-args"]}}')
    (tmp_path / 'stacks.yaml').write_text(''.join(
        f'{name}: {{cmd: ["unused"]}}\n' for name in ('sim', 'waypoints', 'fastlio', 'navigation')))
    cfg = config.load(str(tmp_path / 'console.yaml'))
    node = _FakeNode()
    node.set_waypoint_speed = Mock()
    mapping = _FakeMapping(str(tmp_path / 'runs'))
    mapping.pull = Mock(return_value=[b'cloud'])
    mapping.select, mapping.reset = Mock(), Mock()
    teleop = _FakeTeleop()
    teleop.release = Mock()
    playback = _FakePlayback(tmp_path / 'bags')
    library = Mock()
    library.status.return_value = {'state': 'idle'}
    procs = ProcessManager(cfg['stacks'], cfg['server']['log_dir'], node)
    procs.start = Mock(return_value={'state': 'running'})
    configs = Mock()
    maps = Mock(solids=None)
    maps.resolve.return_value = tmp_path / 'map.yaml'
    maps.assets.return_value = {'_yaml': tmp_path / 'map.yaml', 'preset': 'office',
                                'grid': {'origin': [0, 0, 0], 'width': 4, 'height': 4, 'resolution': 1}}
    with patch.object(server, 'get_package_share_directory', return_value=str(tmp_path)), \
            patch.object(server, 'NavMission') as mission, \
            patch.object(server, 'map_origin', return_value=((1, 2, 3), 'world')):
        app = server.create_app(cfg, node, procs, mapping, teleop, library, maps, Mock(), playback,
                                slam_configs=configs, on_restart=Mock(), boot_id='split')
        routes = {r.path: r.endpoint for r in app.routes if hasattr(r, 'endpoint')}
        yield Console(routes, procs, node, mapping, teleop, library, maps, playback, mission.return_value, configs)


def test_saved_goals_use_world_and_batch_shares_validation(console, tmp_path):
    routes = console.routes
    save = routes['/api/navigation/maps/{name}/goals']
    result = save('room', {'goals': [{'x': 1.2344, 'y': 2, 'yaw': 0}]})
    assert result['goals'] == [{'x': 1.234, 'y': 2, 'yaw': 0}]
    assert server.map_origin.call_args.args[-1] == ['world:=office']
    path = tmp_path / 'goals.yaml'
    before = path.read_bytes()
    params = yaml.safe_load(before)['/**']['ros__parameters']
    assert (params['start_x'], params['start_y'], params['start_yaw']) == (1, 2, 3)
    invalid = {'map': 'room', 'goals': [{'x': 5, 'y': 0, 'yaw': 0}], 'n': 1}
    for endpoint, args in [(save, ('room', invalid)), (routes['/api/nav-batch/start'], (invalid,))]:
        with pytest.raises(HTTPException) as err:
            endpoint(*args)
        assert err.value.status_code == 400
        assert err.value.detail == {'code': 'navigation_pose_outside', 'params': {'x': 5, 'y': 0}}
    assert path.read_bytes() == before
    assert routes['/api/mapping/waypoints/speed'](1.1)['speed'] == 1.1


def test_playback_rechecks_admission_and_slam_errors_are_translated(console):
    routes, playback, mission = console.routes, console.playback, console.mission
    mission.admit.side_effect = [12, NavMissionEstopError('interrupted'), 13]
    playback.start = lambda *args, before_launch: before_launch()
    with pytest.raises(HTTPException) as err:
        routes['/api/playback/start']('sample')
    assert err.value.status_code == 409
    assert err.value.detail == {'code': 'navigation_estop', 'params': {}}
    mission.admit.assert_called_with(12)
    playback.slam_start_args = Mock(side_effect=PlaybackError('bag_invalid', 400, name='sample'))
    with pytest.raises(HTTPException) as err:
        routes['/api/stacks/{name}/start']('fastlio', bag='sample')
    assert err.value.status_code == 400
    assert err.value.detail == {'code': 'bag_invalid', 'params': {'name': 'sample'}}
    console.procs.start.assert_not_called()
    console.mapping.reset.assert_not_called()


def test_save_and_restart_exclude_each_other(console):
    routes, library = console.routes, console.library
    save, restart = routes['/api/mapping/save'], routes['/api/restart']
    library.start_save.side_effect = SaveError('map_exists', name='room')
    with pytest.raises(HTTPException) as err:
        save('room')
    assert err.value.status_code == 409
    assert err.value.detail == {'code': 'map_exists', 'params': {'name': 'room'}}
    library.start_save.side_effect = None
    library.status.return_value = {'state': 'running', 'name': 'room'}
    assert save('room')['state'] == 'running'
    with pytest.raises(HTTPException) as err:
        restart()
    assert err.value.detail == {'code': 'save_busy', 'params': {'name': 'room'}}
    library.status.return_value = {'state': 'idle'}
    with patch('robot_console.console_control.threading.Timer'):
        assert restart()['boot_id'] == 'split'
    with pytest.raises(HTTPException) as err:
        save('other')
    assert err.value.detail['code'] == 'console_restarting'
    assert library.start_save.call_count == 2


def test_simulation_and_grid_translate_missing_map_identically(console):
    routes, maps = console.routes, console.maps
    maps.assets.side_effect = maps.png.side_effect = NavigationError('map_not_found', name='room')
    for path in ('sim/start', 'maps/{name}/grid.png'):
        with pytest.raises(HTTPException) as err:
            routes['/api/navigation/' + path]('room')
        assert err.value.status_code == 404
        assert err.value.detail == {'code': 'map_not_found', 'params': {'name': 'room'}}
    console.procs.start.assert_not_called()


def test_interrupted_sim_restart_preserves_status_error(console):
    routes, mission = console.routes, console.mission
    entered, release = threading.Event(), threading.Event()
    worker = None

    def pause_stop(name, **kwargs):
        nonlocal worker
        worker = threading.current_thread()
        entered.set()
        assert release.wait(5)

    def admit(epoch=None):
        if epoch is not None and mission.request_estop.called:
            raise NavMissionEstopError('interrupted')
        return 12

    mission.admit.side_effect = admit
    with patch.object(console.procs, 'stop', side_effect=pause_stop):
        routes['/api/navigation/sim/restart']('room')
        try:
            assert entered.wait(5)
            routes['/api/interrupt']()
        finally:
            release.set()
            if worker is not None:
                worker.join(timeout=5)
    sim = routes['/api/navigation/status']()['sim']
    assert sim['job'] == 'idle'
    assert sim['error'] == repr(HTTPException(409, detail={'code': 'navigation_estop', 'params': {}}))
    console.procs.start.assert_not_called()


def test_waypoint_speed_shared_by_launch_and_websocket(console):
    routes, procs, node = console.routes, console.procs, console.node
    routes['/api/mapping/waypoints/speed'](1.341)
    routes['/api/stacks/{name}/start']('waypoints', 'office')
    assert procs.start.call_args.args[1] == ['--ros-args', '-p', 'max_speed:=1.34']
    assert node.set_waypoint_speed.call_count == 2
    node.set_waypoint_speed.assert_called_with(1.34)

    class Socket:
        def __init__(self):
            self.ready = asyncio.Event()
            self.messages = []

        async def accept(self):
            pass

        async def receive_text(self):
            if not self.messages:
                self.messages.append('subscribed')
                return '{"type":"subscribe","streams":["mapping"]}'
            await self.ready.wait()
            raise WebSocketDisconnect()

        async def send_json(self, message):
            self.messages.append(message)

        async def send_bytes(self, data):
            self.messages.append(data)
            self.ready.set()

    async def stream():
        sock = Socket()
        await asyncio.wait_for(routes['/ws'](sock), timeout=5)
        return sock.messages

    _, status, mapping, data = asyncio.run(stream())
    assert status['boot_id'] == 'split'
    assert mapping['waypoints']['speed'] == 1.34
    assert mapping['save']['state'] == mapping['playback']['state'] == 'idle'
    assert data == b'cloud'
    console.teleop.release.assert_called_once()


def test_slam_observation_scoped_to_launch_and_reset_only_on_success(console):
    events = []
    console.playback.slam_start_args = Mock(return_value=('sensor', ['bag:=sample']))
    console.mission.admit.return_value = 9

    @contextmanager
    def observe(preset, facts):
        events.append((preset, facts))
        try:
            yield
        finally:
            events.append('end')

    def launch(name, args, preset, origin, *, before_launch):
        before_launch()
        events.append((name, args, preset, origin))
        if len(events) == 2:
            raise OSError('no process')
        return {'state': 'running'}

    console.configs.observation.side_effect = observe
    console.procs.start.side_effect = launch
    console.mapping.select.side_effect = events.append
    console.mapping.reset.side_effect = lambda: events.append('reset')
    start = console.routes['/api/stacks/{name}/start']
    with patch('robot_console.sensor_profiles.SensorProfiles.facts', return_value={'rings': 16}) as facts:
        with pytest.raises(HTTPException) as err:
            start('fastlio', origin='playback', bag='sample')
        assert err.value.status_code == 500
        assert err.value.detail['code'] == 'start_failed'
        console.mapping.reset.assert_not_called()
        assert start('fastlio', origin='playback', bag='sample') == {'state': 'running'}
        facts.assert_called_with('sample', console.configs.facts)
    console.mission.admit.assert_called_with(9)
    assert events == [('sensor', {'rings': 16}), ('fastlio', ['bag:=sample'], 'sensor', 'playback'), 'end'] * 2 + [
        'fastlio', 'reset']
