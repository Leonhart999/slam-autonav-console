"""ROS-independent deterministic waypoint following logic."""

from dataclasses import dataclass
import math


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def run_with_limited_retries(operation, max_retries, on_retry=None):
    """Retry only deterministic no-progress outcomes."""
    if max_retries < 0:
        raise ValueError('max_retries cannot be negative')
    retries = 0
    while True:
        outcome = operation()
        if outcome != 'no_progress' or retries >= max_retries:
            return outcome
        retries += 1
        if on_retry is not None:
            on_retry(retries)


@dataclass(frozen=True)
class Pose2D:
    x: float
    y: float
    yaw: float


@dataclass(frozen=True)
class ControlCommand:
    linear: float
    angular: float
    distance: float
    heading_error: float
    reached: bool


class PathFollower:
    """A rotate-then-drive controller for deterministic SIL paths."""

    def __init__(
        self,
        max_linear_speed=0.55,
        max_angular_speed=1.3,
        distance_tolerance=0.10,
        rotate_threshold=0.45,
        linear_gain=1.2,
        angular_gain=2.2,
    ):
        if max_linear_speed <= 0.0 or max_angular_speed <= 0.0:
            raise ValueError('speed limits must be positive')
        if distance_tolerance <= 0.0:
            raise ValueError('distance tolerance must be positive')
        self.max_linear_speed = max_linear_speed
        self.max_angular_speed = max_angular_speed
        self.distance_tolerance = distance_tolerance
        self.rotate_threshold = rotate_threshold
        self.linear_gain = linear_gain
        self.angular_gain = angular_gain

    def command(self, pose, target):
        delta_x = target.x - pose.x
        delta_y = target.y - pose.y
        distance = math.hypot(delta_x, delta_y)
        desired_heading = math.atan2(delta_y, delta_x)
        heading_error = normalize_angle(desired_heading - pose.yaw)
        if distance <= self.distance_tolerance:
            return ControlCommand(0.0, 0.0, distance, heading_error, True)
        angular = max(
            -self.max_angular_speed,
            min(self.max_angular_speed, self.angular_gain * heading_error),
        )
        if abs(heading_error) >= self.rotate_threshold:
            linear = 0.0
        else:
            alignment = max(0.2, math.cos(heading_error))
            linear = min(
                self.max_linear_speed,
                self.linear_gain * distance,
            ) * alignment
        return ControlCommand(
            linear,
            angular,
            distance,
            heading_error,
            False,
        )
