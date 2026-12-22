import pytest

from warehouse_robot_mission.mission_control import MissionControl


def test_start_creates_active_running_mission():
    control = MissionControl()
    decision = control.start('M-001')
    assert decision.accepted
    assert control.active
    assert control.state == MissionControl.RUNNING


def test_empty_id_rejected():
    with pytest.raises(ValueError):
        MissionControl().start(' ')


def test_second_active_mission_rejected():
    control = MissionControl()
    control.start('M-001')
    assert not control.start('M-002').accepted


def test_pause_and_resume_happy_path():
    control = MissionControl()
    control.start('M-001')
    assert control.pause('M-001').accepted
    assert control.state == MissionControl.PAUSED
    assert control.resume('M-001').accepted
    assert control.state == MissionControl.RUNNING


def test_pause_requires_matching_id():
    control = MissionControl()
    control.start('M-001')
    decision = control.pause('M-999')
    assert not decision.accepted
    assert 'does not match' in decision.message


def test_resume_requires_paused_state():
    control = MissionControl()
    control.start('M-001')
    assert not control.resume('M-001').accepted


def test_cancel_sets_request_without_losing_active_state():
    control = MissionControl()
    control.start('M-001')
    decision = control.cancel('M-001')
    assert decision.accepted
    assert control.cancel_requested
    assert control.active


def test_retry_counter_is_monotonic():
    control = MissionControl()
    control.start('M-001')
    control.add_retry()
    control.add_retry()
    assert control.retry_count == 2


def test_retry_in_inactive_state_rejected():
    with pytest.raises(RuntimeError):
        MissionControl().add_retry()


@pytest.mark.parametrize(
    'terminal,expected',
    [
        ('complete', MissionControl.COMPLETED),
        ('fail', MissionControl.FAILED),
        ('canceled', MissionControl.CANCELED),
    ],
)
def test_terminal_transitions_clear_cancel(terminal, expected):
    control = MissionControl()
    control.start('M-001')
    control.cancel('M-001')
    getattr(control, terminal)()
    assert control.state == expected
    assert not control.cancel_requested
    assert not control.active
