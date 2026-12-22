"""ROS 2 adapter for deterministic 0.8.0 communication health."""

from dataclasses import replace
import time

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import CommunicationState, FaultCommand
from quadruped_interfaces.srv import SetCommunicationProfile
from .model import CommunicationProfile, evaluate_communication, validate_profile


class CommunicationNode(Node):
    def __init__(self):
        super().__init__("quadruped_communication")
        self.declare_parameter("publish_rate", 10.0)
        self.profile = CommunicationProfile()
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.publisher = self.create_publisher(
            CommunicationState, "/quadruped/communication_state", 10
        )
        self.create_service(
            SetCommunicationProfile,
            "/quadruped/communication/set_profile",
            self._set_profile,
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        rate = float(self.get_parameter("publish_rate").value)
        self.create_timer(1.0 / rate, self._publish)

    def _set_profile(self, request, response):
        profile = replace(
            self.profile,
            can_load_ratio=float(request.can_load_ratio),
            can_peak_load_ratio=float(request.can_peak_load_ratio),
            can_error_count_growth=int(request.can_error_count_growth),
            can_bus_off_count=int(request.can_bus_off_count),
            api_latency_ms=float(request.api_latency_ms),
            packet_loss_ratio=float(request.packet_loss_ratio),
            command_age_seconds=float(request.command_age_seconds),
            remote_control_age_seconds=float(request.remote_control_age_seconds),
            sync_error_ms=float(request.sync_error_ms),
            malformed_input_rejected=bool(request.malformed_input_rejected),
        )
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.profile = profile
        return response

    def _on_fault(self, message):
        self.fault_type = message.fault_type
        self.fault_value = float(message.value)
        self.fault_deadline = time.monotonic() + max(0.0, float(message.duration))
        if message.fault_type == "none":
            self.fault_deadline = 0.0

    def _effective_profile(self):
        if self.fault_deadline and time.monotonic() >= self.fault_deadline:
            self.fault_type = "none"
            self.fault_deadline = 0.0
        if self.fault_type == "can_bus_off":
            return replace(self.profile, can_bus_off_count=1)
        if self.fault_type == "can_error_burst":
            return replace(self.profile, can_error_count_growth=max(1, int(abs(self.fault_value))))
        if self.fault_type == "command_link_loss":
            return replace(self.profile, command_age_seconds=1.0)
        if self.fault_type == "rc_link_loss":
            return replace(self.profile, remote_control_age_seconds=1.0)
        if self.fault_type == "malformed_command":
            return replace(self.profile, malformed_input_rejected=False)
        if self.fault_type == "time_sync_drift":
            return replace(self.profile, sync_error_ms=max(20.0, abs(self.fault_value)))
        return self.profile

    def _publish(self):
        outcome = evaluate_communication(self._effective_profile())
        message = CommunicationState()
        message.header.stamp = self.get_clock().now().to_msg()
        for field in (
            "state", "state_name", "can_load_ratio", "can_peak_load_ratio",
            "can_error_count_growth", "can_bus_off_count", "api_latency_ms",
            "packet_loss_ratio", "command_age_seconds",
            "remote_control_age_seconds", "sync_error_ms",
            "malformed_input_rejected", "command_link_alive",
            "remote_control_link_alive", "safe_to_operate", "reason",
        ):
            setattr(message, field, getattr(outcome, field))
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = CommunicationNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
