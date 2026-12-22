import math

from warehouse_robot_mission.controller import PlanarPose, WaypointController


def test_drives_toward_target():
    controller = WaypointController()
    command = controller.compute(
        PlanarPose(0.0, 0.0, 0.0),
        PlanarPose(1.0, 0.0, 0.0),
    )
    assert command.linear > 0.0
    assert abs(command.angular) < 1e-9
    assert not command.reached


def test_turns_before_driving_when_target_is_behind():
    controller = WaypointController()
    command = controller.compute(
        PlanarPose(0.0, 0.0, 0.0),
        PlanarPose(-1.0, 0.0, math.pi),
    )
    assert command.linear == 0.0
    assert abs(command.angular) > 0.0


def test_matches_final_heading_at_target():
    controller = WaypointController()
    command = controller.compute(
        PlanarPose(1.0, 1.0, 0.0),
        PlanarPose(1.0, 1.0, math.pi / 2.0),
    )
    assert command.linear == 0.0
    assert command.angular > 0.0
    assert not command.reached


def test_reports_reached_within_tolerances():
    controller = WaypointController()
    command = controller.compute(
        PlanarPose(1.01, 1.01, 0.01),
        PlanarPose(1.0, 1.0, 0.0),
    )
    assert command.reached
    assert command.linear == 0.0
    assert command.angular == 0.0
