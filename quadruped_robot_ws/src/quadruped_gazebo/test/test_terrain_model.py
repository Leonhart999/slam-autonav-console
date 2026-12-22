import pytest

from quadruped_gazebo.terrain_model import TerrainRequest, evaluate_terrain


def test_hard_flat_and_nominal_slope_are_passable():
    assert evaluate_terrain(TerrainRequest("flat", "WALK", 0.2)).success
    result = evaluate_terrain(TerrainRequest("slope", "WALK", 0.2, slope_deg=15.0, friction=0.9))
    assert result.success
    assert result.pitch_peak_deg > 15.0


def test_stair_boundary_is_explicit():
    assert evaluate_terrain(TerrainRequest("stairs", "WALK", 0.15, step_height_m=0.12)).success
    result = evaluate_terrain(TerrainRequest("stairs", "WALK", 0.15, step_height_m=0.18))
    assert not result.success
    assert result.failure_mode == "insufficient_clearance"


def test_low_friction_and_large_push_fail_safely():
    slippery = evaluate_terrain(TerrainRequest("flat", "TROT", 0.3, friction=0.18))
    assert not slippery.success
    assert slippery.failure_mode == "excessive_slip"
    pushed = evaluate_terrain(TerrainRequest("flat", "WALK", 0.2, lateral_push_n=90.0))
    assert not pushed.success
    assert pushed.failure_mode == "disturbance_limit"


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        evaluate_terrain(TerrainRequest("flat", "BOUND", 0.2))
    with pytest.raises(ValueError):
        evaluate_terrain(TerrainRequest("flat", "WALK", 0.0))
