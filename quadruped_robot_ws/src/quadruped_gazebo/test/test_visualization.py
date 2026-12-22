import math
from pathlib import Path

import pytest

from quadruped_gazebo.visualization import load_box_visuals


ROOT = Path(__file__).resolve().parents[1]


def test_all_gazebo_box_visuals_are_mirrored_for_rviz():
    visuals = load_box_visuals(ROOT / "worlds" / "terrain_lab.world")
    assert len(visuals) == 8
    assert {visual.model_name for visual in visuals} == {
        "hard_flat", "low_friction_lane", "soft_ground_patch",
        "slope_15deg", "standard_stairs",
    }


def test_slope_pose_color_and_stair_height_match_sdf():
    visuals = load_box_visuals(ROOT / "worlds" / "terrain_lab.world")
    slope = next(visual for visual in visuals if visual.model_name == "slope_15deg")
    assert slope.position == pytest.approx((3.0, 2.4, 0.388))
    assert slope.orientation[1] == pytest.approx(math.sin(0.261799 / 2.0))
    assert slope.orientation[3] == pytest.approx(math.cos(0.261799 / 2.0))
    assert slope.size == pytest.approx((3.0, 1.5, 0.12))
    assert slope.color == pytest.approx((0.82, 0.48, 0.10, 1.0))

    stairs = [visual for visual in visuals if visual.model_name == "standard_stairs"]
    assert max(visual.position[2] + visual.size[2] / 2.0 for visual in stairs) == pytest.approx(0.48)
