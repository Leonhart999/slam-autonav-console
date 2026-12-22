import math

import pytest

from warehouse_robot_safety.freshness import FreshnessMonitor


def make_monitor():
    return FreshnessMonitor({'scan': 0.5, 'odom': 0.4, 'battery': 2.0})


def test_missing_input_is_stale():
    decision = make_monitor().evaluate(10.0)
    assert not decision.safe
    assert decision.reason == 'scan_stale'
    assert math.isinf(decision.ages['scan'])


def test_all_inputs_fresh():
    monitor = make_monitor()
    for name in ('scan', 'odom', 'battery'):
        monitor.update(name, 10.0)
    decision = monitor.evaluate(10.2)
    assert decision.safe
    assert decision.reason == 'inputs_fresh'


def test_timeout_is_enforced_per_input():
    monitor = make_monitor()
    monitor.update('scan', 10.0)
    monitor.update('odom', 10.0)
    monitor.update('battery', 10.0)
    decision = monitor.evaluate(10.45)
    assert decision.reason == 'odom_stale'


def test_required_subset_ignores_optional_input():
    monitor = make_monitor()
    monitor.update('scan', 10.0)
    assert monitor.evaluate(10.1, required=['scan']).safe


def test_future_timestamp_is_not_fresh():
    monitor = make_monitor()
    monitor.update('scan', 11.0)
    assert math.isinf(monitor.age('scan', 10.0))


@pytest.mark.parametrize('timeout', [0.0, -1.0])
def test_invalid_timeout_rejected(timeout):
    with pytest.raises(ValueError):
        FreshnessMonitor({'scan': timeout})


def test_unknown_input_rejected():
    monitor = make_monitor()
    with pytest.raises(KeyError):
        monitor.update('camera', 1.0)
