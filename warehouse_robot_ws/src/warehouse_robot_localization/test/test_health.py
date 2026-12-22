import math

import pytest

from warehouse_robot_localization.health import LocalizationHealth


def covariance(x=0.04, y=0.04, yaw=0.03):
    values = [0.0] * 36
    values[0] = x
    values[7] = y
    values[35] = yaw
    return values


def test_uninitialized_state():
    health = LocalizationHealth()
    assert health.evaluate(1.0, initialized=False).state == 'UNINITIALIZED'


def test_initializing_before_first_pose():
    health = LocalizationHealth()
    assert health.evaluate(1.0).state == 'INITIALIZING'


def test_good_pose_is_localized():
    health = LocalizationHealth()
    health.update(10.0, covariance())
    decision = health.evaluate(10.2)
    assert decision.localized
    assert decision.state == 'LOCALIZED'


def test_stale_pose_is_rejected():
    health = LocalizationHealth(pose_timeout_sec=0.5)
    health.update(10.0, covariance())
    assert health.evaluate(10.6).state == 'STALE'


def test_future_pose_is_rejected():
    health = LocalizationHealth()
    health.update(11.0, covariance())
    assert health.evaluate(10.0).state == 'STALE'


@pytest.mark.parametrize(
    'values',
    [covariance(x=0.30), covariance(y=0.30), covariance(yaw=0.30)],
)
def test_large_covariance_is_uncertain(values):
    health = LocalizationHealth()
    health.update(10.0, values)
    assert health.evaluate(10.1).state == 'UNCERTAIN'


def test_non_finite_covariance_is_uncertain():
    health = LocalizationHealth()
    health.update(10.0, covariance(x=math.inf))
    assert health.evaluate(10.1).state == 'UNCERTAIN'


def test_invalid_covariance_length():
    with pytest.raises(ValueError):
        LocalizationHealth().update(1.0, [0.0])


def test_live_transform_refreshes_established_pose():
    health = LocalizationHealth(pose_timeout_sec=0.5)
    health.update(10.0, covariance())
    assert health.refresh(11.0)
    assert health.evaluate(11.1).localized


def test_transform_cannot_initialize_without_amcl_pose():
    health = LocalizationHealth()
    assert not health.refresh(1.0)
    assert health.evaluate(1.0).state == 'INITIALIZING'


@pytest.mark.parametrize(
    'kwargs',
    [
        {'pose_timeout_sec': 0.0},
        {'max_position_variance': 0.0},
        {'max_yaw_variance': 0.0},
    ],
)
def test_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        LocalizationHealth(**kwargs)
