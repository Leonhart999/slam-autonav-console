"""ROS 2 adapter for the deterministic actuator health oracle."""

from dataclasses import replace
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from quadruped_control.posture import JOINT_NAMES
from quadruped_interfaces.msg import ActuatorState, FaultCommand
from quadruped_interfaces.srv import SetActuatorProfile
from .model import ActuatorProfile, evaluate_actuator, validate_profile


class ActuatorNode(Node):
    def __init__(self):
        super().__init__("quadruped_actuator")
        self.declare_parameter("publish_rate", 20.0)
        self.profile = ActuatorProfile()
        self.feedback_sequence = 0
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.publisher = self.create_publisher(
            ActuatorState, "/quadruped/actuator_state", 10
        )
        self.create_subscription(
            JointState, "/quadruped/joint_commands/safe", self._on_command, 10
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        self.create_service(
            SetActuatorProfile, "/quadruped/actuator/set_profile", self._set_profile
        )
        rate = float(self.get_parameter("publish_rate").value)
        self.create_timer(1.0 / rate, self._publish)

    def _on_command(self, message):
        if message.position:
            request = max(abs(float(value)) for value in message.position)
            self.profile = replace(self.profile, requested_position_rad=request)

    def _on_fault(self, message):
        self.fault_type = message.fault_type
        self.fault_value = float(message.value)
        self.fault_deadline = time.monotonic() + max(0.0, float(message.duration))
        if message.fault_type == "none":
            self.fault_deadline = 0.0

    def _set_profile(self, request, response):
        profile = replace(
            self.profile,
            commanded_torque_nm=float(request.commanded_torque_nm),
            torque_calibration_error_ratio=float(request.torque_calibration_error_ratio),
            requested_position_rad=float(request.requested_position_rad),
            load_ratio=float(request.load_ratio),
            motor_current_a=float(request.motor_current_a),
            initial_temperature_c=float(request.initial_temperature_c),
            ambient_temperature_c=float(request.ambient_temperature_c),
            elapsed_seconds=float(request.elapsed_seconds),
            command_latency_ms=float(request.command_latency_ms),
            feedback_drop_rate=float(request.feedback_drop_rate),
            bus_connected=bool(request.bus_connected),
        )
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.profile = profile
        return response

    def _effective_profile(self):
        if self.fault_deadline and time.monotonic() >= self.fault_deadline:
            self.fault_type = "none"
            self.fault_deadline = 0.0
        if self.fault_type == "actuator_overcurrent":
            return replace(self.profile, motor_current_a=max(35.0, abs(self.fault_value)))
        if self.fault_type == "actuator_overtemperature":
            return replace(self.profile, initial_temperature_c=max(95.0, abs(self.fault_value)))
        if self.fault_type == "feedback_dropout":
            return replace(self.profile, feedback_drop_rate=max(0.05, abs(self.fault_value)))
        if self.fault_type == "joint_bus_disconnect":
            return replace(self.profile, bus_connected=False)
        if self.fault_type == "joint_stall":
            return replace(self.profile, motor_current_a=35.0, load_ratio=1.5)
        return self.profile

    def _publish(self):
        outcome = evaluate_actuator(self._effective_profile())
        self.feedback_sequence += 1
        count = len(JOINT_NAMES)
        message = ActuatorState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.state = outcome.state
        message.state_name = outcome.state_name
        message.joint_names = list(JOINT_NAMES)
        message.commanded_torque_nm = [outcome.commanded_torque_nm] * count
        message.actual_torque_nm = [outcome.actual_torque_nm] * count
        message.motor_temperature_c = [outcome.motor_temperature_c] * count
        message.motor_current_a = [outcome.motor_current_a] * count
        message.soft_limit_active = [outcome.soft_limit_active] * count
        message.torque_saturated = [outcome.torque_saturated] * count
        message.torque_derate_ratio = outcome.torque_derate_ratio
        message.command_latency_ms = outcome.command_latency_ms
        message.feedback_drop_rate = outcome.feedback_drop_rate
        message.feedback_sequence = self.feedback_sequence
        message.safe_to_operate = outcome.safe_to_operate
        message.reason = outcome.reason
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = ActuatorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
