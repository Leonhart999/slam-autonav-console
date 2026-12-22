#!/usr/bin/env python3
"""Aggregate four Gazebo bumper topics into the versioned contact interface."""

import math
import time

from gazebo_msgs.msg import ContactsState
import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import FootContactState


LEGS = ("front_left", "front_right", "rear_left", "rear_right")


class GazeboContactBridge(Node):
    def __init__(self):
        super().__init__("quadruped_gazebo_contact_bridge")
        self.declare_parameter("contact_timeout", 0.12)
        self.last_contact = {leg: 0.0 for leg in LEGS}
        self.force = {leg: 0.0 for leg in LEGS}
        self.publisher = self.create_publisher(
            FootContactState, "/quadruped/foot_contacts", 10
        )
        for leg in LEGS:
            self.create_subscription(
                ContactsState,
                f"/quadruped/gazebo/{leg}/contacts",
                lambda message, leg_name=leg: self._contact(leg_name, message),
                20,
            )
        self.create_timer(0.02, self._publish)

    def _contact(self, leg, message):
        now = time.monotonic()
        if message.states:
            self.last_contact[leg] = now
            force = 0.0
            for state in message.states:
                vector = state.total_wrench.force
                force += math.sqrt(vector.x ** 2 + vector.y ** 2 + vector.z ** 2)
            self.force[leg] = force
        else:
            self.force[leg] = 0.0

    def _publish(self):
        now = time.monotonic()
        timeout = float(self.get_parameter("contact_timeout").value)
        message = FootContactState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = "base_footprint"
        for leg in LEGS:
            active = bool(self.last_contact[leg] and now - self.last_contact[leg] <= timeout)
            setattr(message, f"{leg}_contact", active)
            setattr(message, f"{leg}_force", self.force[leg] if active else 0.0)
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = GazeboContactBridge()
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
