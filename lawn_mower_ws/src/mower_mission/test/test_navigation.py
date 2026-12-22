import pytest

from mower_mission.navigation import NavigationTelemetry


def test_navigation_tracks_obstacle_edges_and_blocked_duration():
    telemetry = NavigationTelemetry('nav2')

    assert telemetry.observe_proximity('STOP', now=1.0) == 'BLOCKED'
    telemetry.observe_proximity('STOP', now=2.0)
    assert telemetry.obstacle_stop_count == 1
    assert telemetry.observe_proximity('CLEAR', now=4.0) == 'NAVIGATING'
    assert telemetry.blocked_duration == pytest.approx(3.0)


def test_navigation_counts_replans_recoveries_and_skips():
    telemetry = NavigationTelemetry()

    telemetry.record_replan()
    telemetry.record_recovery()
    telemetry.record_skip()

    assert telemetry.replan_count == 1
    assert telemetry.recovery_count == 1
    assert telemetry.skipped_segment_count == 1


def test_replan_starts_a_fresh_obstacle_wait_window():
    telemetry = NavigationTelemetry('nav2', clock=lambda: 0.0)
    telemetry.observe_proximity('STOP', now=1.0)

    telemetry.record_replan(now=4.0)

    assert telemetry.blocked_duration == pytest.approx(3.0)
    assert telemetry.blocked_since is None
    telemetry.observe_proximity('STOP', now=4.1)
    assert telemetry.blocked_since == pytest.approx(4.1)


def test_navigation_rejects_unknown_backend():
    with pytest.raises(ValueError):
        NavigationTelemetry('magic')
