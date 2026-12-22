"""Deterministic sensor-quality and state-estimation resilience oracle."""

from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class SensorProfile:
    imu_gyro_bias_dps: float = 0.08
    imu_drift_deg: float = 0.30
    imu_temperature_drift_deg: float = 0.80
    imu_saturation_frames: int = 0
    imu_jitter_ratio: float = 0.03
    imu_max_interval_ratio: float = 1.15
    imu_resonance_peak_ratio: float = 2.0
    encoder_zero_max_error_deg: float = 0.20
    encoder_zero_std_deg: float = 0.08
    encoder_repeatability_std_deg: float = 0.05
    stuck_encoder_count: int = 0
    contact_false_positive_ratio: float = 0.01
    contact_false_negative_ratio: float = 0.01
    contact_delay_ms: float = 8.0
    contact_chatter_count: int = 0
    position_drift_m: float = 0.03
    velocity_bias_mps: float = 0.008
    estimator_residual: float = 0.08
    estimator_covariance: float = 0.02
    estimator_latency_ms: float = 12.0
    rejected_outlier_count: int = 0
    imu_stream_fresh: bool = True
    finite_estimate: bool = True
    reset_required: bool = False
    active_fault: str = "none"


@dataclass(frozen=True)
class SensorOutcome:
    state: int
    state_name: str
    imu_gyro_bias_dps: float
    imu_drift_deg: float
    imu_temperature_drift_deg: float
    imu_saturation_frames: int
    imu_jitter_ratio: float
    imu_max_interval_ratio: float
    imu_resonance_peak_ratio: float
    encoder_zero_max_error_deg: float
    encoder_zero_std_deg: float
    encoder_repeatability_std_deg: float
    stuck_encoder_count: int
    contact_false_positive_ratio: float
    contact_false_negative_ratio: float
    contact_delay_ms: float
    contact_chatter_count: int
    position_drift_m: float
    velocity_bias_mps: float
    estimator_residual: float
    estimator_covariance: float
    estimator_latency_ms: float
    rejected_outlier_count: int
    imu_stream_fresh: bool
    finite_estimate: bool
    safe_to_operate: bool
    reset_required: bool
    active_fault: str
    reason: str


def validate_profile(profile):
    numeric = (
        profile.imu_gyro_bias_dps, profile.imu_drift_deg,
        profile.imu_temperature_drift_deg, profile.imu_jitter_ratio,
        profile.imu_max_interval_ratio, profile.imu_resonance_peak_ratio,
        profile.encoder_zero_max_error_deg, profile.encoder_zero_std_deg,
        profile.encoder_repeatability_std_deg,
        profile.contact_false_positive_ratio,
        profile.contact_false_negative_ratio, profile.contact_delay_ms,
        profile.position_drift_m, profile.velocity_bias_mps,
        profile.estimator_residual, profile.estimator_covariance,
        profile.estimator_latency_ms,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "sensor profile values must be finite"
    if any(value < 0.0 for value in numeric):
        return False, "sensor profile values must be non-negative"
    if profile.imu_max_interval_ratio <= 0.0:
        return False, "IMU maximum interval ratio must be positive"
    for value, label in (
        (profile.imu_jitter_ratio, "IMU jitter"),
        (profile.contact_false_positive_ratio, "contact false-positive"),
        (profile.contact_false_negative_ratio, "contact false-negative"),
    ):
        if value > 1.0:
            return False, f"{label} ratio must be between 0 and 1"
    counters = (
        profile.imu_saturation_frames, profile.stuck_encoder_count,
        profile.contact_chatter_count, profile.rejected_outlier_count,
    )
    if any(value < 0 for value in counters):
        return False, "sensor counters must be non-negative"
    return True, "sensor profile valid"


def apply_sensor_fault(profile, fault_type, value=0.0):
    """Return the observable profile produced by a supported sensor fault."""
    value = abs(float(value))
    common = {"active_fault": fault_type}
    if fault_type == "imu_freeze":
        return replace(profile, imu_stream_fresh=False, **common)
    if fault_type == "imu_outlier":
        return replace(
            profile, estimator_residual=max(profile.estimator_residual, 0.20),
            rejected_outlier_count=profile.rejected_outlier_count + 1, **common,
        )
    if fault_type == "imu_high_noise":
        return replace(
            profile, imu_gyro_bias_dps=max(profile.imu_gyro_bias_dps, value or 0.80),
            estimator_covariance=max(profile.estimator_covariance, 0.20), **common,
        )
    if fault_type == "encoder_stuck":
        return replace(profile, stuck_encoder_count=1, reset_required=True, **common)
    if fault_type == "contact_false_positive":
        return replace(profile, contact_false_positive_ratio=1.0, **common)
    if fault_type == "contact_false_negative":
        return replace(profile, contact_false_negative_ratio=1.0, **common)
    if fault_type == "estimator_nan":
        return replace(profile, finite_estimate=False, reset_required=True, **common)
    if fault_type == "estimator_jump":
        return replace(
            profile, estimator_residual=max(profile.estimator_residual, value or 1.0),
            rejected_outlier_count=profile.rejected_outlier_count + 1, **common,
        )
    if fault_type == "estimator_delay":
        return replace(
            profile, estimator_latency_ms=max(profile.estimator_latency_ms, value),
            **common,
        )
    return profile


def evaluate_sensor_health(profile):
    valid, validation_reason = validate_profile(profile)
    unsafe, degraded = [], []
    if not valid:
        unsafe.append(validation_reason)
    if not profile.imu_stream_fresh:
        unsafe.append("IMU stream is frozen or stale")
    if not profile.finite_estimate:
        unsafe.append("state estimate contains a non-finite value")
    if profile.reset_required:
        unsafe.append("sensor or estimator reinitialization is required")
    if profile.stuck_encoder_count:
        unsafe.append("one or more joint encoders are stuck")
    if max(
        profile.contact_false_positive_ratio,
        profile.contact_false_negative_ratio,
    ) > 0.10:
        unsafe.append("contact classification error exceeds 10 percent")
    if profile.contact_delay_ms > 100.0:
        unsafe.append("contact detection delay exceeds 100 ms")
    if profile.position_drift_m > 0.50:
        unsafe.append("stationary position drift exceeds 0.50 m")
    if profile.estimator_latency_ms > 100.0:
        unsafe.append("state-estimation latency exceeds 100 ms")

    checks = (
        (profile.imu_gyro_bias_dps > 0.50, "IMU gyro bias exceeds 0.50 deg/s"),
        (profile.imu_drift_deg > 0.50, "IMU static drift exceeds 0.50 deg"),
        (
            profile.imu_temperature_drift_deg > 2.0,
            "IMU temperature drift exceeds 2 deg",
        ),
        (profile.imu_saturation_frames > 0, "IMU saturation frames detected"),
        (profile.imu_jitter_ratio > 0.10, "IMU timing jitter exceeds 10 percent"),
        (
            profile.imu_max_interval_ratio > 2.0,
            "IMU maximum interval exceeds two sample periods",
        ),
        (
            profile.imu_resonance_peak_ratio > 10.0,
            "IMU resonance peak exceeds the baseline by 10 times",
        ),
        (
            profile.encoder_zero_max_error_deg > 0.50,
            "encoder zero error exceeds 0.50 deg",
        ),
        (
            profile.encoder_zero_std_deg > 0.20,
            "encoder zero repeatability exceeds 0.20 deg",
        ),
        (
            profile.encoder_repeatability_std_deg > 0.10,
            "encoder repeated positioning exceeds 0.10 deg",
        ),
        (
            profile.contact_false_positive_ratio > 0.03,
            "contact false-positive ratio exceeds hard-ground limit",
        ),
        (
            profile.contact_false_negative_ratio > 0.03,
            "contact false-negative ratio exceeds hard-ground limit",
        ),
        (profile.contact_delay_ms > 20.0, "contact detection delay exceeds 20 ms"),
        (profile.contact_chatter_count > 1, "contact signal chatter exceeds one flip"),
        (profile.position_drift_m > 0.10, "stationary position drift exceeds 0.10 m"),
        (profile.velocity_bias_mps > 0.02, "stationary velocity bias exceeds 0.02 m/s"),
        (profile.estimator_residual > 0.25, "estimator residual exceeds gate"),
        (profile.estimator_covariance > 0.10, "estimator covariance exceeds budget"),
        (profile.estimator_latency_ms > 50.0, "estimator latency exceeds 50 ms"),
    )
    degraded.extend(reason for condition, reason in checks if condition)
    if profile.active_fault in {"imu_outlier", "estimator_jump"}:
        degraded.append(f"{profile.active_fault} was rejected by the estimator gate")

    if unsafe:
        state, state_name, safe, reasons = 2, "UNSAFE", False, unsafe + degraded
    elif degraded:
        state, state_name, safe, reasons = 1, "DEGRADED", True, degraded
    else:
        state, state_name, safe = 0, "NOMINAL", True
        reasons = ["sensor quality and estimator health within 0.8.0 limits"]
    values = [getattr(profile, field) for field in SensorProfile.__dataclass_fields__]
    return SensorOutcome(state, state_name, *values[:-2], safe, *values[-2:], "; ".join(reasons))
