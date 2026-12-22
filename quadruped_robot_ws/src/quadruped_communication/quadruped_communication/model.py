"""Deterministic CAN, host-link, remote-link, and input-integrity oracle."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CommunicationProfile:
    can_load_ratio: float = 0.55
    can_peak_load_ratio: float = 0.68
    can_error_count_growth: int = 0
    can_bus_off_count: int = 0
    api_latency_ms: float = 45.0
    packet_loss_ratio: float = 0.001
    command_age_seconds: float = 0.10
    remote_control_age_seconds: float = 0.10
    sync_error_ms: float = 4.0
    malformed_input_rejected: bool = True
    link_timeout_seconds: float = 0.50


@dataclass(frozen=True)
class CommunicationOutcome:
    state: int
    state_name: str
    can_load_ratio: float
    can_peak_load_ratio: float
    can_error_count_growth: int
    can_bus_off_count: int
    api_latency_ms: float
    packet_loss_ratio: float
    command_age_seconds: float
    remote_control_age_seconds: float
    sync_error_ms: float
    malformed_input_rejected: bool
    command_link_alive: bool
    remote_control_link_alive: bool
    safe_to_operate: bool
    reason: str


def validate_profile(profile):
    numeric = (
        profile.can_load_ratio, profile.can_peak_load_ratio, profile.api_latency_ms,
        profile.packet_loss_ratio, profile.command_age_seconds,
        profile.remote_control_age_seconds, profile.sync_error_ms,
        profile.link_timeout_seconds,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "communication profile values must be finite"
    if any(value < 0.0 for value in numeric):
        return False, "communication profile values must be non-negative"
    if profile.can_load_ratio > 1.0 or profile.can_peak_load_ratio > 1.0:
        return False, "CAN load ratios must be between 0 and 1"
    if profile.packet_loss_ratio > 1.0:
        return False, "packet loss ratio must be between 0 and 1"
    if profile.can_error_count_growth < 0 or profile.can_bus_off_count < 0:
        return False, "CAN counters must be non-negative"
    if profile.link_timeout_seconds <= 0.0:
        return False, "link timeout must be positive"
    return True, "communication profile valid"


def evaluate_communication(profile):
    valid, reason = validate_profile(profile)
    if not valid:
        return CommunicationOutcome(
            3, "UNSAFE", profile.can_load_ratio, profile.can_peak_load_ratio,
            profile.can_error_count_growth, profile.can_bus_off_count,
            profile.api_latency_ms, profile.packet_loss_ratio,
            profile.command_age_seconds, profile.remote_control_age_seconds,
            profile.sync_error_ms, profile.malformed_input_rejected,
            False, False, False, reason,
        )
    command_alive = profile.command_age_seconds <= profile.link_timeout_seconds
    remote_alive = profile.remote_control_age_seconds <= profile.link_timeout_seconds
    unsafe, stale, degraded = [], [], []
    if profile.can_bus_off_count > 0:
        unsafe.append("CAN bus-off detected")
    if not profile.malformed_input_rejected:
        unsafe.append("malformed command reached control path")
    if profile.packet_loss_ratio > 0.20:
        unsafe.append("packet loss exceeded 20 percent")
    if not command_alive:
        stale.append("host command link stale")
    if not remote_alive:
        stale.append("remote-control link stale")
    if profile.can_load_ratio > 0.70 or profile.can_peak_load_ratio > 0.80:
        degraded.append("CAN utilization exceeded budget")
    if profile.can_error_count_growth > 0:
        degraded.append("CAN error counter increased")
    if profile.api_latency_ms > 200.0:
        degraded.append("host API latency exceeded 200 ms")
    if profile.packet_loss_ratio > 0.05:
        degraded.append("packet loss exceeded 5 percent")
    if profile.sync_error_ms > 10.0:
        degraded.append("multi-source synchronization exceeded 10 ms")
    if unsafe:
        state, state_name, safe, reasons = 3, "UNSAFE", False, unsafe + stale + degraded
    elif stale:
        state, state_name, safe, reasons = 2, "STALE", False, stale + degraded
    elif degraded:
        state, state_name, safe, reasons = 1, "DEGRADED", True, degraded
    else:
        state, state_name, safe = 0, "HEALTHY", True
        reasons = ["communication metrics within 0.8.0 limits"]
    return CommunicationOutcome(
        state, state_name, profile.can_load_ratio, profile.can_peak_load_ratio,
        profile.can_error_count_growth, profile.can_bus_off_count,
        profile.api_latency_ms, profile.packet_loss_ratio,
        profile.command_age_seconds, profile.remote_control_age_seconds,
        profile.sync_error_ms, profile.malformed_input_rejected,
        command_alive, remote_alive, safe, "; ".join(reasons),
    )
