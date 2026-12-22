import pytest

from mower_metrics.accumulator import MetricsAccumulator


class FakeClock:
    def __init__(self):
        self.value = 0.0

    def __call__(self):
        return self.value


def test_accumulator_tracks_distance_and_blade_time():
    clock = FakeClock()
    metrics = MetricsAccumulator(clock)
    metrics.reset('task-1', 'lawn', 1.0)
    metrics.add_pose(0.0, 0.0)
    metrics.add_pose(3.0, 4.0)
    metrics.set_blade(True)
    clock.value = 2.5
    metrics.set_blade(False)
    metrics.add_battery(0.9)
    metrics.add_battery(0.95)
    metrics.add_battery(0.8)
    clock.value = 5.0

    summary = metrics.finalize(
        'COMPLETED', 0.8, 0.98, 0.02, 0.1, 1, 1,
        2, 1, 3, 0, 4.5, '',
    )

    assert summary.traveled_distance == pytest.approx(5.0)
    assert summary.blade_work_time == pytest.approx(2.5)
    assert summary.replan_count == 2
    assert summary.blocked_duration == pytest.approx(4.5)
    assert summary.duration_sec == pytest.approx(5.0)
    assert summary.coverage_ratio == pytest.approx(0.98)
    assert summary.energy_consumed == pytest.approx(0.25)
    assert summary.software_version == '0.5.0'
    assert summary.started_at
    assert summary.ended_at
