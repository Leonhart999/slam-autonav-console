"""ROS 2 adapter for deterministic sensor-health diagnostics."""

from dataclasses import replace
import time

import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger

from quadruped_interfaces.msg import FaultCommand, SensorHealthState
from quadruped_interfaces.srv import SetSensorProfile
from .model import (
    SensorProfile, apply_sensor_fault, evaluate_sensor_health, validate_profile,
)


PROFILE_FIELDS = tuple(
    field for field in SensorProfile.__dataclass_fields__
    if field not in {"reset_required", "active_fault"}
)


class SensorHealthNode(Node):
    def __init__(self):
        super().__init__("quadruped_sensor_health")
        self.declare_parameter("publish_rate", 10.0)
        self.profile = SensorProfile()
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.reset_required_latched = False
        self.publisher = self.create_publisher(
            SensorHealthState, "/quadruped/sensor_health_state", 10
        )
        self.create_service(
            SetSensorProfile,
            "/quadruped/sensor_health/set_profile",
            self._set_profile,
        )
        self.create_service(
            Trigger, "/quadruped/sensor_health/reset", self._reset
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        rate = float(self.get_parameter("publish_rate").value)
        self.create_timer(1.0 / rate, self._publish)

    def _set_profile(self, request, response):
        values = {field: getattr(request, field) for field in PROFILE_FIELDS}
        values.update(reset_required=False, active_fault="none")
        profile = SensorProfile(**values)
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.profile = profile
        return response

    def _on_fault(self, message):
        self.fault_type = message.fault_type
        self.fault_value = float(message.value)
        self.fault_deadline = time.monotonic() + max(0.0, float(message.duration))
        if message.fault_type in {"encoder_stuck", "estimator_nan"}:
            self.reset_required_latched = True
        if message.fault_type == "none":
            self.fault_deadline = 0.0

    def _effective_profile(self):
        if self.fault_deadline and time.monotonic() >= self.fault_deadline:
            self.fault_type = "none"
            self.fault_deadline = 0.0
        profile = replace(
            self.profile, reset_required=self.reset_required_latched
        )
        return apply_sensor_fault(profile, self.fault_type, self.fault_value)

    def _reset(self, request, response):
        del request
        if self.fault_type != "none":
            response.success = False
            response.message = "reset rejected while a sensor fault is active"
            return response
        baseline = evaluate_sensor_health(
            replace(self.profile, reset_required=False, active_fault="none")
        )
        if not baseline.safe_to_operate:
            response.success = False
            response.message = "reset requires a safe baseline sensor profile"
            return response
        self.reset_required_latched = False
        response.success = True
        response.message = "sensor and estimator reinitialization accepted"
        return response

    def _publish(self):
        outcome = evaluate_sensor_health(self._effective_profile())
        message = SensorHealthState()
        message.header.stamp = self.get_clock().now().to_msg()
        for field in SensorOutcomeFields:
            setattr(message, field, getattr(outcome, field))
        self.publisher.publish(message)


SensorOutcomeFields = (
    "state", "state_name", "imu_gyro_bias_dps", "imu_drift_deg",
    "imu_temperature_drift_deg", "imu_saturation_frames", "imu_jitter_ratio",
    "imu_max_interval_ratio", "imu_resonance_peak_ratio",
    "encoder_zero_max_error_deg", "encoder_zero_std_deg",
    "encoder_repeatability_std_deg", "stuck_encoder_count",
    "contact_false_positive_ratio", "contact_false_negative_ratio",
    "contact_delay_ms", "contact_chatter_count", "position_drift_m",
    "velocity_bias_mps", "estimator_residual", "estimator_covariance",
    "estimator_latency_ms", "rejected_outlier_count", "imu_stream_fresh",
    "finite_estimate", "safe_to_operate", "reset_required", "active_fault",
    "reason",
)


def main(args=None):
    rclpy.init(args=args)
    node = SensorHealthNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
