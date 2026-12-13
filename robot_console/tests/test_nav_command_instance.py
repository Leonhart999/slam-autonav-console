"""Navigation picks and clock publishers are bound to the actual process lifecycle."""
from concurrent.futures import ThreadPoolExecutor
import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from test_console_restart import _FakeLibrary, _FakeMapping, _FakeNode, _FakePlayback, _FakeTeleop
from robot_console import config
from robot_console.process_manager import ProcessManager, StackRunning
from robot_console.server import create_app


@pytest.fixture
def console(tmp_path):
    # All state is temporary. The stand-in processes do not use ROS or publish anything.
    (tmp_path / 'console.yaml').write_text(f'''
paths: {{data_root: {tmp_path}/data}}
server: {{log_dir: {tmp_path}/logs, web_dist: {tmp_path}/missing}}
mapping: {{presets_file: presets.yaml}}
navigation: {{params_file: {tmp_path}/params.yaml}}
''')
    (tmp_path / 'presets.yaml').write_text('office: {label: Office, args: {}}\n')
    (tmp_path / 'stacks.yaml').write_text(''.join(
        f'{name}: {{cmd: ["{sys.executable}", "-c", "import time; time.sleep(30)"]}}\n'
        for name in ('sim', 'sim_gui', 'navigation', 'playback')))
    cfg = config.load(str(tmp_path / 'console.yaml'))
    node = _FakeNode()
    procs = ProcessManager(cfg['stacks'], cfg['server']['log_dir'], node)
    pb = _FakePlayback(tmp_path / 'bags')
    pb.sim_stacks = ['sim', 'sim_gui']
    pb.player_active = lambda: procs.get('playback').state() in ('running', 'stopping')
    maps = SimpleNamespace(solids=None, assets=lambda name: {
        'grid': {'origin': [0, 0, 0], 'width': 10, 'height': 10, 'resolution': 1},
        '_yaml': tmp_path / name / 'map.yaml', 'preset': 'office'})
    nav = Mock()
    nav.snapshot.return_value = nav.goal_status.return_value = {}
    with patch('robot_console.server.get_package_share_directory', return_value=str(tmp_path)), \
            patch('robot_console.server.NavMission') as mission, \
            patch('robot_console.server.map_origin', return_value=(None, None)):
        app = create_app(cfg, node, procs, _FakeMapping(str(tmp_path / 'runs')), _FakeTeleop(),
                         _FakeLibrary(), maps, nav, pb)
        routes = {r.path: r.endpoint for r in app.routes if hasattr(r, 'endpoint')}
        try:
            yield routes, procs, maps, nav, mission.return_value
        finally:
            procs.stop_all()


def run(procs, name):
    procs.start('navigation', [f'map:=/maps/{name}/map.yaml'])


def test_cross_map_restart_and_legacy(console):
    routes, procs, _, nav, mission = console
    status = routes['/api/navigation/status']
    run(procs, 'a')
    first = status()['instance']
    coords = (1, 2, 0)
    body = {'goals': [dict(zip(('x', 'y', 'yaw'), coords))] * 2}
    for name in ('b', 'a'):
        procs.stop('navigation')
        run(procs, name)
        current = status()['instance']
        assert first != current
        for path, args in [('goal', coords), ('initial_pose', coords), ('mission', (body,))]:
            endpoint = routes[f'/api/navigation/{path}']
            for expected in [('a', first), ('other', current), (None, first), ('a', None)]:
                with pytest.raises(HTTPException) as rejected:
                    endpoint(*args, *expected)
                assert rejected.value.status_code == 409
                assert rejected.value.detail['code'] == 'navigation_target_changed'
    mission.start.assert_not_called()
    nav.set_initial_pose.assert_not_called()
    routes['/api/navigation/goal'](*coords, 'a', current)
    routes['/api/navigation/mission'](body, 'a', current)
    routes['/api/navigation/initial_pose'](*coords)  # Old clients target the current run.
    assert len(mission.start.call_args.args[0]) == 2
    nav.set_initial_pose.assert_called_once_with(*coords)


def test_restart_cannot_interleave_with_pose_dispatch(console):
    routes, procs, _, nav, _ = console
    run(procs, 'a')
    first = routes['/api/navigation/status']()['instance']
    entered, release, stopping = threading.Event(), threading.Event(), threading.Event()

    def publish(*_):
        entered.set()
        assert release.wait(5)
        assert procs.get('navigation').state() == 'running'
        assert procs.get('navigation').generation == 1

    def restart():
        stopping.set()
        procs.stop('navigation')
        run(procs, 'b')

    nav.set_initial_pose.side_effect = publish
    with ThreadPoolExecutor(2) as pool:
        submitted = pool.submit(routes['/api/navigation/initial_pose'], 1, 2, 0, 'a', first)
        try:
            assert entered.wait(5)
            restarted = pool.submit(restart)
            assert stopping.wait(5)
            assert not restarted.done()
        finally:
            release.set()
        submitted.result(5)
        restarted.result(5)
    assert routes['/api/navigation/status']()['map'] == 'b'


@pytest.mark.parametrize('sim', ['sim', 'sim_gui'])
def test_clock_publishers_are_exclusive(console, sim):
    routes, procs, _, _, _ = console
    for first, second in [(sim, 'playback'), ('playback', sim)]:
        procs.start(first)
        with pytest.raises(StackRunning) as conflict:
            procs.start(second)  # Batch and delayed restarts use this same path.
        assert conflict.value.name == first
        if first == 'playback':
            for action in ('start', 'restart'):
                with pytest.raises(HTTPException) as rejected:
                    routes[f'/api/navigation/sim/{action}']('a')
                assert rejected.value.detail['code'] == 'playback_running'
        procs.stop(first)


def test_nav_exit_closes_run_without_poll_and_status_is_read_only(console):
    routes, procs, _, nav, mission = console
    stopped = threading.Event()
    nav.reset.side_effect = lambda *, enabled: None if enabled else stopped.set()
    run(procs, 'a')
    nav.reset.assert_called_once_with(enabled=True)
    routes['/api/navigation/status']()
    mission.stop.assert_not_called()
    stack = procs.get('navigation')
    stack.proc.terminate()
    assert stopped.wait(5)
    mission.stop.assert_called_once()
    assert routes['/api/navigation/status']()['state'] == 'exited'
    assert nav.reset.call_count == 2
    mission.stop.assert_called_once()


def test_failed_launch_removes_candidate_and_never_applies_speed(console, tmp_path):
    _, procs, _, nav, _ = console
    src = tmp_path / 'params.yaml'
    src.write_text('controller_server: {ros__parameters: {FollowPath: {vx_max: 1, wz_max: 2}}}\n'
                   'velocity_smoother: {ros__parameters: {}}\n')
    with patch('robot_console.process_manager.subprocess.Popen', side_effect=OSError('spawn failed')):
        with pytest.raises(OSError):
            run(procs, 'a')
    nav.set_speed_limit.assert_not_called()
    assert not list((tmp_path / 'logs').glob('nav2_params_console_*'))
    run(procs, 'a')
    nav.set_speed_limit.assert_called_once_with(1.0)
    assert len(list((tmp_path / 'logs').glob('nav2_params_console_*'))) == 1
    with pytest.raises(StackRunning):
        run(procs, 'b')
    nav.set_speed_limit.assert_called_once_with(1.0)
    procs.stop('navigation')
    assert not list((tmp_path / 'logs').glob('nav2_params_console_*'))


def test_interrupt_during_sim_restart_does_not_relaunch(console):
    from robot_console.nav_mission import NavMissionEstopError
    routes, procs, _, _, mission = console
    entered, release, finished = threading.Event(), threading.Event(), threading.Event()
    stopped = threading.Event()

    def admit(epoch=None):
        if epoch is not None and stopped.is_set():
            finished.set()
            raise NavMissionEstopError('interrupted')
        return 0

    def pause_stop(name, **kwargs):
        entered.set()
        assert release.wait(5)

    mission.admit.side_effect = admit
    mission.request_estop.side_effect = lambda: stopped.set() or 1
    with patch.object(procs, 'stop', side_effect=pause_stop), patch.object(procs, 'start') as start:
        routes['/api/navigation/sim/restart']('a')
        try:
            assert entered.wait(5)
            routes['/api/interrupt']()
        finally:
            release.set()
        assert finished.wait(5)
        start.assert_not_called()
