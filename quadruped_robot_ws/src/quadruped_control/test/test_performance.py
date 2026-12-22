import math

from quadruped_control.performance import ControlProfile, evaluate_control, validate_profile


def test_nominal_profile_meets_control_limits():
    outcome = evaluate_control(ControlProfile())
    assert outcome.state_name == "NOMINAL"
    assert outcome.safe_to_execute
    assert outcome.loop_p99_ms <= outcome.loop_period_ms * 1.1


def test_mpc_failure_uses_safe_fallback():
    outcome = evaluate_control(ControlProfile(mpc_feasible=False))
    assert outcome.state_name == "FALLBACK"
    assert outcome.mpc_fallback
    assert outcome.safe_to_execute


def test_friction_cone_violation_fails_closed():
    outcome = evaluate_control(ControlProfile(friction_utilization=1.05))
    assert outcome.state_name == "UNSAFE"
    assert not outcome.safe_to_execute


def test_policy_action_is_clamped():
    outcome = evaluate_control(ControlProfile(policy_action=1.4))
    assert outcome.command_clamped
    assert outcome.safe_to_execute


def test_nonfinite_profile_is_rejected():
    valid, _ = validate_profile(ControlProfile(loop_jitter_ms=math.nan))
    assert not valid
