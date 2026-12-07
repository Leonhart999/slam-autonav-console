"""An emergency stop invalidates pending navigation work before it is dispatched."""
from pathlib import Path
import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.nav_mission import NavMission, NavMissionEstopError
from robot_console.navigation import NavigationData


def test_estop_during_settling_prevents_next_waypoint(tmp_path):
    node = SimpleNamespace(create_subscription=Mock(), create_timer=Mock(), sim_now=lambda: None)
    nav = SimpleNamespace(send_goal=Mock(), cancel_goal=Mock())
    mission = NavMission(node, nav, {'runs_dir': str(tmp_path)})
    with patch('robot_console.nav_mission.threading.Timer') as timer, patch.object(mission, '_figures'):
        mission.start([(0, 0, 0), (1, 0, 0)], {}, lambda: 1)
        nav.send_goal.call_args.kwargs['on_done']('succeeded', {})
        _, settle, args = timer.call_args.args
        assert mission.estop()
        settle(*args)
    assert mission.status()['state'] == 'canceled'
    nav.cancel_goal.assert_called_once_with()
    nav.send_goal.assert_called_once()


def test_cancel_between_goals_finishes_without_sending_next(tmp_path):
    node = SimpleNamespace(create_subscription=Mock(), create_timer=Mock(), sim_now=lambda: None)
    nav = SimpleNamespace(send_goal=Mock(), cancel_goal=Mock())
    mission = NavMission(node, nav, {'runs_dir': str(tmp_path)})
    with patch.object(mission, '_figures'):
        mission.start([(0, 0, 0), (1, 0, 0)], {}, lambda: 1)
        mission.m['goals'][0]['state'] = 'done'
        assert mission.cancel()
        mission._send(mission.token, 1)
    assert mission.status()['state'] == 'canceled'
    nav.send_goal.assert_called_once()
    nav.cancel_goal.assert_not_called()




def test_estop_gate_blocks_new_mission_until_repeated_requests_release(tmp_path):
    node = SimpleNamespace(create_subscription=Mock(), create_timer=Mock(), sim_now=lambda: None)
    nav = SimpleNamespace(send_goal=Mock(), cancel_goal=Mock())
    mission = NavMission(node, nav, {'runs_dir': str(tmp_path)})
    first = mission.request_estop()
    second = mission.request_estop()
    with patch.object(mission, '_figures'):
        try:
            with pytest.raises(NavMissionEstopError):
                mission.start([(0, 0, 0)], {}, lambda: 1)
        finally:
            mission.finish_estop(first)
        with pytest.raises(NavMissionEstopError):
            mission.start([(0, 0, 0)], {}, lambda: 1)
        mission.finish_estop(second)
        mission.start([(0, 0, 0)], {}, lambda: 1)
    nav.send_goal.assert_called_once()


def test_estop_request_does_not_wait_for_archive_lock(tmp_path):
    node = SimpleNamespace(create_subscription=Mock(), create_timer=Mock(), sim_now=lambda: None)
    nav = SimpleNamespace(send_goal=Mock(), cancel_goal=Mock())
    mission = NavMission(node, nav, {'runs_dir': str(tmp_path)})
    mission.lock.acquire()
    try:
        ticket = mission.request_estop()
    finally:
        mission.lock.release()
    assert ticket == 1
    mission.finish_estop(ticket)

    import threading

    executor = SimpleNamespace(create_task=Mock())
    nav = NavigationData.__new__(NavigationData)
    nav.node = SimpleNamespace(executor=executor)
    nav.lock = threading.Lock()
    nav.goal_seq = nav.epoch = 0
    nav.action = Mock()
    done = Mock()
    nav.send_goal(0, 0, 0, on_done=done)
    assert nav.cancel_goal()
    executor.create_task.call_args.args[0]()
    nav.action.send_goal_async.assert_not_called()
    assert done.call_args.args[0] == 'canceled'
