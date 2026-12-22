"""ROS 2 static oracle and dynamic endurance simulator for 0.8.0."""

from dataclasses import replace
import math
import time

from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger

from quadruped_interfaces.msg import EnergyMetrics, FaultCommand, PowerState, RobotState
from quadruped_interfaces.srv import SetEnduranceProfile, SetPowerProfile
from .endurance import (
    BatterySimulator, EnduranceProfile, estimate_power, validate_endurance_profile,
)
from .model import PowerProfile, evaluate_power, validate_profile


class PowerNode(Node):
    def __init__(self):
        super().__init__("quadruped_power")
        self.declare_parameter("publish_rate", 10.0)
        self.declare_parameter("dynamic_mode", False)
        self.declare_parameter("capacity_wh", 500.0)
        self.declare_parameter("initial_soc_percent", 100.0)
        self.declare_parameter("state_of_health", 1.0)
        self.declare_parameter("ambient_temperature_c", 25.0)
        self.declare_parameter("electronics_power_w", 35.0)
        self.declare_parameter("nominal_drive_power_w", 165.0)
        self.declare_parameter("drive_efficiency", 0.82)
        self.declare_parameter("regeneration_efficiency", 0.10)
        self.declare_parameter("internal_resistance_ohm", 0.08)
        self.declare_parameter("motion_power_scale", 12.0)
        self.declare_parameter("time_scale", 1.0)
        self.dynamic_mode = bool(self.get_parameter("dynamic_mode").value)
        self.profile = PowerProfile()
        self.endurance_profile = self._profile_from_parameters()
        self.simulator = BatterySimulator(self.endurance_profile)
        self.fault_type = "none"
        self.fault_value = 0.0
        self.fault_deadline = 0.0
        self.joint_velocities = ()
        self.joint_efforts = ()
        self.motion_active = False
        self.speed_mps = 0.0
        self.pending_actual_distance_m = 0.0
        self.last_position = None
        self.last_update_seconds = None

        self.publisher = self.create_publisher(PowerState, "/quadruped/power_state", 10)
        self.energy_publisher = self.create_publisher(
            EnergyMetrics, "/quadruped/energy_metrics", 10
        )
        self.create_service(SetPowerProfile, "/quadruped/power/set_profile", self._set_profile)
        self.create_service(
            SetEnduranceProfile,
            "/quadruped/power/set_endurance_profile",
            self._set_endurance_profile,
        )
        self.create_service(Trigger, "/quadruped/power/reset_endurance", self._reset)
        self.create_subscription(FaultCommand, "/quadruped/faults/command", self._on_fault, 10)
        self.create_subscription(JointState, "/joint_states", self._on_joints, 10)
        self.create_subscription(Odometry, "/quadruped/odom", self._on_odom, 10)
        self.create_subscription(RobotState, "/quadruped/robot_state", self._on_robot_state, 10)
        rate = float(self.get_parameter("publish_rate").value)
        self.publish_period = 1.0 / rate
        self.create_timer(self.publish_period, self._publish)

    def _profile_from_parameters(self):
        return EnduranceProfile(
            capacity_wh=float(self.get_parameter("capacity_wh").value),
            initial_soc_percent=float(self.get_parameter("initial_soc_percent").value),
            state_of_health=float(self.get_parameter("state_of_health").value),
            ambient_temperature_c=float(
                self.get_parameter("ambient_temperature_c").value
            ),
            electronics_power_w=float(self.get_parameter("electronics_power_w").value),
            nominal_drive_power_w=float(
                self.get_parameter("nominal_drive_power_w").value
            ),
            drive_efficiency=float(self.get_parameter("drive_efficiency").value),
            regeneration_efficiency=float(
                self.get_parameter("regeneration_efficiency").value
            ),
            internal_resistance_ohm=float(
                self.get_parameter("internal_resistance_ohm").value
            ),
            motion_power_scale=float(self.get_parameter("motion_power_scale").value),
            time_scale=float(self.get_parameter("time_scale").value),
        )

    def _set_profile(self, request, response):
        profile = replace(
            self.profile,
            soc_percent=float(request.soc_percent),
            reference_soc_percent=float(request.reference_soc_percent),
            capacity_wh=float(request.capacity_wh),
            voltage_v=float(request.voltage_v),
            current_a=float(request.current_a),
            temperature_c=float(request.temperature_c),
            load_power_w=float(request.load_power_w),
            speed_mps=float(request.speed_mps),
            charging=bool(request.charging),
        )
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.profile = profile
        return response

    def _set_endurance_profile(self, request, response):
        profile = EnduranceProfile(
            capacity_wh=float(request.capacity_wh),
            initial_soc_percent=float(request.initial_soc_percent),
            state_of_health=float(request.state_of_health),
            ambient_temperature_c=float(request.ambient_temperature_c),
            electronics_power_w=float(request.electronics_power_w),
            nominal_drive_power_w=float(request.nominal_drive_power_w),
            drive_efficiency=float(request.drive_efficiency),
            regeneration_efficiency=float(request.regeneration_efficiency),
            internal_resistance_ohm=float(request.internal_resistance_ohm),
            motion_power_scale=float(request.motion_power_scale),
            time_scale=float(request.time_scale),
        )
        response.accepted, response.message = validate_endurance_profile(profile)
        if response.accepted:
            self.dynamic_mode = bool(request.dynamic_mode)
            self.endurance_profile = profile
            self.simulator = BatterySimulator(profile)
            self.last_update_seconds = None
            self.pending_actual_distance_m = 0.0
        return response

    def _reset(self, _request, response):
        self.simulator.reset()
        self.last_update_seconds = None
        self.pending_actual_distance_m = 0.0
        self.last_position = None
        response.success = True
        response.message = "endurance integrator reset"
        return response

    def _on_fault(self, message):
        self.fault_type = message.fault_type
        self.fault_value = float(message.value)
        self.fault_deadline = time.monotonic() + max(0.0, float(message.duration))
        if message.fault_type == "none":
            self.fault_deadline = 0.0

    def _on_joints(self, message):
        velocities = tuple(float(value) for value in message.velocity)
        efforts = tuple(float(value) for value in message.effort)
        if not velocities or not all(math.isfinite(value) for value in velocities):
            return
        self.joint_velocities = velocities
        self.joint_efforts = (
            efforts
            if len(efforts) == len(velocities)
            and all(math.isfinite(value) for value in efforts)
            else ()
        )

    def _on_odom(self, message):
        position = (message.pose.pose.position.x, message.pose.pose.position.y)
        if self.last_position is not None:
            delta = math.hypot(
                position[0] - self.last_position[0],
                position[1] - self.last_position[1],
            )
            if math.isfinite(delta) and delta < 2.0:
                self.pending_actual_distance_m += delta
        self.last_position = position
        velocity = message.twist.twist.linear
        speed = math.hypot(velocity.x, velocity.y)
        if math.isfinite(speed):
            self.speed_mps = speed

    def _on_robot_state(self, message):
        self.motion_active = bool(message.command_active)
        if self.speed_mps <= 1e-6:
            self.speed_mps = abs(float(message.linear_x))

    def _fault_is_active(self):
        if self.fault_deadline and time.monotonic() >= self.fault_deadline:
            self.fault_type = "none"
            self.fault_deadline = 0.0
        return self.fault_type

    def _apply_fault(self, profile):
        fault = self._fault_is_active()
        if fault == "battery_undervoltage":
            return replace(profile, voltage_v=min(36.0, abs(self.fault_value)))
        if fault == "battery_overcurrent":
            return replace(profile, current_a=max(65.0, abs(self.fault_value)))
        if fault == "battery_overtemperature":
            return replace(profile, temperature_c=max(65.0, abs(self.fault_value)))
        if fault == "battery_low_soc":
            return replace(profile, soc_percent=min(8.0, abs(self.fault_value)))
        return profile

    def _publish_power_state(self, outcome, stamp):
        message = PowerState()
        message.header.stamp = stamp
        for field in (
            "state", "state_name", "soc_percent", "reference_soc_percent",
            "soc_error_percent", "voltage_v", "current_a", "temperature_c",
            "power_w", "estimated_runtime_minutes", "estimated_range_km",
            "speed_limit_ratio", "return_home_required", "charging",
            "safe_to_operate", "reason",
        ):
            setattr(message, field, getattr(outcome, field))
        self.publisher.publish(message)

    def _publish_static(self, stamp):
        profile = self._apply_fault(self.profile)
        outcome = evaluate_power(profile)
        self._publish_power_state(outcome, stamp)
        metrics = EnergyMetrics()
        metrics.header.stamp = stamp
        metrics.dynamic_mode = False
        metrics.estimation_source = "static_profile_oracle"
        metrics.instantaneous_power_w = outcome.power_w
        metrics.average_power_w = outcome.power_w
        metrics.usable_capacity_wh = profile.capacity_wh
        metrics.projected_runtime_minutes = outcome.estimated_runtime_minutes
        metrics.projected_range_km = outcome.estimated_range_km
        metrics.state_of_health = 1.0
        metrics.time_scale = 1.0
        self.energy_publisher.publish(metrics)

    def _publish_dynamic(self, stamp):
        now = self.get_clock().now().nanoseconds / 1e9
        if self.last_update_seconds is None:
            duration = self.publish_period
        else:
            duration = now - self.last_update_seconds
            if duration <= 0.0 or duration > 2.0:
                duration = self.publish_period
        self.last_update_seconds = now
        estimate = estimate_power(
            self.endurance_profile,
            self.joint_velocities,
            self.joint_efforts,
            self.motion_active,
        )
        state = self.simulator.step(
            duration,
            estimate.electrical_power_w,
            self.speed_mps,
            self.pending_actual_distance_m,
        )
        self.pending_actual_distance_m = 0.0
        dynamic_profile = PowerProfile(
            soc_percent=state.soc_percent,
            reference_soc_percent=state.soc_percent,
            capacity_wh=state.usable_capacity_wh,
            voltage_v=state.voltage_v,
            current_a=state.current_a,
            temperature_c=state.temperature_c,
            load_power_w=state.average_power_w,
            speed_mps=self.speed_mps,
        )
        outcome = evaluate_power(self._apply_fault(dynamic_profile))
        self._publish_power_state(outcome, stamp)

        metrics = EnergyMetrics()
        metrics.header.stamp = stamp
        metrics.dynamic_mode = True
        metrics.estimation_source = estimate.source
        for field in (
            "instantaneous_power_w", "average_power_w", "peak_power_w",
            "consumed_energy_wh", "usable_capacity_wh",
            "equivalent_runtime_minutes", "actual_runtime_minutes",
            "equivalent_distance_m", "actual_distance_m", "energy_per_km_wh",
            "projected_runtime_minutes", "projected_range_km",
        ):
            setattr(metrics, field, getattr(state, field))
        metrics.state_of_health = self.endurance_profile.state_of_health
        metrics.time_scale = self.endurance_profile.time_scale
        self.energy_publisher.publish(metrics)

    def _publish(self):
        stamp = self.get_clock().now().to_msg()
        if self.dynamic_mode:
            self._publish_dynamic(stamp)
        else:
            self._publish_static(stamp)


def main(args=None):
    rclpy.init(args=args)
    node = PowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
