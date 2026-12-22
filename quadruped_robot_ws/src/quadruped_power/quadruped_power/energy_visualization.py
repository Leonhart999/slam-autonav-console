"""Publish a compact RViz battery and endurance overlay."""

import math

import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray

from quadruped_interfaces.msg import EnergyMetrics, PowerState


class EnergyVisualization(Node):
    def __init__(self):
        super().__init__("quadruped_energy_visualization")
        self.metrics = None
        self.power = None
        self.publisher = self.create_publisher(
            MarkerArray, "/quadruped/energy_markers", 1
        )
        self.create_subscription(
            EnergyMetrics, "/quadruped/energy_metrics", self._on_metrics, 10
        )
        self.create_subscription(PowerState, "/quadruped/power_state", self._on_power, 10)
        self.create_timer(0.2, self._publish)

    def _on_metrics(self, message):
        self.metrics = message

    def _on_power(self, message):
        self.power = message

    def _base_marker(self, marker_id, marker_type):
        marker = Marker()
        marker.header.frame_id = "base_footprint"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "quadruped_endurance"
        marker.id = marker_id
        marker.type = marker_type
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        return marker

    def _publish(self):
        if self.metrics is None or self.power is None:
            return
        soc_ratio = max(0.0, min(1.0, self.power.soc_percent / 100.0))
        background = self._base_marker(0, Marker.CUBE)
        background.pose.position.x = 0.0
        background.pose.position.y = 0.0
        background.pose.position.z = 1.02
        background.scale.x = 0.62
        background.scale.y = 0.04
        background.scale.z = 0.12
        background.color.r = 0.12
        background.color.g = 0.12
        background.color.b = 0.14
        background.color.a = 0.85

        level = self._base_marker(1, Marker.CUBE)
        level.scale.x = max(0.001, 0.60 * soc_ratio)
        level.scale.y = 0.05
        level.scale.z = 0.10
        level.pose.position.x = -0.30 + level.scale.x / 2.0
        level.pose.position.y = 0.0
        level.pose.position.z = 1.02
        level.color.r = 1.0 - soc_ratio
        level.color.g = soc_ratio
        level.color.b = 0.10
        level.color.a = 0.95

        text = self._base_marker(2, Marker.TEXT_VIEW_FACING)
        text.pose.position.x = 0.0
        text.pose.position.y = 0.0
        text.pose.position.z = 1.20
        text.scale.z = 0.11
        text.color.r = text.color.g = text.color.b = text.color.a = 1.0
        runtime = self.metrics.projected_runtime_minutes
        runtime_text = "INF" if not math.isfinite(runtime) else f"{runtime:.1f} min"
        text.text = (
            f"SOC {self.power.soc_percent:.1f}% | {self.metrics.instantaneous_power_w:.0f} W\n"
            f"{self.metrics.energy_per_km_wh:.1f} Wh/km | remain {runtime_text}"
        )
        self.publisher.publish(MarkerArray(markers=[background, level, text]))


def main(args=None):
    rclpy.init(args=args)
    node = EnergyVisualization()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
