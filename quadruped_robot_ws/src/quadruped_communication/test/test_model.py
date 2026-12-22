import math

from quadruped_communication.model import (
    CommunicationProfile, evaluate_communication, validate_profile,
)


def test_nominal_communication_profile():
    outcome = evaluate_communication(CommunicationProfile())
    assert outcome.state_name == "HEALTHY"
    assert outcome.command_link_alive and outcome.remote_control_link_alive
    assert outcome.safe_to_operate


def test_can_budget_and_errors_degrade_without_false_stop():
    load = evaluate_communication(CommunicationProfile(can_load_ratio=0.75))
    errors = evaluate_communication(CommunicationProfile(can_error_count_growth=2))
    assert load.state_name == "DEGRADED" and load.safe_to_operate
    assert errors.state_name == "DEGRADED" and errors.safe_to_operate


def test_stale_links_fail_closed():
    host = evaluate_communication(CommunicationProfile(command_age_seconds=0.8))
    remote = evaluate_communication(CommunicationProfile(remote_control_age_seconds=0.8))
    assert host.state_name == "STALE" and not host.safe_to_operate
    assert remote.state_name == "STALE" and not remote.safe_to_operate


def test_bus_off_and_malformed_command_are_unsafe():
    bus_off = evaluate_communication(CommunicationProfile(can_bus_off_count=1))
    malformed = evaluate_communication(
        CommunicationProfile(malformed_input_rejected=False)
    )
    assert bus_off.state_name == "UNSAFE"
    assert malformed.state_name == "UNSAFE"
    assert not bus_off.safe_to_operate and not malformed.safe_to_operate


def test_nonfinite_communication_profile_is_rejected():
    valid, _ = validate_profile(CommunicationProfile(api_latency_ms=math.inf))
    assert not valid
