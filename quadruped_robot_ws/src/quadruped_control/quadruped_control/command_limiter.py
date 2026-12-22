"""Deterministic velocity clamp and slew-rate limiter."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class LimitedCommand:
    linear_x: float
    angular_z: float
    clamped: bool


class MotionCommandLimiter:
    def __init__(
        self,
        max_linear_x=0.5,
        max_angular_z=1.0,
        max_linear_accel=0.6,
        max_angular_accel=1.5,
    ):
        values = (max_linear_x, max_angular_z, max_linear_accel, max_angular_accel)
        if not all(math.isfinite(float(value)) and float(value) > 0.0 for value in values):
            raise ValueError("motion limits must be finite and positive")
        self.max_linear_x = float(max_linear_x)
        self.max_angular_z = float(max_angular_z)
        self.max_linear_accel = float(max_linear_accel)
        self.max_angular_accel = float(max_angular_accel)
        self.target_linear_x = 0.0
        self.target_angular_z = 0.0
        self.linear_x = 0.0
        self.angular_z = 0.0
    def set_target(self, linear_x, angular_z):
        linear_x = float(linear_x)
        angular_z = float(angular_z)
        if not math.isfinite(linear_x) or not math.isfinite(angular_z):
            raise ValueError("motion values must be finite")
        limited_linear = max(-self.max_linear_x, min(self.max_linear_x, linear_x))
        limited_angular = max(-self.max_angular_z, min(self.max_angular_z, angular_z))
        self.target_linear_x = limited_linear
        self.target_angular_z = limited_angular
        return LimitedCommand(
            limited_linear,
            limited_angular,
            limited_linear != linear_x or limited_angular != angular_z,
        )

    @staticmethod
    def _approach(current, target, maximum_delta):
        delta = target - current
        if abs(delta) <= maximum_delta:
            return target
        return current + math.copysign(maximum_delta, delta)

    def step(self, duration):
        duration = float(duration)
        if not math.isfinite(duration) or duration <= 0.0:
            raise ValueError("duration must be finite and positive")
        self.linear_x = self._approach(
            self.linear_x, self.target_linear_x, self.max_linear_accel * duration
        )
        self.angular_z = self._approach(
            self.angular_z, self.target_angular_z, self.max_angular_accel * duration
        )
        return LimitedCommand(self.linear_x, self.angular_z, False)

    def reset(self):
        self.target_linear_x = 0.0
        self.target_angular_z = 0.0
        self.linear_x = 0.0
        self.angular_z = 0.0
