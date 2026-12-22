#!/usr/bin/env python3
"""Translate safe JointState targets into a ros2_control trajectory command."""

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint


class GazeboCommandBridge(Node):
    def __init__(self):
        super().__init__("quadruped_gazebo_command_bridge")
        self.declare_parameter("trajectory_duration", 0.08)
        self.publisher = self.create_publisher(
            JointTrajectory, "/quadruped_controller/joint_trajectory", 10
        )
        self.create_subscription(
            JointState, "/quadruped/joint_commands/safe", self._command, 20
        )

    def _command(self, message):
        if not message.name or len(message.name) != len(message.position):
            return
        trajectory = JointTrajectory()
        trajectory.header.stamp = self.get_clock().now().to_msg()
        trajectory.joint_names = list(message.name)
        point = JointTrajectoryPoint()
        point.positions = list(message.position)
        seconds = float(self.get_parameter("trajectory_duration").value)
        point.time_from_start = Duration(seconds=seconds).to_msg()
        trajectory.points = [point]
        self.publisher.publish(trajectory)


def main(args=None):
    rclpy.init(args=args)
    node = GazeboCommandBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
