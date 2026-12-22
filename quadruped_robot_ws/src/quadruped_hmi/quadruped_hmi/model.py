"""Deterministic remote-control, APP, indicator, and traceability oracle."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class HmiProfile:
    remote_latency_ms: float = 80.0
    remote_jitter_ms: float = 20.0
    link_quality_ratio: float = 0.95
    packet_loss_ratio: float = 0.01
    command_mapping_valid: bool = True
    indicator_mapping_valid: bool = True
    app_connected: bool = True
    state_synchronized: bool = True
    reconnect_attempts: int = 20
    reconnect_successes: int = 20
    log_completeness_ratio: float = 1.0
    timestamp_continuous: bool = True
    request_rate_hz: float = 500.0
    request_memory_growth_ratio: float = 0.01


@dataclass(frozen=True)
class HmiOutcome:
    state: int
    state_name: str
    remote_latency_ms: float
    remote_jitter_ms: float
    link_quality_ratio: float
    packet_loss_ratio: float
    app_connected: bool
    state_synchronized: bool
    reconnect_success_ratio: float
    log_completeness_ratio: float
    timestamp_continuous: bool
    request_rate_hz: float
    request_memory_growth_ratio: float
    safe_to_operate: bool
    reason: str


@dataclass(frozen=True)
class CommandDecision:
    accepted: bool
    error_code: int
    message: str
    mapped_target: str
    emergency_stop: bool


def validate_profile(profile):
    numeric = (
        profile.remote_latency_ms, profile.remote_jitter_ms,
        profile.link_quality_ratio, profile.packet_loss_ratio,
        profile.log_completeness_ratio, profile.request_rate_hz,
        profile.request_memory_growth_ratio,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "HMI profile values must be finite"
    if any(value < 0.0 for value in numeric):
        return False, "HMI profile values must be non-negative"
    for value, label in (
        (profile.link_quality_ratio, "link quality"),
        (profile.packet_loss_ratio, "packet loss"),
        (profile.log_completeness_ratio, "log completeness"),
        (profile.request_memory_growth_ratio, "memory growth"),
    ):
        if value > 1.0:
            return False, f"{label} ratio must be between 0 and 1"
    if profile.reconnect_attempts < 0 or profile.reconnect_successes < 0:
        return False, "reconnect counters must be non-negative"
    if profile.reconnect_successes > profile.reconnect_attempts:
        return False, "reconnect successes cannot exceed attempts"
    return True, "HMI profile valid"


def evaluate_hmi(profile):
    valid, reason = validate_profile(profile)
    if not valid:
        return HmiOutcome(
            2, "UNSAFE", profile.remote_latency_ms, profile.remote_jitter_ms,
            profile.link_quality_ratio, profile.packet_loss_ratio,
            profile.app_connected, profile.state_synchronized, 0.0,
            profile.log_completeness_ratio, profile.timestamp_continuous,
            profile.request_rate_hz, profile.request_memory_growth_ratio,
            False, reason,
        )
    reconnect_ratio = (
        1.0 if profile.reconnect_attempts == 0
        else profile.reconnect_successes / profile.reconnect_attempts
    )
    unsafe, degraded = [], []
    if not profile.command_mapping_valid:
        unsafe.append("operator command mapping is invalid")
    if profile.link_quality_ratio == 0.0 or profile.packet_loss_ratio > 0.20:
        unsafe.append("operator link is unavailable")
    if profile.remote_latency_ms > 200.0:
        degraded.append("remote-control latency exceeded 200 ms")
    if profile.remote_jitter_ms > 50.0:
        degraded.append("remote-control jitter exceeded 50 ms")
    if profile.link_quality_ratio < 0.80 or profile.packet_loss_ratio > 0.05:
        degraded.append("operator link quality is degraded")
    if not profile.indicator_mapping_valid:
        degraded.append("indicator mapping is incomplete")
    if not profile.app_connected:
        degraded.append("APP is disconnected")
    if not profile.state_synchronized:
        degraded.append("APP state is not synchronized")
    if reconnect_ratio < 0.95:
        degraded.append("APP reconnect success ratio is below 95 percent")
    if profile.log_completeness_ratio < 1.0 or not profile.timestamp_continuous:
        degraded.append("operator log is incomplete or discontinuous")
    if profile.request_rate_hz > 1000.0:
        degraded.append("operator interface request rate exceeded budget")
    if profile.request_memory_growth_ratio > 0.05:
        degraded.append("operator interface memory growth exceeded 5 percent")
    if unsafe:
        state, state_name, safe, reasons = 2, "UNSAFE", False, unsafe + degraded
    elif degraded:
        state, state_name, safe, reasons = 1, "DEGRADED", True, degraded
    else:
        state, state_name, safe = 0, "NORMAL", True
        reasons = ["operator interfaces within 0.8.0 limits"]
    return HmiOutcome(
        state, state_name, profile.remote_latency_ms, profile.remote_jitter_ms,
        profile.link_quality_ratio, profile.packet_loss_ratio,
        profile.app_connected, profile.state_synchronized, reconnect_ratio,
        profile.log_completeness_ratio, profile.timestamp_continuous,
        profile.request_rate_hz, profile.request_memory_growth_ratio,
        safe, "; ".join(reasons),
    )


def validate_operator_command(profile, source, command, linear_x, angular_z):
    source = str(source).upper()
    command = str(command).upper()
    if source not in {"REMOTE", "APP"}:
        return CommandDecision(False, 1, "unknown operator source", "", False)
    if not profile.command_mapping_valid:
        return CommandDecision(False, 2, "operator mapping is invalid", "", False)
    if source == "REMOTE" and (
        profile.link_quality_ratio == 0.0 or profile.packet_loss_ratio > 0.20
    ):
        return CommandDecision(False, 3, "remote-control link unavailable", "", False)
    if source == "APP" and (not profile.app_connected or not profile.state_synchronized):
        return CommandDecision(False, 4, "APP is disconnected or unsynchronized", "", False)
    targets = {
        "IDLE": "IDLE", "STAND": "STAND", "WALK": "WALK", "TROT": "TROT",
        "STOP": "STAND", "EMERGENCY_STOP": "SAFE_STOP",
    }
    if command not in targets:
        return CommandDecision(False, 5, "unknown operator command", "", False)
    if not all(math.isfinite(value) for value in (linear_x, angular_z)):
        return CommandDecision(False, 6, "operator motion values must be finite", "", False)
    if abs(linear_x) > 0.5 or abs(angular_z) > 1.0:
        return CommandDecision(False, 7, "operator motion request exceeds bounds", "", False)
    emergency = command == "EMERGENCY_STOP"
    return CommandDecision(True, 0, "operator command accepted", targets[command], emergency)


def indicator_for(robot_state, safety_mode, power_state, communication_state):
    if safety_mode == "SAFE_STOP":
        return "RED_ALARM", True
    if power_state in {"WARNING", "CRITICAL", "PROTECTED"}:
        return "AMBER_RETURN", power_state in {"CRITICAL", "PROTECTED"}
    if communication_state in {"DEGRADED", "STALE", "UNSAFE"}:
        return "AMBER_LINK", communication_state in {"STALE", "UNSAFE"}
    if robot_state == "IDLE":
        return "BLUE_IDLE", False
    return "GREEN_ACTIVE", False
