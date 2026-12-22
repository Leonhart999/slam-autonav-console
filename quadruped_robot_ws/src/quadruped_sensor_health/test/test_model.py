import math

from quadruped_sensor_health.model import (
    SensorProfile, apply_sensor_fault, evaluate_sensor_health, validate_profile,
)


def test_nominal_sensor_profile_is_safe():
    outcome = evaluate_sensor_health(SensorProfile())
    assert outcome.state_name == "NOMINAL"
    assert outcome.safe_to_operate


def test_quality_thresholds_degrade_without_stopping():
    outcome = evaluate_sensor_health(SensorProfile(
        imu_jitter_ratio=0.12, encoder_zero_max_error_deg=0.60,
    ))
    assert outcome.state_name == "DEGRADED"
    assert outcome.safe_to_operate


def test_frozen_imu_and_nonfinite_estimate_fail_closed():
    frozen = evaluate_sensor_health(apply_sensor_fault(SensorProfile(), "imu_freeze"))
    nan = evaluate_sensor_health(apply_sensor_fault(SensorProfile(), "estimator_nan"))
    assert frozen.state_name == "UNSAFE" and not frozen.safe_to_operate
    assert nan.state_name == "UNSAFE" and nan.reset_required


def test_outlier_and_jump_are_rejected_with_degraded_state():
    outlier = evaluate_sensor_health(apply_sensor_fault(SensorProfile(), "imu_outlier"))
    jump = evaluate_sensor_health(
        apply_sensor_fault(SensorProfile(), "estimator_jump", 1.0)
    )
    assert outlier.state_name == "DEGRADED" and outlier.safe_to_operate
    assert jump.rejected_outlier_count == 1 and jump.safe_to_operate


def test_contact_and_encoder_faults_are_unsafe():
    contact = evaluate_sensor_health(
        apply_sensor_fault(SensorProfile(), "contact_false_negative")
    )
    encoder = evaluate_sensor_health(
        apply_sensor_fault(SensorProfile(), "encoder_stuck")
    )
    assert not contact.safe_to_operate
    assert not encoder.safe_to_operate and encoder.reset_required


def test_validation_rejects_nonfinite_and_invalid_ratios():
    assert not validate_profile(SensorProfile(estimator_latency_ms=math.inf))[0]
    assert not validate_profile(SensorProfile(imu_jitter_ratio=1.1))[0]
