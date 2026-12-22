"""ROS 2 adapter for the deterministic quadruped SIL model."""

import math
import time

import rclpy
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import Imu, JointState
from tf2_ros import TransformBroadcaster

from quadruped_control.posture import JOINT_NAMES
from quadruped_interfaces.msg import FaultCommand, FootContactState, GaitCommand
from .model import Fault, LEGS, Motion, QuadrupedSilModel, quaternion_from_rpy


class QuadrupedSilNode(Node):
    def __init__(self):
        super().__init__("quadruped_sil")
        self.declare_parameter("update_rate", 50.0)
        self.declare_parameter("joint_response_rate", 10.0)
        self.declare_parameter("motion_command_timeout", 0.30)
        rate = float(self.get_parameter("update_rate").value)
        self.period = 1.0 / rate
        self.model = QuadrupedSilModel(
            float(self.get_parameter("joint_response_rate").value)
        )
        self.commands = {name: 0.0 for name in JOINT_NAMES}
        self.contacts = {name: True for name in LEGS}
        self.motion = Motion()
        self.last_motion_command = 0.0
        self.fault = Fault()
        self.fault_deadline = 0.0
        self.joint_pub = self.create_publisher(JointState, "/joint_states", 10)
        self.imu_pub = self.create_publisher(Imu, "/quadruped/imu/data", 10)
        self.contact_pub = self.create_publisher(
            FootContactState, "/quadruped/foot_contacts", 10
        )
        self.odom_pub = self.create_publisher(Odometry, "/quadruped/odom", 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.create_subscription(
            JointState, "/quadruped/joint_commands/safe", self._on_joints, 10
        )
        self.create_subscription(
            GaitCommand, "/quadruped/gait_commands/safe", self._on_gait, 10
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        self.create_timer(self.period, self._update)

    def _on_joints(self, message):
        for name, position in zip(message.name, message.position):
            if name in self.commands and math.isfinite(position):
                self.commands[name] = float(position)

    def _on_gait(self, message):
        self.motion = Motion(
            float(message.linear_x), float(message.linear_y),
            float(message.angular_z), bool(message.active),
        )
        swing_tokens = message.phase_name.removeprefix("SWING_").lower()
        self.contacts = {
            leg: not (message.phase_name.startswith("SWING_") and leg in swing_tokens)
            for leg in LEGS
        }
        self.last_motion_command = time.monotonic()

    def _on_fault(self, message):
        self.fault = Fault(message.fault_type, float(message.value))
        self.fault_deadline = time.monotonic() + max(0.0, float(message.duration))
        if message.fault_type == "none":
            self.fault_deadline = 0.0

    def _update(self):
        now = time.monotonic()
        if self.fault_deadline and now >= self.fault_deadline:
            self.fault = Fault()
            self.fault_deadline = 0.0
        timeout = float(self.get_parameter("motion_command_timeout").value)
        motion = self.motion
        contacts = self.contacts
        if not self.last_motion_command or now - self.last_motion_command > timeout:
            motion = Motion()
            contacts = {leg: True for leg in LEGS}
        state = self.model.step(
            self.period, self.commands, contacts=contacts, motion=motion, fault=self.fault
        )
        stamp = self.get_clock().now().to_msg()

        joints = JointState()
        joints.header.stamp = stamp
        joints.name = list(JOINT_NAMES)
        joints.position = [state.positions[name] for name in JOINT_NAMES]
        joints.velocity = [state.velocities[name] for name in JOINT_NAMES]
        self.joint_pub.publish(joints)

        contact = FootContactState()
        contact.header.stamp = stamp
        contact.header.frame_id = "base_footprint"
        for leg in LEGS:
            setattr(contact, f"{leg}_contact", state.contacts[leg])
            setattr(contact, f"{leg}_force", 90.0 if state.contacts[leg] else 0.0)
        self.contact_pub.publish(contact)

        if state.imu_available:
            imu = Imu()
            imu.header.stamp = stamp
            imu.header.frame_id = "base_link"
            x, y, z, w = quaternion_from_rpy(state.roll_deg, state.pitch_deg, state.yaw)
            imu.orientation.x, imu.orientation.y = x, y
            imu.orientation.z, imu.orientation.w = z, w
            imu.orientation_covariance = [0.001, 0.0, 0.0, 0.0, 0.001, 0.0, 0.0, 0.0, 0.002]
            imu.linear_acceleration.z = 9.80665
            self.imu_pub.publish(imu)

        _, _, z, w = quaternion_from_rpy(0.0, 0.0, state.yaw)
        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_footprint"
        odom.pose.pose.position.x = state.x
        odom.pose.pose.position.y = state.y
        odom.pose.pose.orientation.z = z
        odom.pose.pose.orientation.w = w
        odom.twist.twist.linear.x = motion.linear_x if motion.active else 0.0
        odom.twist.twist.linear.y = motion.linear_y if motion.active else 0.0
        odom.twist.twist.angular.z = motion.angular_z if motion.active else 0.0
        self.odom_pub.publish(odom)

        transform = TransformStamped()
        transform.header.stamp = stamp
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_footprint"
        transform.transform.translation.x = state.x
        transform.transform.translation.y = state.y
        transform.transform.rotation.z = z
        transform.transform.rotation.w = w
        self.tf_broadcaster.sendTransform(transform)


def main(args=None):
    rclpy.init(args=args)
    node = QuadrupedSilNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
