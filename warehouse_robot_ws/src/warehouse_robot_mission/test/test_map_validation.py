import pytest

from warehouse_robot_mission.map_validation import pose_has_clearance


def make_map():
    data = [0] * 100
    data[5 * 10 + 5] = 100
    return data


def test_accepts_pose_with_required_clearance():
    assert pose_has_clearance(
        2.0, 2.0,
        0.0, 0.0, 0.5, 10, 10, make_map(),
        clearance_radius=0.2,
    )


def test_rejects_pose_in_occupied_cell():
    assert not pose_has_clearance(
        2.75, 2.75,
        0.0, 0.0, 0.5, 10, 10, make_map(),
        clearance_radius=0.2,
    )


def test_rejects_pose_without_obstacle_clearance():
    assert not pose_has_clearance(
        2.25, 2.75,
        0.0, 0.0, 0.5, 10, 10, make_map(),
        clearance_radius=0.3,
    )


def test_rejects_pose_outside_map():
    assert not pose_has_clearance(
        -0.1, 1.0,
        0.0, 0.0, 0.5, 10, 10, make_map(),
        clearance_radius=0.0,
    )


def test_rejects_unknown_space():
    data = make_map()
    data[2 * 10 + 2] = -1
    assert not pose_has_clearance(
        1.25, 1.25,
        0.0, 0.0, 0.5, 10, 10, data,
        clearance_radius=0.0,
    )


def test_rejects_malformed_map():
    with pytest.raises(ValueError):
        pose_has_clearance(
            1.0, 1.0,
            0.0, 0.0, 0.5, 10, 10, [0],
        )
