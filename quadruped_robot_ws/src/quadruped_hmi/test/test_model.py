import math

from quadruped_hmi.model import (
    HmiProfile, evaluate_hmi, indicator_for, validate_operator_command, validate_profile,
)


def test_nominal_hmi_profile():
    outcome = evaluate_hmi(HmiProfile())
    assert outcome.state_name == "NORMAL"
    assert outcome.reconnect_success_ratio == 1.0
    assert outcome.safe_to_operate


def test_latency_reconnect_and_logs_degrade_release_quality():
    outcome = evaluate_hmi(HmiProfile(
        remote_latency_ms=220.0, reconnect_successes=18,
        log_completeness_ratio=0.98,
    ))
    assert outcome.state_name == "DEGRADED"
    assert outcome.safe_to_operate


def test_invalid_mapping_and_dead_link_fail_closed():
    mapping = evaluate_hmi(HmiProfile(command_mapping_valid=False))
    link = evaluate_hmi(HmiProfile(link_quality_ratio=0.0))
    assert mapping.state_name == "UNSAFE" and not mapping.safe_to_operate
    assert link.state_name == "UNSAFE" and not link.safe_to_operate


def test_operator_command_mapping_and_app_gate():
    accepted = validate_operator_command(HmiProfile(), "remote", "trot", 0.3, 0.1)
    rejected = validate_operator_command(
        HmiProfile(app_connected=False), "app", "stand", 0.0, 0.0
    )
    assert accepted.accepted and accepted.mapped_target == "TROT"
    assert not rejected.accepted


def test_indicator_mapping_and_nonfinite_profile():
    assert indicator_for("IDLE", "READY", "NORMAL", "HEALTHY") == ("BLUE_IDLE", False)
    assert indicator_for("TROT", "SAFE_STOP", "NORMAL", "HEALTHY") == ("RED_ALARM", True)
    assert not validate_profile(HmiProfile(remote_latency_ms=math.nan))[0]
