import math

import pytest

from mower_coverage_planner.geometry import Point2D
from mower_mission.controller import (
    PathFollower,
    Pose2D,
    normalize_angle,
    run_with_limited_retries,
)


def test_angle_normalization():
    assert normalize_angle(3.0 * math.pi) == pytest.approx(math.pi)


def test_follower_rotates_before_driving():
    follower = PathFollower()

    command = follower.command(
        Pose2D(0.0, 0.0, math.pi), Point2D(1.0, 0.0, 0.0)
    )

    assert command.linear == 0.0
    assert abs(command.angular) > 0.0
    assert command.reached is False


def test_follower_reports_reached_within_tolerance():
    follower = PathFollower(distance_tolerance=0.1)

    command = follower.command(
        Pose2D(0.0, 0.0, 0.0), Point2D(0.05, 0.0, 0.0)
    )

    assert command.reached is True
    assert command.linear == 0.0
    assert command.angular == 0.0


def test_no_progress_outcome_is_retried_with_a_finite_budget():
    outcomes = iter(('no_progress', 'no_progress', 'reached'))
    retries = []

    result = run_with_limited_retries(
        lambda: next(outcomes),
        2,
        retries.append,
    )

    assert result == 'reached'
    assert retries == [1, 2]


def test_non_retryable_outcome_returns_immediately():
    calls = []

    result = run_with_limited_retries(
        lambda: calls.append(True) or 'canceled',
        2,
    )

    assert result == 'canceled'
    assert len(calls) == 1
