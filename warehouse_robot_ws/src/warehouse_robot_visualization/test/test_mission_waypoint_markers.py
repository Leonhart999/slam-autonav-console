import math

from geometry_msgs.msg import Pose

from warehouse_robot_visualization.warehouse_visualizer import (
    mission_waypoints_from_poses,
)


def test_converts_three_waypoint_poses_to_planar_values():
    pickup = Pose()
    pickup.position.x = -4.7
    pickup.position.y = 0.95
    dropoff = Pose()
    dropoff.position.x = 4.8
    dropoff.position.y = 3.1
    dropoff.orientation.z = 1.0
    dropoff.orientation.w = 0.0
    charger = Pose()
    charger.position.x = -5.0
    charger.position.y = -3.1
    charger.orientation.w = 1.0

    waypoints = mission_waypoints_from_poses(
        [pickup, dropoff, charger]
    )

    assert waypoints[0] == (-4.7, 0.95, 0.0)
    assert waypoints[1] == (4.8, 3.1, math.pi)
    assert waypoints[2] == (-5.0, -3.1, 0.0)


def test_rejects_incomplete_waypoint_preview():
    assert mission_waypoints_from_poses([Pose(), Pose()]) is None
