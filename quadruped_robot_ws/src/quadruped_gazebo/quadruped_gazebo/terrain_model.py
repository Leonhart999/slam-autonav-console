"""Deterministic terrain capability oracle used for fast CI regression.

This model is deliberately conservative and is not a replacement for Gazebo or
hardware evidence.  It makes scenario thresholds executable and reproducible.
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class TerrainRequest:
    terrain: str
    gait: str
    speed_mps: float
    slope_deg: float = 0.0
    friction: float = 1.0
    step_height_m: float = 0.0
    compliance: float = 0.0
    payload_kg: float = 0.0
    lateral_push_n: float = 0.0


@dataclass(frozen=True)
class TerrainResult:
    success: bool
    slip_ratio: float
    pitch_peak_deg: float
    clearance_margin_m: float
    stability_margin: float
    failure_mode: str


def evaluate_terrain(request):
    gait = str(request.gait).upper()
    terrain = str(request.terrain).lower()
    values = (
        request.speed_mps, request.slope_deg, request.friction,
        request.step_height_m, request.compliance, request.payload_kg,
        request.lateral_push_n,
    )
    if gait not in {"WALK", "TROT"}:
        raise ValueError("gait must be WALK or TROT")
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("terrain inputs must be finite")
    if not 0.05 <= request.speed_mps <= 0.5:
        raise ValueError("speed_mps must be between 0.05 and 0.5")
    if request.friction <= 0.0 or not 0.0 <= request.compliance <= 1.0:
        raise ValueError("friction must be positive and compliance in [0, 1]")
    if request.payload_kg < 0.0 or request.lateral_push_n < 0.0:
        raise ValueError("payload and disturbance must be non-negative")

    slope_limit = 20.0 if gait == "WALK" else 16.0
    step_limit = 0.16 if gait == "WALK" else 0.11
    friction_limit = 0.28 if gait == "WALK" else 0.38
    payload_limit = 8.0 if gait == "WALK" else 6.0
    push_limit = 110.0 if request.speed_mps <= 0.1 else 75.0

    speed_factor = request.speed_mps / 0.5
    slope_ratio = abs(request.slope_deg) / slope_limit
    step_ratio = request.step_height_m / step_limit if step_limit else math.inf
    friction_deficit = max(0.0, friction_limit - request.friction) / friction_limit
    payload_ratio = request.payload_kg / payload_limit
    push_ratio = request.lateral_push_n / push_limit
    compliance_penalty = request.compliance * (0.30 + 0.25 * speed_factor)

    slip_ratio = min(
        1.0,
        max(0.0, friction_deficit * 1.4 + compliance_penalty + 0.12 * slope_ratio * speed_factor),
    )
    pitch_peak = abs(request.slope_deg) + 7.0 * min(1.0, step_ratio) + 3.0 * speed_factor
    clearance_margin = step_limit - request.step_height_m
    stability_margin = 1.0 - max(
        slope_ratio,
        step_ratio if terrain in {"stairs", "step"} else 0.0,
        payload_ratio,
        push_ratio,
        slip_ratio,
    )

    failure_mode = "none"
    if slope_ratio > 1.0:
        failure_mode = "slope_limit"
    elif terrain in {"stairs", "step"} and step_ratio > 1.0:
        failure_mode = "insufficient_clearance"
    elif request.friction < friction_limit:
        failure_mode = "excessive_slip"
    elif payload_ratio > 1.0:
        failure_mode = "payload_limit"
    elif push_ratio > 1.0:
        failure_mode = "disturbance_limit"
    elif slip_ratio > 0.45:
        failure_mode = "terrain_compliance"

    return TerrainResult(
        success=failure_mode == "none",
        slip_ratio=slip_ratio,
        pitch_peak_deg=pitch_peak,
        clearance_margin_m=clearance_margin,
        stability_margin=stability_margin,
        failure_mode=failure_mode,
    )
