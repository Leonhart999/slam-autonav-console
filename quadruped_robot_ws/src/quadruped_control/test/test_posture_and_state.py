import pytest

from quadruped_control.posture import (
    JOINT_NAMES, LYING_POSTURE, STANDING_POSTURE, interpolate_posture,
    leg_vertical_reach,
)
from quadruped_control.state_machine import MotionStateMachine


def test_standard_posture_contains_12_unique_joints():
    assert len(JOINT_NAMES) == 12
    assert len(set(JOINT_NAMES)) == 12
    assert set(STANDING_POSTURE) == set(JOINT_NAMES)
    assert set(LYING_POSTURE) == set(JOINT_NAMES)


def test_posture_interpolation_is_bounded():
    zero = {name: 0.0 for name in JOINT_NAMES}
    middle = interpolate_posture(zero, STANDING_POSTURE, 0.5)
    assert middle["front_left_hip_flexion"] == pytest.approx(0.325)


def test_state_machine_accepts_nominal_chain_and_idempotency():
    machine = MotionStateMachine()
    for state in ("STAND", "WALK", "TROT", "STAND", "IDLE"):
        assert machine.request(state).accepted
    assert machine.request("IDLE").accepted


def test_state_machine_rejects_idle_to_walk():
    result = MotionStateMachine().request("WALK")
    assert not result.accepted
    assert result.error_code == 2
    assert result.state == "IDLE"


def test_lie_down_is_a_bounded_posture_transition():
    middle = interpolate_posture(STANDING_POSTURE, LYING_POSTURE, 0.5)
    for name in JOINT_NAMES:
        low = min(STANDING_POSTURE[name], LYING_POSTURE[name])
        high = max(STANDING_POSTURE[name], LYING_POSTURE[name])
        assert low <= middle[name] <= high
    vertical_travel = abs(
        leg_vertical_reach(STANDING_POSTURE) - leg_vertical_reach(LYING_POSTURE)
    )
    assert vertical_travel <= 0.3


def test_safe_stop_requires_explicit_recovery_before_motion():
    machine = MotionStateMachine()
    assert machine.request("STAND").accepted
    assert machine.request("WALK").accepted
    machine.emergency_stop("test")
    assert not machine.request("WALK").accepted
    recovery = machine.recover()
    assert recovery.accepted
    assert recovery.state == "STAND"
    assert machine.request("WALK").accepted


def test_lie_down_requires_leaving_active_gait_first():
    machine = MotionStateMachine()
    assert machine.request("STAND").accepted
    assert machine.request("WALK").accepted
    assert not machine.request("LIE_DOWN").accepted
    assert machine.request("STAND").accepted
    assert machine.request("LIE_DOWN").accepted
