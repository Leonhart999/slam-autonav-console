import math

import pytest

from warehouse_robot_safety.input_validation import (
    validate_battery,
    validate_localization,
    validate_odom,
    validate_scan,
    validate_source_timestamp,
)


def test_current_timestamp_is_valid():
    assert validate_source_timestamp(10.0, 9.8, 0.5) == ''


def test_old_timestamp_is_rejected():
    assert validate_source_timestamp(10.0, 9.0, 0.5) == 'timestamp_stale'


def test_future_timestamp_is_rejected():
    assert validate_source_timestamp(10.0, 10.2, 0.5) == 'timestamp_future'


def test_small_clock_skew_is_allowed():
    assert validate_source_timestamp(10.0, 10.1, 0.5) == ''


@pytest.mark.parametrize('timeout,tolerance', [(0.0, 0.1), (1.0, -0.1)])
def test_invalid_timestamp_configuration_is_rejected(timeout, tolerance):
    with pytest.raises(ValueError):
        validate_source_timestamp(10.0, 10.0, timeout, tolerance)


def test_scan_allows_infinite_no_return_measurements():
    assert validate_scan([1.0, math.inf], 0.1, 8.0) == ''


def test_scan_rejects_nan_measurement():
    assert validate_scan([1.0, math.nan], 0.1, 8.0) == 'invalid_value'


def test_scan_rejects_empty_ranges():
    assert validate_scan([], 0.1, 8.0) == 'empty'


def test_scan_rejects_invalid_limits():
    assert validate_scan([1.0], 2.0, 1.0) == 'invalid_value'


def test_odom_rejects_non_finite_value():
    assert validate_odom([0.0, math.nan, 1.0]) == 'invalid_value'


def test_odom_accepts_finite_values():
    assert validate_odom([0.0, -1.0, 1.0]) == ''


@pytest.mark.parametrize('value', [math.nan, -0.1, 1.1])
def test_battery_rejects_invalid_percentage(value):
    assert validate_battery(value) == 'invalid_value'


def test_battery_accepts_normalized_percentage():
    assert validate_battery(0.75) == ''


def test_localization_rejects_negative_age():
    assert validate_localization(0.1, 0.1, -0.1) == 'invalid_value'


def test_localization_accepts_finite_non_negative_values():
    assert validate_localization(0.1, 0.2, 0.3) == ''
