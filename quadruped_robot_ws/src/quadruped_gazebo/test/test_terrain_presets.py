import math

import pytest

from quadruped_gazebo.terrain_presets import (
    TERRAIN_PRESETS,
    quaternion_from_yaw,
    resolve_terrain_preset,
)


def test_four_special_terrain_entry_poses_are_versioned():
    assert {"low_friction", "soft_ground", "slope_up", "stairs_up"} <= set(TERRAIN_PRESETS)
    assert resolve_terrain_preset("low-friction").x == pytest.approx(-3.0)
    assert resolve_terrain_preset("soft").y == pytest.approx(2.5)
    assert resolve_terrain_preset("stairs").recommended_speed == pytest.approx(0.08)


def test_slope_faces_negative_x_and_uses_gazebo_demo_margin():
    slope = resolve_terrain_preset("slope")
    assert slope.yaw == pytest.approx(math.pi)
    assert slope.recommended_unstable_deg == pytest.approx(25.0)
    qz, qw = quaternion_from_yaw(slope.yaw)
    assert qz == pytest.approx(1.0)
    assert qw == pytest.approx(0.0, abs=1e-12)


def test_unknown_terrain_is_rejected():
    with pytest.raises(ValueError, match="unknown terrain preset"):
        resolve_terrain_preset("moon")
