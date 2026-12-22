"""ROS 2 adapter for deterministic 0.8.0 control-performance diagnostics."""

from dataclasses import replace
import time

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import ControlMetrics, FaultCommand
from quadruped_interfaces.srv import SetControlProfile
from .performance import ControlProfile, evaluate_control, validate_profile


class ControlDiagnosticsNode(Node):
    def __init__(self):
        super().__init__("quadruped_control_diagnostics")
        self.declare_parameter("publish_rate", 20.0)
        self.profile = ControlProfile()
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.publisher = self.create_publisher(
            ControlMetrics, "/quadruped/control_metrics", 10
        )
        self.create_service(
            SetControlProfile, "/quadruped/control/set_profile", self._set_profile
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        rate = float(self.get_parameter("publish_rate").value)
        self.create_timer(1.0 / rate, self._publish)

    def _set_profile(self, request, response):
        profile = ControlProfile(
            loop_period_ms=float(request.loop_period_ms),
            loop_jitter_ms=float(request.loop_jitter_ms),
            host_latency_us=float(request.host_latency_us),
            mpc_solve_time_ms=float(request.mpc_solve_time_ms),
            mpc_period_ms=float(request.mpc_period_ms),
            mpc_feasible=bool(request.mpc_feasible),
            vertical_force_error_ratio=float(request.vertical_force_error_ratio),
            friction_utilization=float(request.friction_utilization),
            torque_tracking_error_ratio=float(request.torque_tracking_error_ratio),
            saturation_ratio=float(request.saturation_ratio),
            continuous_saturation_ms=float(request.continuous_saturation_ms),
            mode_switch_torque_slew_nm_s=float(request.mode_switch_torque_slew_nm_s),
            policy_action=float(request.policy_action),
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
        if self.fault_type == "mpc_infeasible":
            return replace(self.profile, mpc_feasible=False)
        if self.fault_type in {"control_overrun", "control_watchdog_timeout"}:
            return replace(self.profile, loop_jitter_ms=max(0.4, abs(self.fault_value)))
        if self.fault_type == "torque_limit_bypass":
            return replace(self.profile, friction_utilization=1.2)
        return self.profile

    def _publish(self):
        outcome = evaluate_control(self._effective_profile())
        message = ControlMetrics()
        message.header.stamp = self.get_clock().now().to_msg()
        for field in (
            "state", "state_name", "loop_period_ms", "loop_p99_ms", "loop_max_ms",
            "host_latency_us", "mpc_solve_time_ms", "mpc_budget_ms", "mpc_fallback",
            "vertical_force_error_ratio", "friction_utilization",
            "torque_tracking_error_ratio", "saturation_ratio",
            "continuous_saturation_ms", "mode_switch_torque_slew_nm_s",
            "command_clamped", "safe_to_execute", "reason",
        ):
            setattr(message, field, getattr(outcome, field))
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = ControlDiagnosticsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
