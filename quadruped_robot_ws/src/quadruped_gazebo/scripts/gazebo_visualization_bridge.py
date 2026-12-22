#!/usr/bin/env python3
"""Bridge Gazebo ground truth and static SDF terrain into the RViz TF world."""

import math

from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import Odometry, Path
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from tf2_ros import TransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray

from quadruped_gazebo.visualization import load_box_visuals


class GazeboVisualizationBridge(Node):
    def __init__(self):
        super().__init__("quadruped_gazebo_visualization_bridge")
        self.declare_parameter("world_file", "")
        self.declare_parameter("odom_topic", "/quadruped/odom")
        self.declare_parameter("terrain_topic", "/quadruped/gazebo/terrain_markers")
        self.declare_parameter("path_topic", "/quadruped/gazebo/path")
        self.declare_parameter("world_frame", "world")
        self.declare_parameter("base_frame", "base_footprint")
        self.declare_parameter("path_min_distance", 0.02)
        self.declare_parameter("max_path_points", 2000)

        terrain_qos = QoSProfile(depth=1)
        terrain_qos.durability = DurabilityPolicy.TRANSIENT_LOCAL
        terrain_qos.reliability = ReliabilityPolicy.RELIABLE
        self.terrain_pub = self.create_publisher(
            MarkerArray, str(self.get_parameter("terrain_topic").value), terrain_qos
        )
        self.path_pub = self.create_publisher(
            Path, str(self.get_parameter("path_topic").value), 10
        )
        self.tf_broadcaster = TransformBroadcaster(self)
        self.path = Path()
        self.terrain_markers = MarkerArray()

        self.create_subscription(
            Odometry,
            str(self.get_parameter("odom_topic").value),
            self._on_odometry,
            20,
        )
        self._publish_terrain()
        # Periodic refresh complements transient-local delivery for RViz / DDS
        # combinations that join after the first sample was written.
        self.create_timer(2.0, self._refresh_terrain)

    def _publish_terrain(self):
        world_file = str(self.get_parameter("world_file").value)
        if not world_file:
            self.get_logger().warning("world_file is empty; RViz terrain markers are disabled")
            return
        try:
            primitives = load_box_visuals(world_file)
        except (OSError, ValueError) as error:
            self.get_logger().error(f"failed to load RViz terrain from {world_file}: {error}")
            return

        frame = str(self.get_parameter("world_frame").value)
        stamp = self.get_clock().now().to_msg()
        markers = []
        models = {}
        for marker_id, primitive in enumerate(primitives):
            marker = Marker()
            marker.header.frame_id = frame
            marker.header.stamp = stamp
            marker.ns = "gazebo_terrain"
            marker.id = marker_id
            marker.type = Marker.CUBE
            marker.action = Marker.ADD
            marker.pose.position.x, marker.pose.position.y, marker.pose.position.z = primitive.position
            (
                marker.pose.orientation.x,
                marker.pose.orientation.y,
                marker.pose.orientation.z,
                marker.pose.orientation.w,
            ) = primitive.orientation
            marker.scale.x, marker.scale.y, marker.scale.z = primitive.size
            marker.color.r, marker.color.g, marker.color.b, marker.color.a = primitive.color
            markers.append(marker)
            models.setdefault(primitive.model_name, []).append(primitive)

        for label_id, (model_name, model_primitives) in enumerate(models.items(), start=len(markers)):
            anchor = model_primitives[0]
            marker = Marker()
            marker.header.frame_id = frame
            marker.header.stamp = stamp
            marker.ns = "gazebo_terrain_labels"
            marker.id = label_id
            marker.type = Marker.TEXT_VIEW_FACING
            marker.action = Marker.ADD
            marker.pose.position.x = anchor.position[0]
            marker.pose.position.y = anchor.position[1]
            marker.pose.position.z = max(
                primitive.position[2] + primitive.size[2] / 2.0
                for primitive in model_primitives
            ) + 0.18
            marker.pose.orientation.w = 1.0
            marker.scale.z = 0.16
            marker.color.r = marker.color.g = marker.color.b = 0.95
            marker.color.a = 0.9
            marker.text = model_name.replace("_", " ")
            markers.append(marker)

        self.terrain_markers = MarkerArray(markers=markers)
        self.terrain_pub.publish(self.terrain_markers)
        self.get_logger().info(
            f"published {len(primitives)} Gazebo terrain visuals in frame {frame}"
        )

    def _refresh_terrain(self):
        if not self.terrain_markers.markers:
            return
        stamp = self.get_clock().now().to_msg()
        for marker in self.terrain_markers.markers:
            marker.header.stamp = stamp
        self.terrain_pub.publish(self.terrain_markers)

    def _on_odometry(self, message: Odometry):
        parent_frame = message.header.frame_id or str(self.get_parameter("world_frame").value)
        child_frame = message.child_frame_id or str(self.get_parameter("base_frame").value)

        transform = TransformStamped()
        transform.header = message.header
        transform.header.frame_id = parent_frame
        transform.child_frame_id = child_frame
        transform.transform.translation.x = message.pose.pose.position.x
        transform.transform.translation.y = message.pose.pose.position.y
        transform.transform.translation.z = message.pose.pose.position.z
        transform.transform.rotation = message.pose.pose.orientation
        self.tf_broadcaster.sendTransform(transform)

        pose = PoseStamped()
        pose.header = message.header
        pose.header.frame_id = parent_frame
        pose.pose = message.pose.pose
        if self.path.header.frame_id != parent_frame:
            self.path = Path()
            self.path.header.frame_id = parent_frame

        minimum = float(self.get_parameter("path_min_distance").value)
        if not self.path.poses or self._distance(self.path.poses[-1], pose) >= minimum:
            self.path.poses.append(pose)
            maximum = max(1, int(self.get_parameter("max_path_points").value))
            if len(self.path.poses) > maximum:
                self.path.poses = self.path.poses[-maximum:]
        self.path.header.stamp = message.header.stamp
        self.path_pub.publish(self.path)

    @staticmethod
    def _distance(left: PoseStamped, right: PoseStamped) -> float:
        dx = left.pose.position.x - right.pose.position.x
        dy = left.pose.position.y - right.pose.position.y
        dz = left.pose.position.z - right.pose.position.z
        return math.sqrt(dx * dx + dy * dy + dz * dz)


def main(args=None):
    rclpy.init(args=args)
    node = GazeboVisualizationBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
