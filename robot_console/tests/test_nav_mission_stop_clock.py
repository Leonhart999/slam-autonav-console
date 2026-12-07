"""Navigation run timing and the ordering of physical stop vs. file I/O."""
import csv
import json
from pathlib import Path
import sys
from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.nav_mission import NavMission


@pytest.fixture
def mission(tmp_path):
    node, nav = Mock(), Mock()
    nav.robot_pose.return_value = nav.clearance.return_value = None
    m = NavMission(node, nav, {'runs_dir': str(tmp_path), 'goal_timeout': 5})
    with patch.object(m, '_figures'):
        yield m
        m.stop()


def test_paused_sim_clock_freezes_metrics_and_timeout(mission):
    mission.node.sim_now.return_value = 0.0
    mission.start([(1, 2, 0)], {}, lambda: 1)
    mission.node.sim_now.return_value = 2.5
    mission._tick()
    mission.node.sim_now.return_value = None
    mission._tick()
    assert mission.status()['live']['elapsed_s'] == 2.5
    mission.nav.cancel_goal.assert_not_called()
    mission.node.sim_now.return_value = 4.0
    token = mission.request_estop()
    mission.node.sim_now.return_value = 99.0  # Time spent stopping stacks is not travel time.
    mission.finish_estop(token)
    folder = mission.m['dir']
    record = json.loads((folder / 'run.json').read_text())
    assert (record['clock'], record['state']) == ('sim', 'canceled')
    assert record['goals'][0]['time_s'] == record['summary']['total_time_s'] == 4.0
    with (folder / 'track.csv').open() as stream:
        assert [float(row['t']) for row in csv.DictReader(stream)] == [2.5, 2.5]


def test_wall_mission_does_not_adopt_late_sim_clock(mission):
    mission.node.sim_now.return_value = None
    with patch('robot_console.nav_mission.time.time', return_value=1700000000) as wall:
        mission.start([(0, 0, 0)], {}, lambda: 1)
        mission.node.sim_now.return_value = 10.0
        wall.return_value += 2
        assert mission.status()['live']['elapsed_s'] == 2.0
        assert mission.estop()
    assert mission.m['info']['clock'] == 'wall'
    assert mission.m['goals'][0]['time_s'] == 2.0


def test_estop_fences_settle_until_archival_and_preserves_arrival_time(mission):
    mission.node.sim_now.return_value = 10.0
    with patch('robot_console.nav_mission.threading.Timer') as timer:
        mission.start([(0, 0, 0), (1, 1, 0)], {}, lambda: 1)
        mission.node.sim_now.return_value = 11.5
        mission.nav.send_goal.call_args.kwargs['on_done']('succeeded', {})
        _, settle, args = timer.call_args.args
        mission.node.sim_now.return_value = 16.0
        token = mission.request_estop()
        settle(*args)
        mission.finish_estop(token)
    assert mission.status()['goals'][0]['time_s'] == 1.5
    mission.nav.send_goal.assert_called_once()


def test_estop_route_dispatches_stops_before_failed_archive():
    # Use the existing all-local app fixture; never start a process or contact ROS.
    from test_console_restart import ConsoleRestartTests
    app = ConsoleRestartTests()
    app.setUp()
    try:
        route = app.routes['/api/estop', ('POST',)]
        actions = []
        with patch.object(NavMission, 'request_estop', side_effect=lambda: actions.append('cancel') or 7), \
                patch.object(app.node, 'estop', side_effect=lambda: actions.append('zero') or ['nav']), \
                patch.object(app.procs, 'estop_names', return_value=['nav', 'control']), \
                patch('robot_console.server.threading.Thread') as thread, \
                patch.object(NavMission, 'finish_estop') as finish:
            thread.side_effect = lambda target, args, daemon: Mock(start=lambda: actions.append(args[0]))

            def fail_archive(token):
                assert token == 7 and app.teleop.locked
                assert actions == ['cancel', 'zero', 'nav', 'control']
                raise OSError('archive unavailable')

            finish.side_effect = fail_archive
            with pytest.raises(HTTPException) as archived:
                route()
            assert archived.value.status_code == 500
            assert archived.value.detail['code'] == 'navigation_record_failed'
            finish.assert_called_once_with(7)
    finally:
        app.tearDown()
