"""ROS 2 adapter for deterministic runtime-reliability diagnostics."""

from dataclasses import replace
import time

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import FaultCommand, ReliabilityState
from quadruped_interfaces.srv import SetReliabilityProfile
from .model import ReliabilityProfile, evaluate_reliability, validate_profile


class ReliabilityNode(Node):
    def __init__(self):
        super().__init__("quadruped_reliability")
        self.declare_parameter("publish_rate", 5.0)
        self.profile = ReliabilityProfile()
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.publisher = self.create_publisher(
            ReliabilityState, "/quadruped/reliability_state", 10
        )
        self.create_service(
            SetReliabilityProfile,
            "/quadruped/reliability/set_profile",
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
            uptime_hours=float(request.uptime_hours),
            memory_initial_mb=float(request.memory_initial_mb),
            memory_current_mb=float(request.memory_current_mb),
            cpu_average_ratio=float(request.cpu_average_ratio),
            cpu_peak_ratio=float(request.cpu_peak_ratio),
            fd_initial_count=int(request.fd_initial_count),
            fd_current_count=int(request.fd_current_count),
            reset_count=int(request.reset_count),
            watchdog_false_trigger_count=int(request.watchdog_false_trigger_count),
            disk_usage_ratio=float(request.disk_usage_ratio),
            logging_enabled=bool(request.logging_enabled),
            main_process_alive=bool(request.main_process_alive),
            api_request_rate_hz=float(request.api_request_rate_hz),
            api_error_ratio=float(request.api_error_ratio),
            regression_pass_ratio=float(request.regression_pass_ratio),
            max_metric_degradation_ratio=float(
                request.max_metric_degradation_ratio
            ),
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
        if self.fault_type == "main_process_crash":
            return replace(self.profile, main_process_alive=False)
        if self.fault_type == "storage_full":
            return replace(self.profile, disk_usage_ratio=1.0, logging_enabled=False)
        if self.fault_type == "resource_leak":
            return replace(
                self.profile,
                memory_current_mb=self.profile.memory_initial_mb * 1.10,
                fd_current_count=self.profile.fd_initial_count + 20,
            )
        if self.fault_type == "watchdog_false_trigger":
            return replace(self.profile, watchdog_false_trigger_count=1)
        if self.fault_type == "api_overload":
            return replace(self.profile, api_request_rate_hz=1500.0, api_error_ratio=0.02)
        if self.fault_type == "regression_degradation":
            return replace(
                self.profile,
                regression_pass_ratio=0.98,
                max_metric_degradation_ratio=0.10,
            )
        return self.profile

    def _publish(self):
        outcome = evaluate_reliability(self._effective_profile())
        message = ReliabilityState()
        message.header.stamp = self.get_clock().now().to_msg()
        for field in (
            "state", "state_name", "uptime_hours", "memory_growth_ratio",
            "cpu_average_ratio", "cpu_peak_ratio", "file_descriptor_growth",
            "reset_count", "watchdog_false_trigger_count", "disk_usage_ratio",
            "logging_enabled", "main_process_alive", "api_request_rate_hz",
            "api_error_ratio", "regression_pass_ratio",
            "max_metric_degradation_ratio", "safe_to_operate", "release_ready",
            "reason",
        ):
            setattr(message, field, getattr(outcome, field))
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = ReliabilityNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
