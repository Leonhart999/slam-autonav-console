"""Named Gazebo terrain entry poses used by the 0.8.0 test workflow."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class TerrainPreset:
    name: str
    x: float
    y: float
    z: float
    yaw: float
    recommended_speed: float
    recommended_unstable_deg: float


TERRAIN_PRESETS = {
    "hard_flat": TerrainPreset("hard_flat", 0.0, 0.0, 0.04, 0.0, 0.10, 15.0),
    "low_friction": TerrainPreset("low_friction", -3.0, -3.0, 0.05, 0.0, 0.10, 15.0),
    "soft_ground": TerrainPreset("soft_ground", -3.8, 2.5, 0.07, 0.0, 0.10, 15.0),
    "slope_up": TerrainPreset("slope_up", 4.6, 2.4, 0.04, math.pi, 0.08, 25.0),
    "stairs_up": TerrainPreset("stairs_up", 1.7, -2.3, 0.04, 0.0, 0.08, 25.0),
}

ALIASES = {
    "flat": "hard_flat",
    "slippery": "low_friction",
    "soft": "soft_ground",
    "slope": "slope_up",
    "stairs": "stairs_up",
}


def resolve_terrain_preset(name):
    key = str(name).strip().lower().replace("-", "_")
    key = ALIASES.get(key, key)
    try:
        return TERRAIN_PRESETS[key]
    except KeyError as error:
        supported = ", ".join(sorted(TERRAIN_PRESETS))
        raise ValueError(f"unknown terrain preset {name!r}; choose one of: {supported}") from error


def quaternion_from_yaw(yaw):
    half = float(yaw) / 2.0
    return math.sin(half), math.cos(half)
