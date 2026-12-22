"""ROS 2 operator command gateway and HMI health publisher."""

from dataclasses import replace

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import (
    CommunicationState, HmiState, OperatorCommand, PowerState, RobotState, SafetyState,
)
from quadruped_interfaces.srv import SendOperatorCommand, SetHmiProfile
from .model import HmiProfile, evaluate_hmi, indicator_for, validate_operator_command, validate_profile


class HmiNode(Node):
    def __init__(self):
        super().__init__("quadruped_hmi")
        self.declare_parameter("publish_rate", 10.0)
        self.profile = HmiProfile()
        self.sequence = 0
        self.active_source = "NONE"
        self.last_command = "NONE"
        self.robot_state = "IDLE"
        self.safety_mode = "READY"
        self.power_state = "NORMAL"
        self.communication_state = "HEALTHY"
        self.state_pub = self.create_publisher(HmiState, "/quadruped/hmi_state", 10)
        self.command_pub = self.create_publisher(
            OperatorCommand, "/quadruped/operator_command", 10
        )
        self.create_service(SetHmiProfile, "/quadruped/hmi/set_profile", self._set_profile)
        self.create_service(
            SendOperatorCommand, "/quadruped/hmi/send_command", self._send_command
        )
        self.create_subscription(RobotState, "/quadruped/robot_state", self._robot, 10)
        self.create_subscription(SafetyState, "/quadruped/safety_state", self._safety, 10)
        self.create_subscription(PowerState, "/quadruped/power_state", self._power, 10)
        self.create_subscription(
            CommunicationState, "/quadruped/communication_state", self._communication, 10
        )
        rate = float(self.get_parameter("publish_rate").value)
        self.create_timer(1.0 / rate, self._publish)

    def _set_profile(self, request, response):
        profile = replace(
            self.profile,
            remote_latency_ms=float(request.remote_latency_ms),
            remote_jitter_ms=float(request.remote_jitter_ms),
            link_quality_ratio=float(request.link_quality_ratio),
            packet_loss_ratio=float(request.packet_loss_ratio),
            command_mapping_valid=bool(request.command_mapping_valid),
            indicator_mapping_valid=bool(request.indicator_mapping_valid),
            app_connected=bool(request.app_connected),
            state_synchronized=bool(request.state_synchronized),
            reconnect_attempts=int(request.reconnect_attempts),
            reconnect_successes=int(request.reconnect_successes),
            log_completeness_ratio=float(request.log_completeness_ratio),
            timestamp_continuous=bool(request.timestamp_continuous),
            request_rate_hz=float(request.request_rate_hz),
            request_memory_growth_ratio=float(request.request_memory_growth_ratio),
        )
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.profile = profile
        return response

    def _send_command(self, request, response):
        decision = validate_operator_command(
            self.profile, request.source, request.command,
            float(request.linear_x), float(request.angular_z),
        )
        response.accepted = decision.accepted
        response.error_code = decision.error_code
        response.message = decision.message
        response.mapped_target = decision.mapped_target
        response.sequence = self.sequence
        if not decision.accepted:
            return response
        self.sequence += 1
        response.sequence = self.sequence
        self.active_source = request.source.upper()
        self.last_command = request.command.upper()
        message = OperatorCommand()
        message.header.stamp = self.get_clock().now().to_msg()
        message.sequence = self.sequence
        message.source = self.active_source
        message.command = self.last_command
        message.mapped_target = decision.mapped_target
        message.linear_x = float(request.linear_x)
        message.angular_z = float(request.angular_z)
        message.emergency_stop = decision.emergency_stop
        self.command_pub.publish(message)
        return response

    def _robot(self, message):
        self.robot_state = message.state_name

    def _safety(self, message):
        self.safety_mode = message.mode_name

    def _power(self, message):
        self.power_state = message.state_name

    def _communication(self, message):
        self.communication_state = message.state_name

    def _publish(self):
        outcome = evaluate_hmi(self.profile)
        indicator, buzzer = indicator_for(
            self.robot_state, self.safety_mode, self.power_state,
            self.communication_state,
        )
        message = HmiState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.state = outcome.state
        message.state_name = outcome.state_name
        message.active_source = self.active_source
        message.last_command = self.last_command
        message.last_sequence = self.sequence
        message.remote_latency_ms = outcome.remote_latency_ms
        message.remote_jitter_ms = outcome.remote_jitter_ms
        message.link_quality_ratio = outcome.link_quality_ratio
        message.packet_loss_ratio = outcome.packet_loss_ratio
        message.indicator_mode = indicator
        message.buzzer_active = buzzer
        message.app_connected = outcome.app_connected
        message.state_synchronized = outcome.state_synchronized
        message.reconnect_success_ratio = outcome.reconnect_success_ratio
        message.log_completeness_ratio = outcome.log_completeness_ratio
        message.timestamp_continuous = outcome.timestamp_continuous
        message.request_rate_hz = outcome.request_rate_hz
        message.request_memory_growth_ratio = outcome.request_memory_growth_ratio
        message.safe_to_operate = outcome.safe_to_operate
        message.reason = outcome.reason
        self.state_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = HmiNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
