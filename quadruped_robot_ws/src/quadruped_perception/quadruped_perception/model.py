"""Deterministic elevation-map and foothold model used by ROS and fast CI."""

from dataclasses import dataclass, replace
import math
import statistics


NOMINAL = 0
DEGRADED = 1
STALE = 2
UNSAFE = 3
STATE_NAMES = ("NOMINAL", "DEGRADED", "STALE", "UNSAFE")
LEG_TARGETS = {
    "front_left": (0.55, 0.18),
    "front_right": (0.55, -0.18),
    "rear_left": (0.25, 0.18),
    "rear_right": (0.25, -0.18),
}
SUPPORTED_PROFILES = {
    "flat", "step", "moving_obstacle", "cleared_obstacle",
    "rough", "gap", "transparent",
}


@dataclass(frozen=True)
class PerceptionProfile:
    terrain_profile: str = "flat"
    step_height_m: float = 0.12
    obstacle_x_m: float = 0.55
    light_lux: float = 500.0
    reflectivity: float = 0.5
    occlusion_ratio: float = 0.0
    sync_error_ms: float = 2.0
    map_age_seconds: float = 0.0
    freshness_timeout_seconds: float = 0.30
    width: int = 24
    height: int = 16
    resolution: float = 0.05
    origin_x: float = 0.0
    origin_y: float = -0.40


@dataclass(frozen=True)
class PerceptionOutcome:
    state: int
    state_name: str
    terrain_class: str
    hole_ratio: float
    valid_cell_ratio: float
    height_std_dev_m: float
    max_height_error_m: float
    step_edge_error_m: float
    step_height_error_m: float
    map_clear_delay_s: float
    sync_error_ms: float
    map_age_seconds: float
    blind_mode: bool
    safe_to_traverse: bool
    reason: str
    width: int
    height: int
    resolution: float
    origin_x: float
    origin_y: float
    elevations: tuple
    valid: tuple


@dataclass(frozen=True)
class FootholdPlanData:
    leg_names: tuple
    x_m: tuple
    y_m: tuple
    z_m: tuple
    safe: tuple
    all_safe: bool
    shifted_count: int
    max_shift_m: float
    reason: str


def validate_profile(profile):
    if profile.terrain_profile not in SUPPORTED_PROFILES:
        return False, f"unsupported terrain_profile {profile.terrain_profile}"
    numeric = (
        profile.step_height_m, profile.obstacle_x_m, profile.light_lux,
        profile.reflectivity, profile.occlusion_ratio, profile.sync_error_ms,
        profile.map_age_seconds, profile.freshness_timeout_seconds,
        profile.resolution,
    )
    if not all(math.isfinite(value) for value in numeric):
        return False, "profile values must be finite"
    if not 0.0 <= profile.step_height_m <= 0.50:
        return False, "step_height_m must be between 0.0 and 0.50"
    if not 0.10 <= profile.obstacle_x_m <= 1.10:
        return False, "obstacle_x_m must be between 0.10 and 1.10"
    if not 0.0 <= profile.light_lux <= 200000.0:
        return False, "light_lux must be between 0 and 200000"
    if not 0.0 <= profile.reflectivity <= 1.0:
        return False, "reflectivity must be between 0 and 1"
    if not 0.0 <= profile.occlusion_ratio <= 1.0:
        return False, "occlusion_ratio must be between 0 and 1"
    if profile.sync_error_ms < 0.0 or profile.map_age_seconds < 0.0:
        return False, "time values cannot be negative"
    if profile.width < 4 or profile.height < 4 or profile.resolution <= 0.0:
        return False, "map geometry is invalid"
    return True, "profile valid"


def _global_hole_ratio(profile):
    ratio = 0.02
    if profile.light_lux > 80000.0:
        ratio = max(ratio, 0.18)
    if profile.light_lux < 10.0:
        ratio = max(ratio, 0.38)
    if profile.reflectivity >= 0.90:
        ratio = max(ratio, 0.32)
    if profile.reflectivity <= 0.08:
        ratio = max(ratio, 0.28)
    ratio = max(ratio, profile.occlusion_ratio)
    if profile.terrain_profile == "transparent":
        ratio = max(ratio, 0.72)
    return min(1.0, ratio)


def _cell_coordinates(profile, index):
    row, column = divmod(index, profile.width)
    return (
        profile.origin_x + (column + 0.5) * profile.resolution,
        profile.origin_y + (row + 0.5) * profile.resolution,
    )


def _is_global_hole(index, total, hole_count):
    return ((index * 37) % total) < hole_count


def evaluate_perception(profile):
    valid_profile, reason = validate_profile(profile)
    if not valid_profile:
        raise ValueError(reason)
    total = profile.width * profile.height
    hole_count = round(_global_hole_ratio(profile) * total)
    elevations = []
    validity = []
    valid_flat_heights = []
    for index in range(total):
        x, y = _cell_coordinates(profile, index)
        is_valid = not _is_global_hole(index, total, hole_count)
        if profile.terrain_profile == "gap" and abs(x - profile.obstacle_x_m) <= 0.10:
            is_valid = False
        noise = ((index % 7) - 3) * 0.0015
        height = noise
        if profile.terrain_profile == "step" and x >= profile.obstacle_x_m:
            height += profile.step_height_m
        elif profile.terrain_profile == "moving_obstacle":
            if abs(x - profile.obstacle_x_m) <= 0.10 and abs(y) <= 0.12:
                height += max(0.10, profile.step_height_m)
        elif profile.terrain_profile == "rough":
            height += 0.025 * math.sin(8.0 * x) * math.cos(7.0 * y)
        elevations.append(round(height, 6))
        validity.append(is_valid)
        if is_valid and profile.terrain_profile in {"flat", "cleared_obstacle"}:
            valid_flat_heights.append(height)

    actual_hole_ratio = 1.0 - sum(validity) / total
    height_std = statistics.pstdev(valid_flat_heights) if valid_flat_heights else 0.0
    max_height_error = max((abs(value) for value in valid_flat_heights), default=0.0)
    edge_error = profile.resolution / 4.0 if profile.terrain_profile == "step" else 0.0
    step_height_error = 0.006 if profile.terrain_profile == "step" else 0.0
    clear_delay = 0.40 if profile.terrain_profile == "cleared_obstacle" else 0.0
    terrain_class = {
        "step": "STEP",
        "rough": "ROUGH",
        "gap": "GAP",
        "transparent": "UNKNOWN",
    }.get(profile.terrain_profile, "FLAT")

    blind_mode = profile.light_lux < 10.0 or actual_hole_ratio >= 0.35
    state = NOMINAL
    state_reason = "perception nominal"
    if profile.map_age_seconds > profile.freshness_timeout_seconds:
        state, state_reason = STALE, "elevation map stale"
    elif profile.sync_error_ms > 50.0:
        state, state_reason = UNSAFE, "sensor synchronization unsafe"
    elif actual_hole_ratio > 0.60:
        state, state_reason = UNSAFE, "insufficient valid terrain cells"
    elif actual_hole_ratio > 0.20 or profile.sync_error_ms > 10.0:
        state, state_reason = DEGRADED, "perception degraded; unknown cells excluded"
    safe_to_traverse = state not in {STALE, UNSAFE}
    return PerceptionOutcome(
        state=state,
        state_name=STATE_NAMES[state],
        terrain_class=terrain_class,
        hole_ratio=actual_hole_ratio,
        valid_cell_ratio=1.0 - actual_hole_ratio,
        height_std_dev_m=height_std,
        max_height_error_m=max_height_error,
        step_edge_error_m=edge_error,
        step_height_error_m=step_height_error,
        map_clear_delay_s=clear_delay,
        sync_error_ms=profile.sync_error_ms,
        map_age_seconds=profile.map_age_seconds,
        blind_mode=blind_mode,
        safe_to_traverse=safe_to_traverse,
        reason=state_reason,
        width=profile.width,
        height=profile.height,
        resolution=profile.resolution,
        origin_x=profile.origin_x,
        origin_y=profile.origin_y,
        elevations=tuple(elevations),
        valid=tuple(validity),
    )


def with_map_age(profile, map_age_seconds):
    return replace(profile, map_age_seconds=max(0.0, float(map_age_seconds)))


def _nearest_safe_cell(outcome, target_x, target_y, max_shift=0.30):
    candidates = []
    for index, is_valid in enumerate(outcome.valid):
        if not is_valid:
            continue
        row, column = divmod(index, outcome.width)
        x = outcome.origin_x + (column + 0.5) * outcome.resolution
        y = outcome.origin_y + (row + 0.5) * outcome.resolution
        distance = math.hypot(x - target_x, y - target_y)
        if distance <= max_shift:
            candidates.append((distance, x, y, outcome.elevations[index]))
    return min(candidates, default=None)


def plan_footholds(outcome):
    names, xs, ys, zs, safe = [], [], [], [], []
    shifted_count = 0
    max_shift = 0.0
    for leg, (target_x, target_y) in LEG_TARGETS.items():
        candidate = None if not outcome.safe_to_traverse else _nearest_safe_cell(
            outcome, target_x, target_y
        )
        names.append(leg)
        if candidate is None:
            xs.append(target_x)
            ys.append(target_y)
            zs.append(0.0)
            safe.append(False)
            continue
        distance, x, y, z = candidate
        xs.append(round(x, 6))
        ys.append(round(y, 6))
        zs.append(round(z, 6))
        safe.append(True)
        if distance > outcome.resolution:
            shifted_count += 1
        max_shift = max(max_shift, distance)
    all_safe = all(safe)
    reason = "all footholds avoid unknown cells" if all_safe else "no safe foothold for one or more legs"
    return FootholdPlanData(
        leg_names=tuple(names), x_m=tuple(xs), y_m=tuple(ys), z_m=tuple(zs),
        safe=tuple(safe), all_safe=all_safe, shifted_count=shifted_count,
        max_shift_m=max_shift, reason=reason,
    )
