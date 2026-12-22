"""Publish a classroom-friendly RViz2 view of the mower SIL."""

import math

from geometry_msgs.msg import (
    Point,
    PointStamped,
    PoseStamped,
)
from mower_interfaces.msg import (
    CoverageStatus,
    DynamicObstacleArray,
    MissionStatus,
    NavigationStatus,
    ProximityStatus,
    SafetyStatus,
)
from nav_msgs.msg import OccupancyGrid, Odometry, Path
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool
from visualization_msgs.msg import Marker, MarkerArray

from mower_visualization.layout import (
    LawnBounds,
    circle_exclusions,
    covered_cell_centers,
)


class MowerVisualization(Node):
    """Publish lawn, mower, trail, status and TF data for RViz2."""

    def __init__(self):
        super().__init__('mower_visualization')
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('odom_frame_id', 'odom')
        self.declare_parameter('base_frame_id', 'base_link')
        self.declare_parameter('path_max_points', 2500)
        self.declare_parameter('path_min_step', 0.02)
        self.declare_parameter('min_x', -4.0)
        self.declare_parameter('min_y', -3.0)
        self.declare_parameter('max_x', 4.0)
        self.declare_parameter('max_y', 3.0)
        self.declare_parameter('cutting_width', 0.42)
        self.declare_parameter('dock_x', -3.5)
        self.declare_parameter('dock_y', -2.5)
        self.declare_parameter('dock_yaw', 0.0)
        self.declare_parameter('exclusion_xs', [1.2])
        self.declare_parameter('exclusion_ys', [0.8])
        self.declare_parameter('exclusion_radii', [0.65])
        self.declare_parameter('exclusion_clearance', 0.30)

        self.frame_id = str(self.get_parameter('frame_id').value)
        self.odom_frame_id = str(
            self.get_parameter('odom_frame_id').value
        )
        self.base_frame_id = str(
            self.get_parameter('base_frame_id').value
        )
        self.bounds = LawnBounds(
            float(self.get_parameter('min_x').value),
            float(self.get_parameter('min_y').value),
            float(self.get_parameter('max_x').value),
            float(self.get_parameter('max_y').value),
        )
        self.exclusions = circle_exclusions(
            self.get_parameter('exclusion_xs').value,
            self.get_parameter('exclusion_ys').value,
            self.get_parameter('exclusion_radii').value,
        )
        self.battery = 1.0
        self.coverage_ratio = 0.0
        self.blade_enabled = False
        self.safe = False
        self.stop_reason = 'waiting_for_status'
        self.mission_state = 'IDLE'
        self.current_goal = None
        self.dynamic_obstacles = ()
        self.dynamic_marker_count = 0
        self.navigation = NavigationStatus()
        self.navigation.state = 'IDLE'
        self.navigation.backend = 'deterministic'
        self.proximity = ProximityStatus()
        self.proximity.front_distance = math.inf
        self.proximity.rear_distance = math.inf
        self.proximity.left_distance = math.inf
        self.proximity.right_distance = math.inf
        self.proximity.state = 'STALE'
        self.covered_points = ()
        self.coverage_resolution = 0.1
        self.last_pose = None
        self.traveled_path = Path()
        self.traveled_path.header.frame_id = self.odom_frame_id

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.marker_pub = self.create_publisher(
            MarkerArray, '/mower/markers', latched_qos
        )
        self.path_pub = self.create_publisher(
            Path, '/mower/traveled_path', latched_qos
        )
        self.create_subscription(Odometry, '/odom', self.on_odometry, 10)
        self.create_subscription(
            BatteryState, '/battery_state', self.on_battery, 10
        )
        self.create_subscription(
            Bool, '/mower/blade_enabled', self.on_blade, 10
        )
        self.create_subscription(
            CoverageStatus,
            '/mower/coverage_status',
            self.on_coverage,
            10,
        )
        self.create_subscription(
            OccupancyGrid,
            '/mower/coverage_grid',
            self.on_coverage_grid,
            latched_qos,
        )
        self.create_subscription(
            SafetyStatus, '/mower/safety_status', self.on_safety, 10
        )
        self.create_subscription(
            MissionStatus,
            '/mower/mission_status',
            self.on_mission_status,
            latched_qos,
        )
        self.create_subscription(
            PointStamped,
            '/mower/current_goal',
            self.on_current_goal,
            10,
        )
        self.create_subscription(
            ProximityStatus,
            '/mower/proximity_status',
            self.on_proximity,
            10,
        )
        self.create_subscription(
            DynamicObstacleArray,
            '/mower/dynamic_obstacles',
            self.on_dynamic_obstacles,
            latched_qos,
        )
        self.create_subscription(
            NavigationStatus,
            '/mower/navigation_status',
            self.on_navigation,
            latched_qos,
        )
        self.create_timer(0.25, self.publish_markers)
        self.get_logger().info(
            'Mower RViz2 data ready: markers, coverage plan and trail'
        )

    def on_odometry(self, message):
        x = message.pose.pose.position.x
        y = message.pose.pose.position.y
        minimum_step = float(self.get_parameter('path_min_step').value)
        if self.last_pose is not None and math.hypot(
            x - self.last_pose[0], y - self.last_pose[1]
        ) < minimum_step:
            return
        stamped_pose = PoseStamped()
        stamped_pose.header = message.header
        stamped_pose.header.frame_id = self.odom_frame_id
        stamped_pose.pose = message.pose.pose
        self.traveled_path.poses.append(stamped_pose)
        maximum = int(self.get_parameter('path_max_points').value)
        if len(self.traveled_path.poses) > maximum:
            self.traveled_path.poses = self.traveled_path.poses[-maximum:]
        self.traveled_path.header.stamp = message.header.stamp
        self.path_pub.publish(self.traveled_path)
        self.last_pose = (x, y)

    def on_battery(self, message):
        self.battery = float(message.percentage)

    def on_blade(self, message):
        self.blade_enabled = bool(message.data)

    def on_coverage(self, message):
        previous = self.coverage_ratio
        self.coverage_ratio = float(message.coverage_ratio)
        if previous > 0.0 and self.coverage_ratio == 0.0:
            self.traveled_path.poses.clear()
            self.last_pose = None

    def on_coverage_grid(self, message):
        self.coverage_resolution = float(message.info.resolution)
        self.covered_points = covered_cell_centers(
            message.data,
            int(message.info.width),
            int(message.info.height),
            self.coverage_resolution,
            float(message.info.origin.position.x),
            float(message.info.origin.position.y),
        )

    def on_safety(self, message):
        self.safe = bool(message.safe)
        self.stop_reason = str(message.stop_reason)

    def on_mission_status(self, message):
        self.mission_state = str(message.state)

    def on_current_goal(self, message):
        self.current_goal = (float(message.point.x), float(message.point.y))

    def on_proximity(self, message):
        self.proximity = message

    def on_dynamic_obstacles(self, message):
        self.dynamic_obstacles = tuple(
            obstacle for obstacle in message.obstacles if obstacle.active
        )

    def on_navigation(self, message):
        self.navigation = message

    def publish_markers(self):
        markers = []
        markers.extend(self._lawn_markers())
        markers.extend(self._dock_markers())
        markers.extend(self._robot_overlay_markers())
        markers.extend(self._ultrasonic_markers())
        markers.extend(self._dynamic_obstacle_markers())
        markers.append(self._current_goal_marker())
        markers.append(self._status_marker())
        self.marker_pub.publish(MarkerArray(markers=markers))

    def _lawn_markers(self):
        center_x, center_y = self.bounds.center
        floor = self._marker('lawn', 0, Marker.CUBE, self.frame_id)
        floor.pose.position.x = center_x
        floor.pose.position.y = center_y
        floor.pose.position.z = -0.045
        floor.scale.x = self.bounds.width
        floor.scale.y = self.bounds.height
        floor.scale.z = 0.05
        self._set_color(floor, 0.08, 0.38, 0.16, 1.0)

        boundary = self._marker(
            'lawn_boundary', 0, Marker.LINE_STRIP, self.frame_id
        )
        boundary.scale.x = 0.06
        self._set_color(boundary, 0.85, 0.95, 0.35, 1.0)
        for x, y in self.bounds.outline():
            boundary.points.append(Point(x=x, y=y, z=0.02))

        exclusion_markers = []
        clearance = float(
            self.get_parameter('exclusion_clearance').value
        )
        for index, (x, y, radius) in enumerate(self.exclusions):
            exclusion = self._marker(
                'exclusion_zone', index, Marker.CYLINDER, self.frame_id
            )
            exclusion.pose.position.x = x
            exclusion.pose.position.y = y
            exclusion.pose.position.z = 0.025
            exclusion.scale.x = 2.0 * radius
            exclusion.scale.y = 2.0 * radius
            exclusion.scale.z = 0.05
            self._set_color(exclusion, 0.62, 0.18, 0.20, 0.92)

            safety_zone = self._marker(
                'exclusion_safety', index, Marker.CYLINDER, self.frame_id
            )
            safety_zone.pose.position.x = x
            safety_zone.pose.position.y = y
            safety_zone.pose.position.z = 0.008
            safety_zone.scale.x = 2.0 * (radius + clearance)
            safety_zone.scale.y = 2.0 * (radius + clearance)
            safety_zone.scale.z = 0.012
            self._set_color(safety_zone, 1.0, 0.48, 0.12, 0.20)

            exclusion_label = self._marker(
                'exclusion_labels',
                index,
                Marker.TEXT_VIEW_FACING,
                self.frame_id,
            )
            exclusion_label.pose.position.x = x
            exclusion_label.pose.position.y = y
            exclusion_label.pose.position.z = 0.35
            exclusion_label.scale.z = 0.22
            exclusion_label.text = f'花坛禁入区 {index + 1}'
            self._set_color(exclusion_label, 1.0, 0.85, 0.82, 1.0)
            exclusion_markers.extend(
                (safety_zone, exclusion, exclusion_label)
            )

        mowed = self._marker(
            'mowed_cells', 0, Marker.CUBE_LIST, self.frame_id
        )
        mowed.scale.x = self.coverage_resolution
        mowed.scale.y = self.coverage_resolution
        mowed.scale.z = 0.018
        self._set_color(mowed, 0.52, 0.88, 0.32, 0.92)
        for x, y in self.covered_points:
            mowed.points.append(Point(x=x, y=y, z=0.012))
        return [floor, boundary, *exclusion_markers, mowed]

    def _dock_markers(self):
        dock_x = float(self.get_parameter('dock_x').value)
        dock_y = float(self.get_parameter('dock_y').value)
        dock_yaw = float(self.get_parameter('dock_yaw').value)
        dock = self._marker('charging_dock', 0, Marker.CUBE, self.frame_id)
        dock.pose.position.x = dock_x
        dock.pose.position.y = dock_y
        dock.pose.position.z = 0.06
        dock.pose.orientation.z = math.sin(dock_yaw / 2.0)
        dock.pose.orientation.w = math.cos(dock_yaw / 2.0)
        dock.scale.x = 0.52
        dock.scale.y = 0.72
        dock.scale.z = 0.12
        self._set_color(dock, 0.12, 0.48, 0.88, 1.0)

        label = self._marker(
            'labels', 1, Marker.TEXT_VIEW_FACING, self.frame_id
        )
        label.pose.position.x = dock_x
        label.pose.position.y = dock_y
        label.pose.position.z = 0.48
        label.scale.z = 0.22
        label.text = '充电桩'
        self._set_color(label, 0.72, 0.88, 1.0, 1.0)
        return [dock, label]

    def _robot_overlay_markers(self):
        nose = self._marker('mower', 1, Marker.ARROW, self.base_frame_id)
        nose.pose.position.x = 0.18
        nose.pose.position.z = 0.24
        nose.scale.x = 0.26
        nose.scale.y = 0.09
        nose.scale.z = 0.09
        self._set_color(nose, 0.98, 0.90, 0.35, 1.0)

        halo = self._marker('safety', 0, Marker.CYLINDER, self.base_frame_id)
        halo.pose.position.z = 0.015
        halo.scale.x = 0.78
        halo.scale.y = 0.78
        halo.scale.z = 0.015
        if self.safe:
            self._set_color(halo, 0.15, 0.95, 0.45, 0.20)
        else:
            self._set_color(halo, 1.0, 0.18, 0.16, 0.38)
        return [nose, halo]

    def _ultrasonic_markers(self):
        values = (
            ('front', float(self.proximity.front_distance), 0.0),
            ('left', float(self.proximity.left_distance), math.pi / 2.0),
            ('right', float(self.proximity.right_distance), -math.pi / 2.0),
            ('rear', float(self.proximity.rear_distance), math.pi),
        )
        markers = []
        for index, (name, distance, yaw) in enumerate(values):
            marker = self._marker(
                'ultrasonic_ranges',
                index,
                Marker.ARROW,
                self.base_frame_id,
            )
            length = min(2.0, distance) if math.isfinite(distance) else 2.0
            marker.pose.orientation.z = math.sin(yaw / 2.0)
            marker.pose.orientation.w = math.cos(yaw / 2.0)
            marker.pose.position.z = 0.18
            marker.scale.x = max(0.03, length)
            marker.scale.y = 0.06
            marker.scale.z = 0.06
            if distance <= 0.18:
                self._set_color(marker, 1.0, 0.12, 0.10, 0.86)
            elif distance <= 0.40:
                self._set_color(marker, 1.0, 0.68, 0.10, 0.72)
            else:
                self._set_color(marker, 0.16, 0.90, 0.48, 0.48)
            marker.text = name
            markers.append(marker)
        return markers

    def _dynamic_obstacle_markers(self):
        markers = []
        for index, obstacle in enumerate(self.dynamic_obstacles):
            body = self._marker(
                'dynamic_obstacles', index, Marker.CYLINDER, self.frame_id
            )
            body.pose.position.x = float(obstacle.x)
            body.pose.position.y = float(obstacle.y)
            body.pose.position.z = 0.22
            diameter = 2.0 * float(obstacle.radius)
            body.scale.x = diameter
            body.scale.y = diameter
            body.scale.z = 0.44
            self._set_color(body, 0.95, 0.42, 0.12, 0.88)

            label = self._marker(
                'dynamic_obstacle_labels',
                index,
                Marker.TEXT_VIEW_FACING,
                self.frame_id,
            )
            label.pose.position.x = float(obstacle.x)
            label.pose.position.y = float(obstacle.y)
            label.pose.position.z = 0.58
            label.scale.z = 0.18
            label.text = obstacle.obstacle_id
            self._set_color(label, 1.0, 0.86, 0.68, 1.0)

            speed = math.hypot(
                float(obstacle.velocity_x),
                float(obstacle.velocity_y),
            )
            velocity = self._marker(
                'dynamic_obstacle_velocity',
                index,
                Marker.ARROW,
                self.frame_id,
            )
            velocity.pose.position.x = float(obstacle.x)
            velocity.pose.position.y = float(obstacle.y)
            velocity.pose.position.z = 0.48
            yaw = math.atan2(
                float(obstacle.velocity_y),
                float(obstacle.velocity_x),
            )
            velocity.pose.orientation.z = math.sin(yaw / 2.0)
            velocity.pose.orientation.w = math.cos(yaw / 2.0)
            velocity.scale.x = max(0.12, speed)
            velocity.scale.y = 0.06
            velocity.scale.z = 0.06
            self._set_color(velocity, 1.0, 0.85, 0.18, 0.95)
            markers.extend((body, label, velocity))
        for index in range(
            len(self.dynamic_obstacles), self.dynamic_marker_count
        ):
            for namespace in (
                'dynamic_obstacles',
                'dynamic_obstacle_labels',
                'dynamic_obstacle_velocity',
            ):
                marker = self._marker(
                    namespace, index, Marker.CYLINDER, self.frame_id
                )
                marker.action = Marker.DELETE
                markers.append(marker)
        self.dynamic_marker_count = len(self.dynamic_obstacles)
        return markers

    def _status_marker(self):
        marker = self._marker(
            'status', 0, Marker.TEXT_VIEW_FACING, self.base_frame_id
        )
        marker.pose.position.z = 0.82
        marker.scale.z = 0.20
        blade_text = 'ON' if self.blade_enabled else 'OFF'
        safety_text = 'SAFE' if self.safe else (
            self.stop_reason or 'STOPPED'
        )
        marker.text = (
            f'{self.mission_state}  覆盖 {self.coverage_ratio * 100.0:.1f}%  '
            f'电量 {self.battery * 100.0:.1f}%\n'
            f'刀盘 {blade_text}  安全 {safety_text}\n'
            f'近障 {self.proximity.state}  '
            f'前向 {self.proximity.front_distance:.2f} m\n'
            f'导航 {self.navigation.state} / '
            f'{self.navigation.backend}  '
            f'重规划 {self.navigation.replan_count}'
        )
        if self.safe:
            self._set_color(marker, 0.86, 1.0, 0.90, 1.0)
        else:
            self._set_color(marker, 1.0, 0.72, 0.68, 1.0)
        return marker

    def _current_goal_marker(self):
        marker = self._marker(
            'current_goal', 0, Marker.SPHERE, self.frame_id
        )
        if self.current_goal is None:
            marker.action = Marker.DELETE
            return marker
        marker.pose.position.x = self.current_goal[0]
        marker.pose.position.y = self.current_goal[1]
        marker.pose.position.z = 0.18
        marker.scale.x = 0.22
        marker.scale.y = 0.22
        marker.scale.z = 0.22
        self._set_color(marker, 1.0, 0.95, 0.15, 1.0)
        return marker

    def _marker(self, namespace, marker_id, marker_type, frame_id):
        marker = Marker()
        # These are live overlays rather than time-synchronized sensor data.
        # A zero stamp asks RViz to use the latest available transform and
        # avoids future-extrapolation errors between the marker and TF timers.
        marker.header.frame_id = frame_id
        marker.frame_locked = frame_id != self.frame_id
        marker.ns = namespace
        marker.id = marker_id
        marker.type = marker_type
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        return marker

    @staticmethod
    def _set_color(marker, red, green, blue, alpha):
        marker.color.r = red
        marker.color.g = green
        marker.color.b = blue
        marker.color.a = alpha


def main(args=None):
    rclpy.init(args=args)
    node = MowerVisualization()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
