"""ROS 2 adapter for deterministic elevation mapping and foothold planning."""

import time

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

from quadruped_interfaces.msg import (
    ElevationMap, FaultCommand, FootholdPlan, PerceptionState,
)
from quadruped_interfaces.srv import SetPerceptionProfile
from .model import (
    PerceptionProfile, evaluate_perception, plan_footholds, validate_profile,
)


class PerceptionNode(Node):
    def __init__(self):
        super().__init__("quadruped_perception")
        defaults = PerceptionProfile()
        self.declare_parameter("publish_rate", 10.0)
        self.declare_parameter("freshness_timeout_seconds", defaults.freshness_timeout_seconds)
        self.declare_parameter("terrain_profile", defaults.terrain_profile)
        self.declare_parameter("step_height_m", defaults.step_height_m)
        self.declare_parameter("obstacle_x_m", defaults.obstacle_x_m)
        self.declare_parameter("light_lux", defaults.light_lux)
        self.declare_parameter("reflectivity", defaults.reflectivity)
        self.declare_parameter("occlusion_ratio", defaults.occlusion_ratio)
        self.declare_parameter("sync_error_ms", defaults.sync_error_ms)
        self.elevation_pub = self.create_publisher(
            ElevationMap, "/quadruped/elevation_map", 10
        )
        self.state_pub = self.create_publisher(
            PerceptionState, "/quadruped/perception_state", 10
        )
        self.foothold_pub = self.create_publisher(
            FootholdPlan, "/quadruped/foothold_plan", 10
        )
        self.create_subscription(
            FaultCommand, "/quadruped/faults/command", self._on_fault, 10
        )
        self.create_service(
            SetPerceptionProfile,
            "/quadruped/perception/set_profile",
            self._set_profile,
        )
        now = time.monotonic()
        self.last_map_time = now
        self.dropout_deadline = 0.0
        self.occlusion_override = None
        self.occlusion_deadline = 0.0
        rate = max(1.0, float(self.get_parameter("publish_rate").value))
        self.create_timer(1.0 / rate, self._publish)

    def _profile(self, map_age_seconds=0.0):
        occlusion = float(self.get_parameter("occlusion_ratio").value)
        if self.occlusion_override is not None:
            occlusion = self.occlusion_override
        return PerceptionProfile(
            terrain_profile=str(self.get_parameter("terrain_profile").value),
            step_height_m=float(self.get_parameter("step_height_m").value),
            obstacle_x_m=float(self.get_parameter("obstacle_x_m").value),
            light_lux=float(self.get_parameter("light_lux").value),
            reflectivity=float(self.get_parameter("reflectivity").value),
            occlusion_ratio=occlusion,
            sync_error_ms=float(self.get_parameter("sync_error_ms").value),
            map_age_seconds=map_age_seconds,
            freshness_timeout_seconds=float(
                self.get_parameter("freshness_timeout_seconds").value
            ),
        )

    def _set_profile(self, request, response):
        profile = PerceptionProfile(
            terrain_profile=request.terrain_profile,
            step_height_m=float(request.step_height_m),
            obstacle_x_m=float(request.obstacle_x_m),
            light_lux=float(request.light_lux),
            reflectivity=float(request.reflectivity),
            occlusion_ratio=float(request.occlusion_ratio),
            sync_error_ms=float(request.sync_error_ms),
        )
        response.accepted, response.message = validate_profile(profile)
        if response.accepted:
            self.set_parameters([
                Parameter("terrain_profile", value=profile.terrain_profile),
                Parameter("step_height_m", value=profile.step_height_m),
                Parameter("obstacle_x_m", value=profile.obstacle_x_m),
                Parameter("light_lux", value=profile.light_lux),
                Parameter("reflectivity", value=profile.reflectivity),
                Parameter("occlusion_ratio", value=profile.occlusion_ratio),
                Parameter("sync_error_ms", value=profile.sync_error_ms),
            ])
            response.message = "perception profile applied"
        return response

    def _on_fault(self, message):
        now = time.monotonic()
        duration = max(0.0, float(message.duration))
        if message.fault_type in {"perception_dropout", "map_freeze"}:
            self.dropout_deadline = now + duration
        elif message.fault_type == "camera_occlusion":
            self.occlusion_override = min(1.0, max(0.0, float(message.value)))
            self.occlusion_deadline = now + duration
        elif message.fault_type == "none":
            self.dropout_deadline = 0.0
            self.occlusion_override = None
            self.occlusion_deadline = 0.0

    def _publish_state(self, outcome, stamp):
        message = PerceptionState()
        message.header.stamp = stamp
        message.header.frame_id = "base_footprint"
        message.state = outcome.state
        message.state_name = outcome.state_name
        message.terrain_class = outcome.terrain_class
        message.map_age_seconds = outcome.map_age_seconds
        message.hole_ratio = outcome.hole_ratio
        message.height_std_dev_m = outcome.height_std_dev_m
        message.max_height_error_m = outcome.max_height_error_m
        message.step_edge_error_m = outcome.step_edge_error_m
        message.step_height_error_m = outcome.step_height_error_m
        message.map_clear_delay_s = outcome.map_clear_delay_s
        message.sync_error_ms = outcome.sync_error_ms
        message.blind_mode = outcome.blind_mode
        message.safe_to_traverse = outcome.safe_to_traverse
        message.reason = outcome.reason
        self.state_pub.publish(message)

    def _publish(self):
        now = time.monotonic()
        if self.occlusion_deadline and now >= self.occlusion_deadline:
            self.occlusion_override = None
            self.occlusion_deadline = 0.0
        dropping = self.dropout_deadline and now < self.dropout_deadline
        age = now - self.last_map_time if dropping else 0.0
        try:
            outcome = evaluate_perception(self._profile(age))
        except ValueError as error:
            self.get_logger().error(str(error))
            return
        stamp = self.get_clock().now().to_msg()
        self._publish_state(outcome, stamp)
        if dropping:
            return
        self.dropout_deadline = 0.0
        self.last_map_time = now

        elevation = ElevationMap()
        elevation.header.stamp = stamp
        elevation.header.frame_id = "base_footprint"
        elevation.width = outcome.width
        elevation.height = outcome.height
        elevation.resolution = outcome.resolution
        elevation.origin_x = outcome.origin_x
        elevation.origin_y = outcome.origin_y
        elevation.elevation_m = list(outcome.elevations)
        elevation.valid = list(outcome.valid)
        self.elevation_pub.publish(elevation)

        plan = plan_footholds(outcome)
        footholds = FootholdPlan()
        footholds.header.stamp = stamp
        footholds.header.frame_id = "base_footprint"
        footholds.terrain_class = outcome.terrain_class
        footholds.leg_names = list(plan.leg_names)
        footholds.x_m = list(plan.x_m)
        footholds.y_m = list(plan.y_m)
        footholds.z_m = list(plan.z_m)
        footholds.safe = list(plan.safe)
        footholds.all_safe = plan.all_safe
        footholds.reason = plan.reason
        self.foothold_pub.publish(footholds)


def main(args=None):
    rclpy.init(args=args)
    node = PerceptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
