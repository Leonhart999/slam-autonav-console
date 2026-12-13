"""Scheduled sends and delayed Nav2 acknowledgements across goal replacement."""
from collections import deque
from concurrent.futures import Future
from pathlib import Path
import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from action_msgs.msg import GoalStatus

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.navigation import NavigationData


@pytest.fixture
def dispatch():
    queue = deque()
    nav = NavigationData.__new__(NavigationData)
    nav.node = Mock()
    nav.node.executor.create_task = queue.append
    nav.lock = threading.Lock()
    nav.action = Mock()
    nav.action.send_goal_async.side_effect = lambda *a, **kw: Future()
    nav.goal = nav.goal_handle = None
    nav.goal_seq = nav.epoch = 0
    nav.paths = {}
    nav.buffer = Mock()
    return nav, queue


def send(nav, queue):
    done = Mock()
    response = Future()
    nav.action.send_goal_async.side_effect = None
    nav.action.send_goal_async.return_value = response
    nav.send_goal(0, 0, 0, on_done=done)
    queue.popleft()()
    return response, done


def handle():
    h = Mock(accepted=True)
    h.get_result_async.return_value = Future()
    return h


@pytest.mark.parametrize('a_already_active', [True, False])
def test_replace_then_cancel_before_new_dispatch(dispatch, a_already_active):
    nav, queue = dispatch
    response, old_done = send(nav, queue)
    a = handle()
    if a_already_active:
        response.set_result(a)
    b_done = Mock()
    nav.send_goal(1, 1, 0, on_done=b_done)
    assert nav.cancel_goal()
    while queue:
        queue.popleft()()
    if a_already_active:
        a.get_result_async.return_value.set_result(SimpleNamespace(status=GoalStatus.STATUS_CANCELED))
    else:
        response.set_result(a)
    a.cancel_goal_async.assert_called_once_with()
    old_done.assert_not_called()
    nav.action.send_goal_async.assert_called_once()
    b_done.assert_called_once()
    assert b_done.call_args.args[0] == nav.goal['state'] == 'canceled'


def test_cancel_b_with_both_acknowledgements_pending(dispatch):
    nav, queue = dispatch
    response_a, done_a = send(nav, queue)
    response_b, done_b = send(nav, queue)
    assert nav.cancel_goal()
    a, b = handle(), handle()
    response_b.set_result(b)
    response_a.set_result(a)
    assert nav.goal_handle is b
    assert nav.goal['state'] == 'canceling'
    for h in (a, b):
        h.cancel_goal_async.assert_called_once_with()
    b.get_result_async.return_value.set_result(SimpleNamespace(status=GoalStatus.STATUS_CANCELED))
    done_a.assert_not_called()
    assert done_b.call_args.args[0] == 'canceled'


def test_rejection_after_cancel_skips_retries(dispatch):
    nav, queue = dispatch
    response, done = send(nav, queue)
    assert nav.cancel_goal()
    response.set_result(Mock(accepted=False))
    assert done.call_args.args[0] == 'canceled'
    assert not queue


@pytest.mark.parametrize('already_active', [True, False])
def test_reset_cancels_old_goal_without_restoring_status(dispatch, already_active):
    nav, queue = dispatch
    response, done = send(nav, queue)
    a = handle()
    if already_active:
        response.set_result(a)
    nav.reset()
    if already_active:
        queue.popleft()()
        a.get_result_async.return_value.set_result(SimpleNamespace(status=GoalStatus.STATUS_CANCELED))
    else:
        response.set_result(a)
    a.cancel_goal_async.assert_called_once_with()
    done.assert_not_called()
    assert nav.goal is nav.goal_handle is None


def test_interrupt_before_rejected_goal_retry(dispatch, monkeypatch):
    from robot_console.experiments import BatchGate
    from robot_console.stopping import StopCoordinator
    nav, queue = dispatch
    response, done = send(nav, queue)
    timer = Mock()
    monkeypatch.setattr('robot_console.navigation.threading.Timer', timer)
    response.set_result(SimpleNamespace(accepted=False))
    resend = timer.call_args.args[1]
    procs = Mock()
    procs.status.return_value = []
    StopCoordinator(Mock(), Mock(), nav, nav.node, procs, BatchGate()).stop('interrupt')
    resend()
    while queue:
        queue.popleft()()
    nav.action.send_goal_async.assert_called_once()
    assert done.call_args.args[0] == 'canceled'


def test_batch_abort_after_enqueue_prevents_executor_dispatch(dispatch):
    nav, queue = dispatch
    aborted, done = threading.Event(), Mock()
    nav.send_goal(1, 2, 0, on_done=done, aborted=aborted.is_set)
    aborted.set()
    queue.popleft()()
    nav.action.send_goal_async.assert_not_called()
    assert done.call_args.args[0] == 'canceled'
