"""Deterministic actuator, thermal, limit, and feedback oracle."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ActuatorProfile:
    commanded_torque_nm: float = 24.0
    torque_calibration_error_ratio: float = 0.04
    requested_position_rad: float = 0.0
    soft_limit_rad: float = 1.50
    torque_limit_nm: float = 40.0
    load_ratio: float = 0.50
    motor_current_a: float = 8.0
    overcurrent_a: float = 30.0
    initial_temperature_c: float = 25.0
    ambient_temperature_c: float = 25.0
    elapsed_seconds: float = 60.0
    derate_temperature_c: float = 75.0
    stop_temperature_c: float = 90.0
    command_latency_ms: float = 1.2
    feedback_drop_rate: float = 0.00005
    bus_connected: bool = True


@dataclass(frozen=True)
class ActuatorOutcome:
    state: int
    state_name: str
    commanded_torque_nm: float
    actual_torque_nm: float
    motor_temperature_c: float
    motor_current_a: float
    applied_position_rad: float
    soft_limit_active: bool
    torque_saturated: bool
    torque_derate_ratio: float
    command_latency_ms: float
    feedback_drop_rate: float
    safe_to_operate: bool
    reason: str


def validate_profile(profile):
    numeric = (
        profile.commanded_torque_nm, profile.torque_calibration_error_ratio,
        profile.requested_position_rad, profile.soft_limit_rad, profile.torque_limit_nm,
        profile.load_ratio, profile.motor_current_a, profile.overcurrent_a,
        profile.initial_temperature_c, profile.ambient_temperature_c,
        profile.elapsed_seconds, profile.derate_temperature_c,
        profile.stop_temperature_c, profile.command_latency_ms, profile.feedback_drop_rate,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "actuator profile values must be finite"
    if profile.soft_limit_rad <= 0.0 or profile.torque_limit_nm <= 0.0:
        return False, "actuator limits must be positive"
    if not 0.0 <= profile.torque_calibration_error_ratio <= 1.0:
        return False, "torque calibration error must be between 0 and 1"
    if not 0.0 <= profile.load_ratio <= 2.0:
        return False, "load ratio must be between 0 and 2"
    if profile.elapsed_seconds < 0.0 or profile.command_latency_ms < 0.0:
        return False, "time values must be non-negative"
    if not 0.0 <= profile.feedback_drop_rate <= 1.0:
        return False, "feedback drop rate must be between 0 and 1"
    if profile.derate_temperature_c >= profile.stop_temperature_c:
        return False, "derate temperature must be below stop temperature"
    return True, "actuator profile valid"


def evaluate_actuator(profile):
    valid, reason = validate_profile(profile)
    if not valid:
        return ActuatorOutcome(
            3, "PROTECTED", 0.0, 0.0, profile.initial_temperature_c,
            profile.motor_current_a, 0.0, False, False, 0.0,
            profile.command_latency_ms, profile.feedback_drop_rate, False, reason,
        )
    thermal_fraction = 1.0 - math.exp(-profile.elapsed_seconds / 300.0)
    steady_rise = 70.0 * profile.load_ratio ** 2
    temperature = (
        profile.ambient_temperature_c
        + (profile.initial_temperature_c - profile.ambient_temperature_c)
        * math.exp(-profile.elapsed_seconds / 300.0)
        + steady_rise * thermal_fraction
    )
    applied_position = max(
        -profile.soft_limit_rad, min(profile.soft_limit_rad, profile.requested_position_rad)
    )
    soft_limit = applied_position != profile.requested_position_rad
    clamped_torque = max(
        -profile.torque_limit_nm, min(profile.torque_limit_nm, profile.commanded_torque_nm)
    )
    saturated = clamped_torque != profile.commanded_torque_nm
    derate_ratio = 1.0
    state, state_name, safe = 0, "NORMAL", True
    reasons = []
    if not profile.bus_connected:
        state, state_name, safe = 3, "PROTECTED", False
        derate_ratio = 0.0
        reasons.append("joint bus disconnected")
    elif profile.motor_current_a >= profile.overcurrent_a:
        state, state_name, safe = 3, "PROTECTED", False
        derate_ratio = 0.0
        reasons.append("overcurrent protection active")
    elif temperature >= profile.stop_temperature_c:
        state, state_name, safe = 3, "PROTECTED", False
        derate_ratio = 0.0
        reasons.append("overtemperature stop active")
    elif temperature >= profile.derate_temperature_c:
        state, state_name = 2, "DERATED"
        derate_ratio = max(
            0.2,
            (profile.stop_temperature_c - temperature)
            / (profile.stop_temperature_c - profile.derate_temperature_c),
        )
        reasons.append("thermal torque derating active")
    elif profile.command_latency_ms > 2.0 or profile.feedback_drop_rate > 0.0001:
        state, state_name = 1, "DEGRADED"
        reasons.append("actuator communication quality degraded")
    if soft_limit:
        reasons.append("soft position limit active")
    if saturated:
        reasons.append("torque command saturated")
    if not reasons:
        reasons.append("actuator metrics within 0.8.0 limits")
    actual_torque = clamped_torque * (1.0 - profile.torque_calibration_error_ratio)
    actual_torque *= derate_ratio
    return ActuatorOutcome(
        state, state_name, clamped_torque, actual_torque, temperature,
        profile.motor_current_a, applied_position, soft_limit, saturated,
        derate_ratio, profile.command_latency_ms, profile.feedback_drop_rate,
        safe, "; ".join(reasons),
    )
