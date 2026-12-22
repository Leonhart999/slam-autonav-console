"""Bounded motion plan validation."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MotionPlan:
    gait: str
    distance: float
    yaw: float
    speed: float
    duration: float


def plan_motion(gait, distance, yaw=0.0, speed=0.2):
    gait = str(gait).upper()
    values = (distance, yaw, speed)
    if gait not in {"WALK", "TROT"}:
        raise ValueError("gait must be WALK or TROT")
    if not all(math.isfinite(v) for v in values):
        raise ValueError("motion values must be finite")
    if abs(distance) > 2.0 or abs(yaw) > math.pi:
        raise ValueError("motion goal exceeds 0.8.0 range")
    if not 0.05 <= speed <= 0.5:
        raise ValueError("speed must be between 0.05 and 0.5 m/s")
    path_equivalent = max(abs(distance), abs(yaw) * 0.25)
    if path_equivalent <= 1e-9:
        raise ValueError("motion goal must request translation or rotation")
    return MotionPlan(gait, float(distance), float(yaw), float(speed), path_equivalent / speed)
