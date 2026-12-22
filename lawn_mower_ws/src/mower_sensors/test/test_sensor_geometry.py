import math

import pytest
from sensor_msgs.msg import Image

from mower_sensors.geometry import (
    Bounds,
    Circle,
    cone_distance,
    ray_bounds_distance,
    ray_circle_distance,
    scan_ranges,
)
from mower_sensors.sensor_node import MowerSensorNode


def test_stereo_camera_info_encodes_right_baseline():
    image = Image(height=360, width=640)
    info = MowerSensorNode._camera_info(
        image, focal=320.0, projection_offset=-38.4
    )

    assert info.p[0] == pytest.approx(320.0)
    assert info.p[3] == pytest.approx(-38.4)


def test_ray_intersects_circle_and_rectangle():
    bounds = Bounds(-2.0, -1.0, 2.0, 1.0)
    circle = Circle(1.0, 0.0, 0.25)

    assert ray_circle_distance((0.0, 0.0), 0.0, circle) == pytest.approx(
        0.75
    )
    assert ray_bounds_distance((0.0, 0.0), 0.0, bounds) == pytest.approx(
        2.0
    )


def test_scan_uses_nearest_obstacle_and_preserves_no_return():
    values = scan_ranges(
        (0.0, 0.0),
        0.0,
        Bounds(-20.0, -20.0, 20.0, 20.0),
        (Circle(2.0, 0.0, 0.5),),
        -math.pi / 2.0,
        math.pi / 2.0,
        math.pi / 2.0,
        0.05,
        10.0,
    )

    assert len(values) == 3
    assert values[1] == pytest.approx(1.5)
    assert math.isinf(values[0])


def test_ultrasonic_cone_returns_nearest_sample():
    distance = cone_distance(
        (0.0, 0.0),
        0.0,
        math.pi / 3.0,
        7,
        Bounds(-5.0, -5.0, 5.0, 5.0),
        (Circle(1.0, 0.2, 0.2),),
        0.03,
        2.0,
    )

    assert distance < 1.0


@pytest.mark.parametrize(
    'constructor',
    [
        lambda: Bounds(0.0, 0.0, 0.0, 1.0),
        lambda: Circle(0.0, 0.0, 0.0),
    ],
)
def test_invalid_geometry_is_rejected(constructor):
    with pytest.raises(ValueError):
        constructor()
