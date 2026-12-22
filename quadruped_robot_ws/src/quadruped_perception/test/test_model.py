from dataclasses import replace

import pytest

from quadruped_perception.model import (
    DEGRADED, NOMINAL, STALE, UNSAFE, PerceptionProfile,
    evaluate_perception, plan_footholds, validate_profile,
)


def test_flat_map_meets_accuracy_contract():
    outcome = evaluate_perception(PerceptionProfile())
    assert outcome.state == NOMINAL
    assert outcome.terrain_class == "FLAT"
    assert outcome.max_height_error_m <= 0.01
    assert outcome.height_std_dev_m <= 0.01


def test_step_edge_and_height_are_detected():
    outcome = evaluate_perception(PerceptionProfile(terrain_profile="step"))
    assert outcome.terrain_class == "STEP"
    assert outcome.step_edge_error_m <= 0.03
    assert outcome.step_height_error_m <= 0.02


@pytest.mark.parametrize(
    "profile",
    [
        PerceptionProfile(light_lux=5.0),
        PerceptionProfile(reflectivity=0.95),
        PerceptionProfile(reflectivity=0.04),
        PerceptionProfile(occlusion_ratio=0.5),
    ],
)
def test_challenging_sensor_conditions_degrade_without_false_free_space(profile):
    outcome = evaluate_perception(profile)
    assert outcome.state == DEGRADED
    assert outcome.hole_ratio > 0.2
    assert outcome.valid_cell_ratio < 0.8


def test_transparent_surface_and_stale_map_fail_closed():
    transparent = evaluate_perception(PerceptionProfile(terrain_profile="transparent"))
    stale = evaluate_perception(PerceptionProfile(map_age_seconds=0.31))
    assert transparent.state == UNSAFE
    assert not transparent.safe_to_traverse
    assert stale.state == STALE
    assert not stale.safe_to_traverse


def test_gap_footholds_shift_away_from_unknown_cells():
    outcome = evaluate_perception(
        PerceptionProfile(terrain_profile="gap", obstacle_x_m=0.55)
    )
    plan = plan_footholds(outcome)
    assert plan.all_safe
    assert plan.shifted_count >= 2


def test_invalid_profile_is_rejected():
    valid, reason = validate_profile(PerceptionProfile(occlusion_ratio=1.2))
    assert not valid
    assert "occlusion_ratio" in reason
