import math

from mower_coverage_planner.geometry import (
    CircleExclusion,
    plan_coverage_segments,
)
from mower_mission.mission_plan import build_mission_legs


def test_mission_plan_uses_blade_off_transitions_around_exclusion():
    exclusion = CircleExclusion(0.0, 0.0, 0.35)
    segments = plan_coverage_segments(
        -1.5,
        -1.0,
        1.5,
        1.0,
        0.35,
        safety_margin=0.1,
        exclusions=(exclusion,),
        exclusion_clearance=0.15,
    )

    legs = build_mission_legs(
        (-1.3, -0.8),
        segments,
        (-1.4, -0.9, 1.4, 0.9),
        (exclusion,),
        0.15,
        0.1,
    )

    assert any(leg.blade_on for leg in legs)
    assert any(not leg.blade_on for leg in legs)
    for leg in legs:
        if not leg.blade_on:
            assert (
                (leg.target.x ** 2 + leg.target.y ** 2) ** 0.5
                >= exclusion.radius + 0.15 - 1e-6
            )


def test_mission_plan_avoids_multiple_exclusions():
    exclusions = (
        CircleExclusion(-0.45, 0.0, 0.2),
        CircleExclusion(0.45, 0.0, 0.2),
    )
    segments = plan_coverage_segments(
        -1.5,
        -0.8,
        1.5,
        0.8,
        0.3,
        safety_margin=0.1,
        exclusions=exclusions,
        exclusion_clearance=0.1,
    )

    legs = build_mission_legs(
        (-1.3, -0.6),
        segments,
        (-1.4, -0.7, 1.4, 0.7),
        exclusions,
        0.1,
        0.1,
    )

    for leg in legs:
        assert all(
            math.hypot(
                leg.target.x - exclusion.x,
                leg.target.y - exclusion.y,
            ) >= exclusion.radius + 0.1 - 1e-6
            for exclusion in exclusions
        )
