"""ROS-independent validation for safety-critical sensor inputs."""

import math


def validate_source_timestamp(
    now_sec,
    stamp_sec,
    timeout_sec,
    future_tolerance_sec=0.15,
):
    """Return an empty string when a source timestamp is acceptable."""
    values = (now_sec, stamp_sec, timeout_sec, future_tolerance_sec)
    if not all(math.isfinite(float(value)) for value in values):
        return 'timestamp_invalid'
    if float(timeout_sec) <= 0.0 or float(future_tolerance_sec) < 0.0:
        raise ValueError('timestamp tolerances must be valid')
    age = float(now_sec) - float(stamp_sec)
    if age < -float(future_tolerance_sec):
        return 'timestamp_future'
    if age > float(timeout_sec):
        return 'timestamp_stale'
    return ''


def validate_scan(ranges, range_min, range_max):
    """Validate scan metadata and reject NaN samples (infinity is valid)."""
    if not math.isfinite(float(range_min)) or not math.isfinite(float(range_max)):
        return 'invalid_value'
    if float(range_min) < 0.0 or float(range_max) <= float(range_min):
        return 'invalid_value'
    if not ranges:
        return 'empty'
    if any(math.isnan(float(value)) for value in ranges):
        return 'invalid_value'
    return ''


def validate_odom(values):
    """Reject non-finite pose, orientation, velocity, or covariance values."""
    if not values or not all(math.isfinite(float(value)) for value in values):
        return 'invalid_value'
    return ''


def validate_battery(percentage):
    """Require a known normalized battery percentage."""
    value = float(percentage)
    if not math.isfinite(value) or value < 0.0 or value > 1.0:
        return 'invalid_value'
    return ''


def validate_localization(position_variance, yaw_variance, data_age_sec):
    """Validate the numeric fields used by localization safety gating."""
    values = (position_variance, yaw_variance, data_age_sec)
    if not all(math.isfinite(float(value)) for value in values):
        return 'invalid_value'
    if any(float(value) < 0.0 for value in values):
        return 'invalid_value'
    return ''
