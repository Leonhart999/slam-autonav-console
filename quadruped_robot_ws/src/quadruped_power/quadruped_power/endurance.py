"""Dynamic energy estimator and accelerated battery simulation for 0.8.0."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class EnduranceProfile:
    capacity_wh: float = 500.0
    initial_soc_percent: float = 100.0
    state_of_health: float = 1.0
    ambient_temperature_c: float = 25.0
    electronics_power_w: float = 35.0
    nominal_drive_power_w: float = 165.0
    drive_efficiency: float = 0.82
    regeneration_efficiency: float = 0.10
    internal_resistance_ohm: float = 0.08
    motion_power_scale: float = 12.0
    time_scale: float = 1.0


@dataclass(frozen=True)
class PowerEstimate:
    source: str
    mechanical_power_w: float
    recovered_power_w: float
    electrical_power_w: float


@dataclass(frozen=True)
class EnduranceState:
    soc_percent: float
    voltage_v: float
    current_a: float
    temperature_c: float
    instantaneous_power_w: float
    average_power_w: float
    peak_power_w: float
    consumed_energy_wh: float
    usable_capacity_wh: float
    equivalent_runtime_minutes: float
    actual_runtime_minutes: float
    equivalent_distance_m: float
    actual_distance_m: float
    energy_per_km_wh: float
    projected_runtime_minutes: float
    projected_range_km: float


def validate_endurance_profile(profile):
    values = tuple(float(value) for value in profile.__dict__.values())
    if not all(math.isfinite(value) for value in values):
        return False, "endurance profile values must be finite"
    if profile.capacity_wh <= 0.0:
        return False, "capacity_wh must be positive"
    if not 0.0 <= profile.initial_soc_percent <= 100.0:
        return False, "initial_soc_percent must be between 0 and 100"
    if not 0.05 <= profile.state_of_health <= 1.0:
        return False, "state_of_health must be in [0.05, 1.0]"
    if profile.electronics_power_w < 0.0 or profile.nominal_drive_power_w < 0.0:
        return False, "power values must be non-negative"
    if not 0.05 <= profile.drive_efficiency <= 1.0:
        return False, "drive_efficiency must be in [0.05, 1.0]"
    if not 0.0 <= profile.regeneration_efficiency <= 1.0:
        return False, "regeneration_efficiency must be in [0, 1]"
    if profile.internal_resistance_ohm <= 0.0:
        return False, "internal_resistance_ohm must be positive"
    if profile.motion_power_scale < 0.0:
        return False, "motion_power_scale must be non-negative"
    if not 0.1 <= profile.time_scale <= 1000.0:
        return False, "time_scale must be in [0.1, 1000]"
    return True, "endurance profile valid"


def estimate_power(profile, velocities=(), efforts=(), motion_active=False):
    velocities = tuple(float(value) for value in velocities)
    efforts = tuple(float(value) for value in efforts)
    if not all(math.isfinite(value) for value in velocities + efforts):
        raise ValueError("joint power inputs must be finite")
    if efforts and len(efforts) != len(velocities):
        raise ValueError("joint effort and velocity lengths differ")

    if efforts and any(abs(value) > 1e-9 for value in efforts):
        signed_power = [effort * velocity for effort, velocity in zip(efforts, velocities)]
        mechanical = sum(max(value, 0.0) for value in signed_power)
        braking = sum(max(-value, 0.0) for value in signed_power)
        source = "joint_effort_velocity"
    else:
        mechanical = sum(abs(value) for value in velocities) * profile.motion_power_scale
        braking = 0.0
        source = "joint_velocity_proxy" if velocities else "profile_fallback"

    drive_draw = mechanical / profile.drive_efficiency
    recovered = braking * profile.regeneration_efficiency
    if motion_active:
        drive_draw = max(drive_draw, profile.nominal_drive_power_w)
    electrical = max(profile.electronics_power_w, profile.electronics_power_w + drive_draw - recovered)
    return PowerEstimate(source, mechanical, recovered, electrical)


def temperature_capacity_ratio(ambient_temperature_c):
    temperature = float(ambient_temperature_c)
    if temperature >= 25.0:
        return 1.0
    if temperature <= -10.0:
        return 0.65
    return 0.65 + (temperature + 10.0) * (0.35 / 35.0)


class BatterySimulator:
    def __init__(self, profile=EnduranceProfile()):
        valid, reason = validate_endurance_profile(profile)
        if not valid:
            raise ValueError(reason)
        self.profile = profile
        self.reset()

    @property
    def usable_capacity_wh(self):
        return (
            self.profile.capacity_wh
            * self.profile.state_of_health
            * temperature_capacity_ratio(self.profile.ambient_temperature_c)
        )

    def reset(self):
        self.consumed_energy_wh = 0.0
        self.equivalent_runtime_seconds = 0.0
        self.actual_runtime_seconds = 0.0
        self.equivalent_distance_m = 0.0
        self.actual_distance_m = 0.0
        self.peak_power_w = 0.0
        self.temperature_c = self.profile.ambient_temperature_c
        self._last_state = None

    def step(self, duration_seconds, power_w, speed_mps=0.0, actual_distance_m=None):
        duration = float(duration_seconds)
        power = float(power_w)
        speed = abs(float(speed_mps))
        if not all(math.isfinite(value) for value in (duration, power, speed)):
            raise ValueError("battery step values must be finite")
        if duration <= 0.0 or power < 0.0:
            raise ValueError("duration must be positive and power non-negative")
        equivalent_duration = duration * self.profile.time_scale
        self.actual_runtime_seconds += duration
        self.equivalent_runtime_seconds += equivalent_duration
        self.consumed_energy_wh += power * equivalent_duration / 3600.0
        self.peak_power_w = max(self.peak_power_w, power)
        actual_increment = speed * duration if actual_distance_m is None else max(
            0.0, float(actual_distance_m)
        )
        self.actual_distance_m += actual_increment
        self.equivalent_distance_m += speed * equivalent_duration

        capacity = self.usable_capacity_wh
        initial_energy = capacity * self.profile.initial_soc_percent / 100.0
        remaining_energy = max(0.0, initial_energy - self.consumed_energy_wh)
        soc_percent = 0.0 if capacity <= 0.0 else 100.0 * remaining_energy / capacity
        average_power = (
            self.consumed_energy_wh * 3600.0 / self.equivalent_runtime_seconds
            if self.equivalent_runtime_seconds > 0.0 else 0.0
        )
        average_speed = (
            self.equivalent_distance_m / self.equivalent_runtime_seconds
            if self.equivalent_runtime_seconds > 0.0 else 0.0
        )
        projected_runtime = (
            math.inf if average_power <= 0.0 else remaining_energy / average_power * 60.0
        )
        projected_range = (
            math.inf if not math.isfinite(projected_runtime)
            else average_speed * projected_runtime * 60.0 / 1000.0
        )
        energy_per_km = (
            0.0 if self.equivalent_distance_m <= 1e-9
            else self.consumed_energy_wh / (self.equivalent_distance_m / 1000.0)
        )

        open_circuit_voltage = 40.0 + 8.0 * soc_percent / 100.0
        resistance = self.profile.internal_resistance_ohm
        discriminant = max(0.0, open_circuit_voltage ** 2 - 4.0 * resistance * power)
        current = (open_circuit_voltage - math.sqrt(discriminant)) / (2.0 * resistance)
        voltage = max(0.0, open_circuit_voltage - current * resistance)
        heat_w = current * current * resistance
        cooling_w = (self.temperature_c - self.profile.ambient_temperature_c) / 1.5
        self.temperature_c += (heat_w - cooling_w) * equivalent_duration / 18000.0

        self._last_state = EnduranceState(
            soc_percent=max(0.0, min(100.0, soc_percent)),
            voltage_v=voltage,
            current_a=current,
            temperature_c=self.temperature_c,
            instantaneous_power_w=power,
            average_power_w=average_power,
            peak_power_w=self.peak_power_w,
            consumed_energy_wh=self.consumed_energy_wh,
            usable_capacity_wh=capacity,
            equivalent_runtime_minutes=self.equivalent_runtime_seconds / 60.0,
            actual_runtime_minutes=self.actual_runtime_seconds / 60.0,
            equivalent_distance_m=self.equivalent_distance_m,
            actual_distance_m=self.actual_distance_m,
            energy_per_km_wh=energy_per_km,
            projected_runtime_minutes=projected_runtime,
            projected_range_km=projected_range,
        )
        return self._last_state
