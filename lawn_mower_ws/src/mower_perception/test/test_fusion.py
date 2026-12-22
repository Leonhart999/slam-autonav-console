import math
from types import SimpleNamespace

import pytest

from mower_perception.fusion import ProximityFusion, sector_minimum


def test_proximity_thresholds_and_stop_hysteresis():
    fusion = ProximityFusion(0.2, 0.5, 0.7, 0.6)
    clear = {name: 1.0 for name in ('front', 'rear', 'left', 'right')}
    sources = {name: 'lidar' for name in clear}

    assert fusion.decide(clear, sources, True).state == 'CLEAR'
    clear['front'] = 0.4
    slow = fusion.decide(clear, sources, True)
    assert slow.state == 'SLOW'
    assert 0.0 < slow.speed_limit < 0.6
    clear['front'] = 0.1
    assert fusion.decide(clear, sources, True).state == 'STOP'
    clear['front'] = 0.6
    assert fusion.decide(clear, sources, True).state == 'STOP'
    clear['front'] = 0.8
    assert fusion.decide(clear, sources, True).state == 'CLEAR'


def test_stale_sensor_data_fails_safe():
    fusion = ProximityFusion(0.2, 0.5, 0.7, 0.6)
    distances = {name: math.inf for name in (
        'front', 'rear', 'left', 'right'
    )}

    decision = fusion.decide(distances, {}, False)

    assert decision.state == 'STALE'
    assert decision.speed_limit == 0.0


def test_sector_minimum_filters_angles_nan_and_out_of_range():
    scan = SimpleNamespace(
        angle_min=-math.pi / 2.0,
        angle_increment=math.pi / 4.0,
        range_min=0.05,
        range_max=5.0,
        ranges=[0.4, float('nan'), 1.2, 0.6, 0.3],
    )

    assert sector_minimum(scan, 0.0, 0.1) == pytest.approx(1.2)
    assert sector_minimum(scan, math.pi / 2.0, 0.1) == pytest.approx(0.3)
