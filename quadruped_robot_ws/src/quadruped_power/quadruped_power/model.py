"""Deterministic battery, endurance, SOC, and BMS protection oracle."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class PowerProfile:
    soc_percent: float = 100.0
    reference_soc_percent: float = 98.0
    capacity_wh: float = 500.0
    voltage_v: float = 48.0
    current_a: float = 8.0
    temperature_c: float = 30.0
    load_power_w: float = 200.0
    speed_mps: float = 0.5
    charging: bool = False
    warning_soc_percent: float = 20.0
    critical_soc_percent: float = 10.0
    shutdown_soc_percent: float = 5.0
    undervoltage_v: float = 40.0
    overcurrent_a: float = 60.0
    overtemperature_c: float = 60.0


@dataclass(frozen=True)
class PowerOutcome:
    state: int
    state_name: str
    soc_percent: float
    reference_soc_percent: float
    soc_error_percent: float
    voltage_v: float
    current_a: float
    temperature_c: float
    power_w: float
    estimated_runtime_minutes: float
    estimated_range_km: float
    speed_limit_ratio: float
    return_home_required: bool
    charging: bool
    safe_to_operate: bool
    reason: str


def validate_profile(profile):
    numeric = (
        profile.soc_percent, profile.reference_soc_percent, profile.capacity_wh,
        profile.voltage_v, profile.current_a, profile.temperature_c,
        profile.load_power_w, profile.speed_mps, profile.warning_soc_percent,
        profile.critical_soc_percent, profile.shutdown_soc_percent,
        profile.undervoltage_v, profile.overcurrent_a, profile.overtemperature_c,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "power profile values must be finite"
    if not 0.0 <= profile.soc_percent <= 100.0:
        return False, "SOC must be between 0 and 100 percent"
    if not 0.0 <= profile.reference_soc_percent <= 100.0:
        return False, "reference SOC must be between 0 and 100 percent"
    if profile.capacity_wh <= 0.0 or profile.load_power_w < 0.0:
        return False, "capacity must be positive and load power non-negative"
    if profile.speed_mps < 0.0 or profile.voltage_v < 0.0:
        return False, "speed and voltage must be non-negative"
    if not (
        0.0 <= profile.shutdown_soc_percent
        < profile.critical_soc_percent
        < profile.warning_soc_percent <= 100.0
    ):
        return False, "SOC thresholds must be strictly ordered"
    return True, "power profile valid"


def evaluate_power(profile):
    valid, reason = validate_profile(profile)
    if not valid:
        return PowerOutcome(
            4, "PROTECTED", profile.soc_percent, profile.reference_soc_percent,
            math.inf, profile.voltage_v, profile.current_a, profile.temperature_c,
            profile.load_power_w, 0.0, 0.0, 0.0, True,
            profile.charging, False, reason,
        )
    soc_error = abs(profile.soc_percent - profile.reference_soc_percent)
    available_wh = profile.capacity_wh * profile.soc_percent / 100.0
    runtime_minutes = (
        math.inf if profile.load_power_w == 0.0
        else available_wh / profile.load_power_w * 60.0
    )
    range_km = (
        math.inf if not math.isfinite(runtime_minutes)
        else profile.speed_mps * runtime_minutes * 60.0 / 1000.0
    )
    state, state_name = 0, "NORMAL"
    speed_limit, return_home, safe = 1.0, False, True
    reasons = []
    if profile.charging:
        state, state_name, speed_limit = 3, "CHARGING", 0.0
        reasons.append("charging interlock active")
    if profile.voltage_v < profile.undervoltage_v:
        state, state_name, speed_limit, return_home, safe = 4, "PROTECTED", 0.0, True, False
        reasons = ["BMS undervoltage protection active"]
    elif abs(profile.current_a) > profile.overcurrent_a:
        state, state_name, speed_limit, return_home, safe = 4, "PROTECTED", 0.0, True, False
        reasons = ["BMS overcurrent protection active"]
    elif profile.temperature_c >= profile.overtemperature_c:
        state, state_name, speed_limit, return_home, safe = 4, "PROTECTED", 0.0, True, False
        reasons = ["BMS overtemperature protection active"]
    elif profile.soc_percent <= profile.shutdown_soc_percent:
        state, state_name, speed_limit, return_home, safe = 4, "PROTECTED", 0.0, True, False
        reasons = ["battery depleted; controlled shutdown required"]
    elif not profile.charging and profile.soc_percent <= profile.critical_soc_percent:
        state, state_name, speed_limit, return_home = 2, "CRITICAL", 0.30, True
        reasons = ["critical battery; return and sit-down required"]
    elif not profile.charging and profile.soc_percent <= profile.warning_soc_percent:
        state, state_name, speed_limit, return_home = 1, "WARNING", 0.60, True
        reasons = ["low battery; speed limited"]
    if soc_error > 5.0 and state == 0:
        state, state_name = 1, "WARNING"
        reasons.append("SOC estimate error exceeded 5 percent")
    if not reasons:
        reasons.append("power metrics within 0.8.0 limits")
    return PowerOutcome(
        state, state_name, profile.soc_percent, profile.reference_soc_percent,
        soc_error, profile.voltage_v, profile.current_a, profile.temperature_c,
        profile.load_power_w, runtime_minutes, range_km, speed_limit,
        return_home, profile.charging, safe, "; ".join(reasons),
    )
