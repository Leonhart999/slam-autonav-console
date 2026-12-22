"""ROS 2 estimator health classifier for IMU and four-foot contact streams."""

import math
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu

from quadruped_interfaces.msg import EstimationState, FootContactState
from .logic import classify


def quaternion_to_roll_pitch(x, y, z, w):
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)
    sinp = 2.0 * (w * y - z * x)
    pitch = math.copysign(math.pi / 2.0, sinp) if abs(sinp) >= 1.0 else math.asin(sinp)
    return math.degrees(roll), math.degrees(pitch)


class EstimatorNode(Node):
    def __init__(self):
        super().__init__("quadruped_estimator")
        self.declare_parameter("warning_deg", 8.0)
        self.declare_parameter("unstable_deg", 15.0)
        self.declare_parameter("fallen_deg", 35.0)
        self.declare_parameter("stale_seconds", 0.5)
        self.roll_deg = 0.0
        self.pitch_deg = 0.0
        self.contact_count = 0
        self.last_imu = 0.0
        self.last_contacts = 0.0
        self.publisher = self.create_publisher(
            EstimationState, "/quadruped/estimation_state", 10
        )
        self.create_subscription(Imu, "/quadruped/imu/data", self._imu, 20)
        self.create_subscription(
            FootContactState, "/quadruped/foot_contacts", self._contacts, 20
        )
        self.create_timer(0.02, self._publish)

    def _imu(self, message):
        q = message.orientation
        self.roll_deg, self.pitch_deg = quaternion_to_roll_pitch(q.x, q.y, q.z, q.w)
        self.last_imu = time.monotonic()

    def _contacts(self, message):
        self.contact_count = sum((
            message.front_left_contact, message.front_right_contact,
            message.rear_left_contact, message.rear_right_contact,
        ))
        self.last_contacts = time.monotonic()

    def _publish(self):
        now = time.monotonic()
        stale = float(self.get_parameter("stale_seconds").value)
        result = classify(
            self.roll_deg, self.pitch_deg, self.contact_count,
            imu_fresh=bool(self.last_imu and now - self.last_imu <= stale),
            contacts_fresh=bool(self.last_contacts and now - self.last_contacts <= stale),
            warning_deg=float(self.get_parameter("warning_deg").value),
            unstable_deg=float(self.get_parameter("unstable_deg").value),
            fallen_deg=float(self.get_parameter("fallen_deg").value),
        )
        message = EstimationState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.state = result.state
        message.state_name = result.state_name
        message.roll_deg = self.roll_deg
        message.pitch_deg = self.pitch_deg
        message.contact_count = self.contact_count
        message.reason = result.reason
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = EstimatorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
