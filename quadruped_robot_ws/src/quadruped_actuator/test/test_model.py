import math

from quadruped_actuator.model import ActuatorProfile, evaluate_actuator, validate_profile


def test_nominal_actuator_profile():
    outcome = evaluate_actuator(ActuatorProfile())
    assert outcome.state_name == "NORMAL"
    assert outcome.safe_to_operate
    assert abs(outcome.actual_torque_nm - 23.04) < 1e-9


def test_soft_limit_clamps_requested_position():
    outcome = evaluate_actuator(ActuatorProfile(requested_position_rad=2.0))
    assert outcome.soft_limit_active
    assert outcome.applied_position_rad == 1.5
    assert outcome.safe_to_operate


def test_overcurrent_enters_protected_state():
    outcome = evaluate_actuator(ActuatorProfile(motor_current_a=35.0))
    assert outcome.state_name == "PROTECTED"
    assert outcome.actual_torque_nm == 0.0
    assert not outcome.safe_to_operate


def test_temperature_derates_before_stop():
    outcome = evaluate_actuator(
        ActuatorProfile(initial_temperature_c=80.0, elapsed_seconds=0.0)
    )
    assert outcome.state_name == "DERATED"
    assert 0.0 < outcome.torque_derate_ratio < 1.0


def test_bus_disconnect_fails_closed():
    outcome = evaluate_actuator(ActuatorProfile(bus_connected=False))
    assert outcome.state_name == "PROTECTED"
    assert not outcome.safe_to_operate


def test_nonfinite_profile_is_rejected():
    valid, _ = validate_profile(ActuatorProfile(command_latency_ms=math.inf))
    assert not valid
