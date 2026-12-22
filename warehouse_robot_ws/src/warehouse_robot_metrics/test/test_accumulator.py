from types import SimpleNamespace

import pytest

from warehouse_robot_metrics.accumulator import MissionAccumulator
from warehouse_robot_metrics.metrics_node import MetricsNode


def started():
    metric = MissionAccumulator()
    metric.start('M-001', 10.0, 'baseline', 'WAREHOUSE_V2')
    return metric


def test_start_resets_fields():
    metric = started()
    assert metric.active
    assert metric.distance_m == 0.0
    assert metric.scenario_name == 'baseline'


def test_empty_mission_id_rejected():
    with pytest.raises(ValueError):
        MissionAccumulator().start('', 0.0, 'baseline', 'map')


def test_distance_accumulates_segments():
    metric = started()
    metric.update_pose(0.0, 0.0)
    metric.update_pose(3.0, 0.0)  # telemetry jump is ignored
    metric.update_pose(4.0, 0.0)
    assert metric.distance_m == pytest.approx(1.0)


def test_pose_before_start_is_ignored():
    metric = MissionAccumulator()
    metric.update_pose(1.0, 1.0)
    assert metric.last_pose is None


def test_distinct_safety_events_counted_once():
    metric = started()
    metric.update_safety('scan_stale')
    metric.update_safety('scan_stale')
    metric.update_safety('command_allowed')
    metric.update_safety('scan_stale')
    assert metric.safety_event_count == 2


def test_non_blocking_command_timeout_not_counted():
    metric = started()
    metric.update_safety('command_timeout')
    assert metric.safety_event_count == 0


def test_invalid_sensor_value_counts_as_safety_event():
    metric = started()
    metric.update_safety('scan_invalid_value')
    assert metric.safety_event_count == 1


def test_retry_count_is_monotonic():
    metric = started()
    metric.update_retry_count(2)
    metric.update_retry_count(1)
    assert metric.retry_count == 2


def test_finish_returns_summary_and_deactivates():
    metric = started()
    result = metric.finish(13.5, 'COMPLETED', 0)
    assert result['duration_sec'] == pytest.approx(3.5)
    assert result['final_state'] == 'COMPLETED'
    assert result['map_checksum'] == 'unknown'
    assert not metric.active


def test_finish_without_start_rejected():
    with pytest.raises(RuntimeError):
        MissionAccumulator().finish(1.0, 'FAILED', 1)


def test_admission_rejection_produces_traceable_metric():
    node = SimpleNamespace(
        scenario_name='mixed_traffic',
        map_id='WAREHOUSE_V2',
        map_checksum='abc123',
    )
    message = SimpleNamespace(
        mission_id='M-REJECTED',
        state_label='REJECTED',
        error_code=104,
        retry_count=0,
    )
    record = MetricsNode._instant_terminal_record(node, message)
    assert record['mission_id'] == 'M-REJECTED'
    assert record['map_checksum'] == 'abc123'
    assert record['duration_sec'] == 0.0
