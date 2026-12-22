import math

import pytest

from warehouse_robot_mission.progress_monitor import (
    MovementMonitor,
    ProgressMonitor,
)


def test_first_feedback_starts_watchdog():
    monitor = ProgressMonitor(5.0, 0.1)
    assert monitor.update(2.0, 10.0)
    assert not monitor.stalled(14.9)


def test_meaningful_progress_restarts_window():
    monitor = ProgressMonitor(5.0, 0.1)
    monitor.update(2.0, 10.0)
    assert monitor.update(1.8, 14.0)
    assert not monitor.stalled(18.0)


def test_small_fluctuation_does_not_hide_stall():
    monitor = ProgressMonitor(5.0, 0.1)
    monitor.update(2.0, 10.0)
    assert not monitor.update(1.95, 13.0)
    assert monitor.stalled(15.1)


def test_distance_increase_does_not_count_as_progress():
    monitor = ProgressMonitor(5.0, 0.1)
    monitor.update(2.0, 10.0)
    assert not monitor.update(2.5, 12.0)


def test_invalid_distance_is_ignored():
    monitor = ProgressMonitor(5.0, 0.1)
    assert not monitor.update(math.nan, 10.0)
    assert not monitor.stalled(100.0)


def test_reset_clears_previous_progress():
    monitor = ProgressMonitor(5.0, 0.1)
    monitor.update(2.0, 10.0)
    monitor.reset()
    assert not monitor.stalled(100.0)


@pytest.mark.parametrize('timeout,progress', [(0.0, 0.1), (1.0, 0.0)])
def test_invalid_configuration_is_rejected(timeout, progress):
    with pytest.raises(ValueError):
        ProgressMonitor(timeout, progress)


def test_movement_monitor_tracks_displacement_from_anchor():
    monitor = MovementMonitor(5.0, 0.1)
    assert monitor.update(0.0, 0.0, 10.0)
    assert not monitor.update(0.05, 0.0, 12.0)
    assert monitor.update(0.11, 0.0, 13.0)
    assert not monitor.stalled(17.0)


def test_movement_monitor_detects_stationary_robot():
    monitor = MovementMonitor(5.0, 0.1)
    monitor.update(0.0, 0.0, 10.0)
    monitor.update(0.01, 0.01, 14.0)
    assert monitor.stalled(15.1)


def test_movement_monitor_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        MovementMonitor(0.0, 0.1)
