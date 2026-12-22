import math

import pytest

from warehouse_robot_simulation.geometry import (
    ray_circle_distance,
    ray_occupancy_distance,
)


def test_ray_hits_circle_in_front():
    distance = ray_circle_distance(0.0, 0.0, 0.0, 1.0, 0.0, 0.2)
    assert distance == pytest.approx(0.8)


def test_ray_misses_circle_to_the_side():
    assert ray_circle_distance(0.0, 0.0, 0.0, 1.0, 0.5, 0.2) is None


def test_ray_ignores_circle_behind_sensor():
    assert ray_circle_distance(0.0, 0.0, 0.0, -1.0, 0.0, 0.2) is None


def test_rotated_ray_hits_circle():
    distance = ray_circle_distance(
        0.0, 0.0, math.pi / 2.0, 0.0, 1.0, 0.15
    )
    assert distance == pytest.approx(0.85)


def test_ray_hits_occupied_grid_cell():
    data = [0] * 25
    data[2 * 5 + 4] = 100
    distance = ray_occupancy_distance(
        0.5, 2.5, 0.0,
        0.0, 0.0, 1.0, 5, 5, data,
        0.05, 10.0,
    )
    assert distance == pytest.approx(3.5)


def test_ray_treats_unknown_grid_cell_as_blocked():
    data = [0] * 9
    data[1 * 3 + 2] = -1
    distance = ray_occupancy_distance(
        0.5, 1.5, 0.0,
        0.0, 0.0, 1.0, 3, 3, data,
        0.05, 10.0,
    )
    assert distance == pytest.approx(1.5)


def test_ray_reports_map_boundary():
    distance = ray_occupancy_distance(
        1.5, 1.5, math.pi / 2.0,
        0.0, 0.0, 1.0, 3, 3, [0] * 9,
        0.05, 10.0,
    )
    assert distance == pytest.approx(1.5)
