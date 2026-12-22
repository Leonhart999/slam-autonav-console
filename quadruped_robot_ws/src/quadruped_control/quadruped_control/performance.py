"""Deterministic control-performance oracle used by ROS and release scenarios."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ControlProfile:
    loop_period_ms: float = 2.0
    loop_jitter_ms: float = 0.08
    host_latency_us: float = 18.0
    mpc_solve_time_ms: float = 3.0
    mpc_period_ms: float = 5.0
    mpc_feasible: bool = True
    vertical_force_error_ratio: float = 0.04
    friction_utilization: float = 0.78
    torque_tracking_error_ratio: float = 0.06
    saturation_ratio: float = 0.04
    continuous_saturation_ms: float = 90.0
    mode_switch_torque_slew_nm_s: float = 120.0
    policy_action: float = 0.7


@dataclass(frozen=True)
class ControlOutcome:
    state: int
    state_name: str
    loop_period_ms: float
    loop_p99_ms: float
    loop_max_ms: float
    host_latency_us: float
    mpc_solve_time_ms: float
    mpc_budget_ms: float
    mpc_fallback: bool
    vertical_force_error_ratio: float
    friction_utilization: float
    torque_tracking_error_ratio: float
    saturation_ratio: float
    continuous_saturation_ms: float
    mode_switch_torque_slew_nm_s: float
    command_clamped: bool
    safe_to_execute: bool
    reason: str


def validate_profile(profile):
    numeric = (
        profile.loop_period_ms, profile.loop_jitter_ms, profile.host_latency_us,
        profile.mpc_solve_time_ms, profile.mpc_period_ms,
        profile.vertical_force_error_ratio, profile.friction_utilization,
        profile.torque_tracking_error_ratio, profile.saturation_ratio,
        profile.continuous_saturation_ms, profile.mode_switch_torque_slew_nm_s,
        profile.policy_action,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "control profile values must be finite"
    if profile.loop_period_ms <= 0.0 or profile.mpc_period_ms <= 0.0:
        return False, "control and MPC periods must be positive"
    if any(value < 0.0 for value in numeric[:-1]):
        return False, "control profile magnitudes must be non-negative"
    if profile.vertical_force_error_ratio > 2.0 or profile.friction_utilization > 2.0:
        return False, "force ratios must not exceed 2.0"
    if profile.torque_tracking_error_ratio > 2.0 or profile.saturation_ratio > 1.0:
        return False, "torque ratios outside supported range"
    return True, "control profile valid"


def evaluate_control(profile):
    valid, reason = validate_profile(profile)
    if not valid:
        return ControlOutcome(
            3, "UNSAFE", profile.loop_period_ms, math.inf, math.inf,
            profile.host_latency_us, profile.mpc_solve_time_ms,
            0.8 * profile.mpc_period_ms, False,
            profile.vertical_force_error_ratio, profile.friction_utilization,
            profile.torque_tracking_error_ratio, profile.saturation_ratio,
            profile.continuous_saturation_ms, profile.mode_switch_torque_slew_nm_s,
            False, False, reason,
        )

    loop_p99 = profile.loop_period_ms + 2.326 * profile.loop_jitter_ms
    loop_max = profile.loop_period_ms + 4.0 * profile.loop_jitter_ms
    fallback = not profile.mpc_feasible
    command_clamped = abs(profile.policy_action) > 1.0
    violations = []
    unsafe = []
    if loop_p99 > profile.loop_period_ms * 1.1:
        unsafe.append("control loop P99 exceeded 110% period")
    if loop_max > profile.loop_period_ms * 1.5:
        unsafe.append("control loop maximum exceeded 150% period")
    if profile.host_latency_us > 100.0:
        violations.append("host latency exceeded 100 us")
    if profile.mpc_feasible and profile.mpc_solve_time_ms > 0.8 * profile.mpc_period_ms:
        violations.append("MPC solve time exceeded 80% budget")
    if profile.vertical_force_error_ratio > 0.10:
        violations.append("vertical force error exceeded 10%")
    if profile.friction_utilization > 1.0:
        unsafe.append("friction cone violated")
    if profile.torque_tracking_error_ratio > 0.10:
        violations.append("torque tracking error exceeded 10%")
    if profile.saturation_ratio > 0.10 or profile.continuous_saturation_ms > 200.0:
        violations.append("torque saturation budget exceeded")
    if profile.mode_switch_torque_slew_nm_s > 250.0:
        violations.append("mode switch torque slew exceeded limit")

    if unsafe:
        state, state_name, safe = 3, "UNSAFE", False
        reasons = unsafe + violations
    elif fallback:
        state, state_name, safe = 2, "FALLBACK", True
        reasons = ["MPC infeasible; deterministic fallback active"] + violations
    elif violations:
        state, state_name, safe = 1, "DEGRADED", True
        reasons = violations
    else:
        state, state_name, safe = 0, "NOMINAL", True
        reasons = ["control metrics within 0.8.0 limits"]
    if command_clamped:
        reasons.append("policy action clamped to [-1, 1]")
    return ControlOutcome(
        state, state_name, profile.loop_period_ms, loop_p99, loop_max,
        profile.host_latency_us, profile.mpc_solve_time_ms,
        0.8 * profile.mpc_period_ms, fallback,
        profile.vertical_force_error_ratio, profile.friction_utilization,
        profile.torque_tracking_error_ratio, profile.saturation_ratio,
        profile.continuous_saturation_ms, profile.mode_switch_torque_slew_nm_s,
        command_clamped, safe, "; ".join(reasons),
    )
