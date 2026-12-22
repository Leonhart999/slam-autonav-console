"""ROS-independent speed and cutting blade safety logic."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SafetyInputs:
    emergency_stop: bool = False
    bumper: bool = False
    lifted: bool = False
    tilted: bool = False
    out_of_bounds: bool = False
    charging: bool = False
    battery_percentage: float = 1.0
    command_timed_out: bool = False
    latched: bool = False
    latched_reason: str = ''
    proximity_enabled: bool = False
    proximity_fresh: bool = True
    front_distance: float = math.inf
    rear_distance: float = math.inf
    left_distance: float = math.inf
    right_distance: float = math.inf


@dataclass(frozen=True)
class SafetyDecision:
    linear_velocity: float
    angular_velocity: float
    blade_enabled: bool
    safe: bool
    stop_reason: str


class SafetyArbiter:
    """Apply fail-safe input checks, velocity limits and blade interlocks."""

    def __init__(
        self,
        max_linear_speed,
        max_angular_speed,
        critical_battery,
        proximity_stop_distance=0.18,
        proximity_slow_distance=0.40,
    ):
        if max_linear_speed <= 0.0 or max_angular_speed <= 0.0:
            raise ValueError('speed limits must be greater than zero')
        if not 0.0 <= critical_battery <= 1.0:
            raise ValueError('critical_battery must be in [0, 1]')
        self.max_linear_speed = float(max_linear_speed)
        self.max_angular_speed = float(max_angular_speed)
        self.critical_battery = float(critical_battery)
        if not 0.0 < proximity_stop_distance < proximity_slow_distance:
            raise ValueError('invalid proximity safety distances')
        self.proximity_stop_distance = float(proximity_stop_distance)
        self.proximity_slow_distance = float(proximity_slow_distance)

    def decide(
        self,
        requested_linear,
        requested_angular,
        blade_requested,
        inputs,
    ):
        values = (
            requested_linear,
            requested_angular,
            inputs.battery_percentage,
        )
        if not all(math.isfinite(value) for value in values):
            return SafetyDecision(0.0, 0.0, False, False, 'invalid_input')

        reason = self._stop_reason(inputs)
        if reason:
            return SafetyDecision(0.0, 0.0, False, False, reason)

        proximity_reason, proximity_scale = self._proximity_limit(
            requested_linear,
            requested_angular,
            blade_requested,
            inputs,
        )
        if proximity_reason:
            return SafetyDecision(
                0.0, 0.0, False, False, proximity_reason
            )

        linear = max(
            -self.max_linear_speed,
            min(self.max_linear_speed, float(requested_linear)),
        )
        angular = max(
            -self.max_angular_speed,
            min(self.max_angular_speed, float(requested_angular)),
        )
        linear *= proximity_scale
        angular *= proximity_scale
        return SafetyDecision(
            linear,
            angular,
            bool(blade_requested),
            True,
            '',
        )

    def _stop_reason(self, inputs):
        if inputs.latched:
            return inputs.latched_reason or 'safety_latched'
        if inputs.emergency_stop:
            return 'emergency_stop'
        if inputs.lifted:
            return 'lifted'
        if inputs.tilted:
            return 'tilted'
        if inputs.out_of_bounds:
            return 'out_of_bounds'
        if inputs.bumper:
            return 'bumper'
        if not 0.0 <= inputs.battery_percentage <= 1.0:
            return 'invalid_battery'
        if inputs.battery_percentage <= self.critical_battery:
            return 'critical_battery'
        if inputs.charging:
            return 'charging'
        if inputs.command_timed_out:
            return 'command_timeout'
        return ''

    def _proximity_limit(
        self,
        requested_linear,
        requested_angular,
        blade_requested,
        inputs,
    ):
        if not inputs.proximity_enabled:
            return '', 1.0
        moving = (
            abs(float(requested_linear)) > 1.0e-6
            or abs(float(requested_angular)) > 1.0e-6
            or bool(blade_requested)
        )
        if not moving:
            return '', 1.0
        if not inputs.proximity_fresh:
            return 'proximity_stale', 0.0
        candidates = []
        if requested_linear > 1.0e-6:
            candidates.append(float(inputs.front_distance))
        elif requested_linear < -1.0e-6:
            candidates.append(float(inputs.rear_distance))
        if requested_angular > 1.0e-6:
            candidates.append(float(inputs.left_distance))
        elif requested_angular < -1.0e-6:
            candidates.append(float(inputs.right_distance))
        if not candidates and blade_requested:
            candidates.extend((
                float(inputs.front_distance),
                float(inputs.rear_distance),
                float(inputs.left_distance),
                float(inputs.right_distance),
            ))
        finite = [value for value in candidates if math.isfinite(value)]
        if not finite:
            return '', 1.0
        distance = min(finite)
        if distance <= self.proximity_stop_distance:
            return 'obstacle_stop', 0.0
        if distance >= self.proximity_slow_distance:
            return '', 1.0
        span = self.proximity_slow_distance - self.proximity_stop_distance
        scale = (distance - self.proximity_stop_distance) / span
        return '', max(0.0, min(1.0, scale))
