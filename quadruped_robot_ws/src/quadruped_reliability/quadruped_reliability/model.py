"""Deterministic long-run, resource, process, storage, and regression oracle."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ReliabilityProfile:
    uptime_hours: float = 8.0
    memory_initial_mb: float = 100.0
    memory_current_mb: float = 103.0
    cpu_average_ratio: float = 0.40
    cpu_peak_ratio: float = 0.80
    fd_initial_count: int = 100
    fd_current_count: int = 100
    reset_count: int = 0
    watchdog_false_trigger_count: int = 0
    disk_usage_ratio: float = 0.70
    logging_enabled: bool = True
    main_process_alive: bool = True
    api_request_rate_hz: float = 500.0
    api_error_ratio: float = 0.0
    regression_pass_ratio: float = 1.0
    max_metric_degradation_ratio: float = 0.03


@dataclass(frozen=True)
class ReliabilityOutcome:
    state: int
    state_name: str
    uptime_hours: float
    memory_growth_ratio: float
    cpu_average_ratio: float
    cpu_peak_ratio: float
    file_descriptor_growth: int
    reset_count: int
    watchdog_false_trigger_count: int
    disk_usage_ratio: float
    logging_enabled: bool
    main_process_alive: bool
    api_request_rate_hz: float
    api_error_ratio: float
    regression_pass_ratio: float
    max_metric_degradation_ratio: float
    safe_to_operate: bool
    release_ready: bool
    reason: str


def validate_profile(profile):
    numeric = (
        profile.uptime_hours, profile.memory_initial_mb, profile.memory_current_mb,
        profile.cpu_average_ratio, profile.cpu_peak_ratio, profile.disk_usage_ratio,
        profile.api_request_rate_hz, profile.api_error_ratio,
        profile.regression_pass_ratio, profile.max_metric_degradation_ratio,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "reliability profile values must be finite"
    if any(value < 0.0 for value in numeric):
        return False, "reliability profile values must be non-negative"
    if profile.memory_initial_mb <= 0.0:
        return False, "initial memory must be positive"
    for value, label in (
        (profile.cpu_average_ratio, "average CPU"),
        (profile.cpu_peak_ratio, "peak CPU"),
        (profile.disk_usage_ratio, "disk usage"),
        (profile.api_error_ratio, "API error"),
        (profile.regression_pass_ratio, "regression pass"),
        (profile.max_metric_degradation_ratio, "metric degradation"),
    ):
        if value > 1.0:
            return False, f"{label} ratio must be between 0 and 1"
    counters = (
        profile.fd_initial_count, profile.fd_current_count, profile.reset_count,
        profile.watchdog_false_trigger_count,
    )
    if any(value < 0 for value in counters):
        return False, "reliability counters must be non-negative"
    return True, "reliability profile valid"


def evaluate_reliability(profile):
    valid, reason = validate_profile(profile)
    memory_growth = (
        (profile.memory_current_mb - profile.memory_initial_mb)
        / profile.memory_initial_mb
        if profile.memory_initial_mb > 0.0 else math.inf
    )
    fd_growth = profile.fd_current_count - profile.fd_initial_count
    if not valid:
        return ReliabilityOutcome(
            2, "UNSAFE", profile.uptime_hours, memory_growth,
            profile.cpu_average_ratio, profile.cpu_peak_ratio, fd_growth,
            profile.reset_count, profile.watchdog_false_trigger_count,
            profile.disk_usage_ratio, profile.logging_enabled,
            profile.main_process_alive, profile.api_request_rate_hz,
            profile.api_error_ratio, profile.regression_pass_ratio,
            profile.max_metric_degradation_ratio, False, False, reason,
        )
    unsafe, degraded = [], []
    if not profile.main_process_alive:
        unsafe.append("main control process is not alive")
    if memory_growth > 0.05:
        degraded.append("memory growth exceeded 5 percent")
    if fd_growth > 0:
        degraded.append("file descriptor count increased")
    if profile.cpu_average_ratio > 0.85 or profile.cpu_peak_ratio > 0.98:
        degraded.append("CPU utilization exceeded long-run budget")
    if profile.reset_count > 0:
        degraded.append("unexpected reset detected")
    if profile.watchdog_false_trigger_count > 0:
        degraded.append("watchdog false trigger detected")
    if profile.disk_usage_ratio >= 0.95:
        degraded.append("log storage exhausted; logging gracefully disabled")
    elif not profile.logging_enabled:
        degraded.append("logging unexpectedly disabled")
    if profile.api_request_rate_hz > 1000.0 or profile.api_error_ratio > 0.01:
        degraded.append("concurrent API pressure exceeded budget")
    if profile.regression_pass_ratio < 1.0:
        degraded.append("P0/P1 regression did not fully pass")
    if profile.max_metric_degradation_ratio > 0.05:
        degraded.append("key metric degradation exceeded 5 percent")
    if unsafe:
        state, state_name, safe, release_ready, reasons = (
            2, "UNSAFE", False, False, unsafe + degraded
        )
    elif degraded:
        state, state_name, safe, release_ready, reasons = (
            1, "DEGRADED", True, False, degraded
        )
    else:
        state, state_name, safe, release_ready = 0, "NORMAL", True, True
        reasons = ["runtime reliability within 0.8.0 limits"]
    return ReliabilityOutcome(
        state, state_name, profile.uptime_hours, memory_growth,
        profile.cpu_average_ratio, profile.cpu_peak_ratio, fd_growth,
        profile.reset_count, profile.watchdog_false_trigger_count,
        profile.disk_usage_ratio, profile.logging_enabled,
        profile.main_process_alive, profile.api_request_rate_hz,
        profile.api_error_ratio, profile.regression_pass_ratio,
        profile.max_metric_degradation_ratio, safe, release_ready,
        "; ".join(reasons),
    )
