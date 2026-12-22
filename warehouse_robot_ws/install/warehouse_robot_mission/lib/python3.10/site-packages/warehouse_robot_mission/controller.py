"""ROS-independent planar waypoint controller."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class PlanarPose:
    x: float
    y: float
    yaw: float


@dataclass(frozen=True)
class ControlCommand:
    linear: float
    angular: float
    distance: float
    reached: bool


class WaypointController:
    """Turn toward a target, drive to it, then match its final heading."""

    def __init__(
        self,
        max_linear=0.5,
        max_angular=1.2,
        distance_tolerance=0.08,
        yaw_tolerance=0.08,
    ):
        self.max_linear = float(max_linear)
        self.max_angular = float(max_angular)
        self.distance_tolerance = float(distance_tolerance)
        self.yaw_tolerance = float(yaw_tolerance)
        if min(
            self.max_linear,
            self.max_angular,
            self.distance_tolerance,
            self.yaw_tolerance,
        ) <= 0.0:
            raise ValueError('controller limits and tolerances must be positive')

    def compute(self, pose, target):
        dx = target.x - pose.x
        dy = target.y - pose.y
        distance = math.hypot(dx, dy)
        if distance > self.distance_tolerance:
            desired_yaw = math.atan2(dy, dx)
            heading_error = normalize_angle(desired_yaw - pose.yaw)
            angular = self._clamp(
                2.0 * heading_error, -self.max_angular, self.max_angular
            )
            if abs(heading_error) > 0.6:
                linear = 0.0
            else:
                alignment = max(0.0, 1.0 - abs(heading_error) / 0.6)
                linear = min(self.max_linear, distance) * alignment
            return ControlCommand(linear, angular, distance, False)

        yaw_error = normalize_angle(target.yaw - pose.yaw)
        if abs(yaw_error) > self.yaw_tolerance:
            angular = self._clamp(
                2.0 * yaw_error, -self.max_angular, self.max_angular
            )
            return ControlCommand(0.0, angular, distance, False)
        return ControlCommand(0.0, 0.0, distance, True)

    @staticmethod
    def _clamp(value, lower, upper):
        return min(max(value, lower), upper)


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))
