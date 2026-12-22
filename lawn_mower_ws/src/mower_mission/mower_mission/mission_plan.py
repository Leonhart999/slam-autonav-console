"""Build mowing legs and safe blade-off transition routes."""

from dataclasses import dataclass

from mower_coverage_planner.geometry import plan_grid_path


@dataclass(frozen=True)
class MissionLeg:
    target: object
    blade_on: bool
    kind: str


def build_mission_legs(
    start,
    coverage_segments,
    bounds,
    exclusions,
    clearance,
    grid_resolution,
):
    """Connect coverage segments with safe blade-off A* routes."""
    legs = []
    current = start
    for segment in coverage_segments:
        transition = plan_grid_path(
            current,
            (segment.start.x, segment.start.y),
            bounds,
            exclusions,
            clearance,
            grid_resolution,
        )
        for point in transition[1:]:
            legs.append(MissionLeg(point, False, 'TRANSIT'))
        legs.append(MissionLeg(segment.end, True, 'MOWING'))
        current = (segment.end.x, segment.end.y)
    return tuple(legs)
