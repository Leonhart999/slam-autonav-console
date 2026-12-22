import math

from quadruped_power.model import PowerProfile, evaluate_power, validate_profile


def test_nominal_power_profile():
    outcome = evaluate_power(PowerProfile())
    assert outcome.state_name == "NORMAL"
    assert outcome.safe_to_operate
    assert outcome.estimated_runtime_minutes == 150.0


def test_low_soc_is_tiered_and_speed_limited():
    warning = evaluate_power(PowerProfile(soc_percent=18.0, reference_soc_percent=18.0))
    critical = evaluate_power(PowerProfile(soc_percent=8.0, reference_soc_percent=8.0))
    assert warning.state_name == "WARNING" and warning.speed_limit_ratio == 0.6
    assert critical.state_name == "CRITICAL" and critical.speed_limit_ratio == 0.3
    assert warning.return_home_required and critical.return_home_required


def test_undervoltage_and_overcurrent_fail_closed():
    undervoltage = evaluate_power(PowerProfile(voltage_v=38.0))
    overcurrent = evaluate_power(PowerProfile(current_a=65.0))
    assert undervoltage.state_name == "PROTECTED"
    assert overcurrent.state_name == "PROTECTED"
    assert not undervoltage.safe_to_operate and not overcurrent.safe_to_operate


def test_charging_interlock_stops_motion():
    outcome = evaluate_power(PowerProfile(charging=True))
    assert outcome.state_name == "CHARGING"
    assert outcome.speed_limit_ratio == 0.0


def test_nonfinite_power_profile_is_rejected():
    valid, _ = validate_profile(PowerProfile(load_power_w=math.nan))
    assert not valid
