import math

import pytest

from mower_coverage_planner.geometry import (
    CircleExclusion,
    plan_coverage_segments,
    plan_grid_path,
    plan_rectangle,
)


def test_horizontal_sweep_alternates_lane_direction():
    plan = plan_rectangle(0.0, 0.0, 4.0, 2.0, 0.5, 0.0, 0.0, 0.0)

    assert plan.lane_count == 4
    assert plan.points[0].x == pytest.approx(0.0)
    assert plan.points[1].x == pytest.approx(4.0)
    assert plan.points[2].x == pytest.approx(4.0)
    assert plan.points[3].x == pytest.approx(0.0)
    assert all(0.0 <= point.x <= 4.0 for point in plan.points)
    assert all(0.0 <= point.y <= 2.0 for point in plan.points)


def test_safety_margin_is_applied_to_path_endpoints():
    plan = plan_rectangle(-2.0, -1.0, 2.0, 1.0, 0.4, 0.1, 0.25, 0.0)

    assert all(-1.75 <= point.x <= 1.75 for point in plan.points)
    assert all(-0.75 <= point.y <= 0.75 for point in plan.points)


def test_arbitrary_sweep_angle_is_clipped_to_rectangle():
    plan = plan_rectangle(-2.0, -1.0, 2.0, 1.0, 0.4, 0.1, 0.1, math.pi / 4.0)

    assert plan.lane_count > 0
    assert plan.estimated_distance > 0.0
    assert all(-1.9 - 1e-9 <= point.x <= 1.9 + 1e-9 for point in plan.points)
    assert all(-0.9 - 1e-9 <= point.y <= 0.9 + 1e-9 for point in plan.points)


@pytest.mark.parametrize(
    'arguments',
    [
        (0.0, 0.0, 0.0, 1.0, 0.4),
        (0.0, 0.0, 1.0, 1.0, 0.0),
        (0.0, 0.0, 1.0, 1.0, 0.4, 1.0),
        (0.0, 0.0, 1.0, 1.0, 0.4, 0.1, 0.6),
    ],
)
def test_invalid_geometry_is_rejected(arguments):
    with pytest.raises(ValueError):
        plan_rectangle(*arguments)


def test_coverage_segments_are_split_around_circle():
    exclusion = CircleExclusion(0.0, 0.0, 0.4)

    segments = plan_coverage_segments(
        -2.0,
        -1.0,
        2.0,
        1.0,
        0.4,
        overlap_ratio=0.0,
        exclusions=(exclusion,),
        exclusion_clearance=0.2,
    )

    assert len(segments) > 5
    for segment in segments:
        midpoint_x = (segment.start.x + segment.end.x) / 2.0
        midpoint_y = segment.start.y
        assert math.hypot(midpoint_x, midpoint_y) >= 0.6 or (
            abs(segment.start.x - segment.end.x) > 0.6
        )


def test_grid_path_routes_around_circle():
    exclusion = CircleExclusion(0.0, 0.0, 0.5)

    path = plan_grid_path(
        (-1.5, 0.0),
        (1.5, 0.0),
        (-2.0, -1.5, 2.0, 1.5),
        exclusions=(exclusion,),
        clearance=0.2,
        resolution=0.1,
    )

    assert len(path) >= 3
    assert path[0].x == pytest.approx(-1.5)
    assert path[-1].x == pytest.approx(1.5)
    assert any(abs(point.y) >= 0.7 for point in path[1:-1])
