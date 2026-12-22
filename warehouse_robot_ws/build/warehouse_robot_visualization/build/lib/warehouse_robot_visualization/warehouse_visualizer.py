"""Publish a classroom-friendly RViz view of the headless simulator."""

import math

from geometry_msgs.msg import Point, PoseArray, TransformStamped
from nav_msgs.msg import OccupancyGrid, Odometry, Path
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool, String
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray
from warehouse_robot_interfaces.msg import FaultState

from warehouse_robot_visualization.warehouse_layout import (
    DEFAULT_MISSION,
    MAP_HEIGHT_METERS,
    MAP_ORIGIN_X,
    MAP_ORIGIN_Y,
    MAP_RESOLUTION,
    MAP_WIDTH_METERS,
    PRODUCT_BRAND,
    PRODUCT_NAME,
    SCENARIO_LABELS,
    SHELVES,
    STATIONS,
    build_occupancy_data,
    grid_size,
    scenario_obstacles,
)


def mission_waypoints_from_poses(poses):
    """Convert pickup, drop-off and charger poses to planar tuples."""
    if len(poses) != 3:
        return None
    return tuple(
        (
            float(pose.position.x),
            float(pose.position.y),
            2.0 * math.atan2(pose.orientation.z, pose.orientation.w),
        )
        for pose in poses
    )


class WarehouseVisualizer(Node):
    """Turn simulator data into a warehouse map, markers, path and TF."""

    def __init__(self):
        super().__init__('warehouse_visualizer')
        self.declare_parameter('path_max_points', 1500)
        self.declare_parameter('path_min_step', 0.02)
        self.declare_parameter('scenario_name', 'normal_operation')
        self.declare_parameter('publish_nav_map', True)

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.map_pub = self.create_publisher(
            OccupancyGrid, '/warehouse/map', latched_qos
        )
        self.nav_map_pub = self.create_publisher(
            OccupancyGrid, '/map', latched_qos
        )
        self.publish_nav_map = bool(
            self.get_parameter('publish_nav_map').value
        )
        self.marker_pub = self.create_publisher(
            MarkerArray, '/warehouse/markers', latched_qos
        )
        self.path_pub = self.create_publisher(Path, '/warehouse/path', 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)

        self.path = Path()
        self.path.header.frame_id = 'odom'
        self.last_pose = None
        self.robot_pose = (0.0, 0.0, 0.0)
        self.mission_state = 'IDLE'
        self.battery = 1.0
        self.estop = False
        self.bumper = False
        self.scenario_name = str(
            self.get_parameter('scenario_name').value
        )
        self.scenario_markers = MarkerArray()
        self.mission_waypoints = tuple(
            DEFAULT_MISSION[name]
            for name in ('pickup', 'dropoff', 'charger')
        )
        self.fault = FaultState(fault_type='none', value=0.0, active=False)

        self.create_subscription(Odometry, '/odom', self.on_odometry, 10)
        self.create_subscription(
            String, '/warehouse/mission_state', self.on_mission_state, 10
        )
        self.create_subscription(
            BatteryState, '/battery_state', self.on_battery, 10
        )
        self.create_subscription(Bool, '/emergency_stop', self.on_estop, 10)
        self.create_subscription(Bool, '/bumper', self.on_bumper, 10)
        self.create_subscription(
            FaultState, '/fault_injection/state', self.on_fault, latched_qos
        )
        self.create_subscription(
            String,
            '/simulation/scenario_state',
            self.on_scenario_state,
            latched_qos,
        )
        self.create_subscription(
            MarkerArray,
            '/simulation/scenario_markers',
            self.on_scenario_markers,
            10,
        )
        self.create_subscription(
            PoseArray,
            '/warehouse/mission_waypoints',
            self.on_mission_waypoints,
            latched_qos,
        )

        self._publish_static_transforms()
        self._publish_map()
        self.create_timer(0.25, self.publish_markers)
        self.get_logger().info(
            'Warehouse RViz data ready: /warehouse/map, markers and path'
        )

    def _publish_static_transforms(self):
        now = self.get_clock().now().to_msg()
        transforms = []
        for child, x, z in (
            ('laser', 0.22, 0.18),
            ('imu_link', 0.0, 0.12),
        ):
            transform = TransformStamped()
            transform.header.stamp = now
            transform.header.frame_id = 'base_link'
            transform.child_frame_id = child
            transform.transform.translation.x = x
            transform.transform.translation.z = z
            transform.transform.rotation.w = 1.0
            transforms.append(transform)
        self.static_tf_broadcaster.sendTransform(transforms)

    def _publish_map(self):
        width, height = grid_size()
        message = OccupancyGrid()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'map'
        message.info.resolution = MAP_RESOLUTION
        message.info.width = width
        message.info.height = height
        message.info.origin.position.x = MAP_ORIGIN_X
        message.info.origin.position.y = MAP_ORIGIN_Y
        message.info.origin.orientation.w = 1.0
        message.data = build_occupancy_data(
            scenario_name=self.scenario_name
        )
        self.map_pub.publish(message)
        if self.publish_nav_map:
            self.nav_map_pub.publish(message)

    def on_odometry(self, message):
        orientation = message.pose.pose.orientation
        yaw = 2.0 * math.atan2(orientation.z, orientation.w)
        x = message.pose.pose.position.x
        y = message.pose.pose.position.y
        self.robot_pose = (x, y, yaw)

        transform = TransformStamped()
        transform.header = message.header
        transform.header.frame_id = 'odom'
        transform.child_frame_id = 'base_link'
        transform.transform.translation.x = x
        transform.transform.translation.y = y
        transform.transform.rotation = orientation
        self.tf_broadcaster.sendTransform(transform)

        minimum_step = float(self.get_parameter('path_min_step').value)
        if self.last_pose is None or math.hypot(
            x - self.last_pose[0], y - self.last_pose[1]
        ) >= minimum_step:
            pose = message.pose
            stamped_pose = self._to_pose_stamped(message.header, pose.pose)
            self.path.poses.append(stamped_pose)
            maximum = int(self.get_parameter('path_max_points').value)
            if len(self.path.poses) > maximum:
                self.path.poses = self.path.poses[-maximum:]
            self.path.header.stamp = message.header.stamp
            self.path_pub.publish(self.path)
            self.last_pose = (x, y)

    @staticmethod
    def _to_pose_stamped(header, pose):
        from geometry_msgs.msg import PoseStamped

        stamped = PoseStamped()
        stamped.header = header
        stamped.header.frame_id = 'odom'
        stamped.pose = pose
        return stamped

    def on_mission_state(self, message):
        self.mission_state = message.data

    def on_battery(self, message):
        self.battery = float(message.percentage)

    def on_estop(self, message):
        self.estop = bool(message.data)

    def on_bumper(self, message):
        self.bumper = bool(message.data)

    def on_fault(self, message):
        self.fault = message

    def on_scenario_state(self, message):
        if message.data == self.scenario_name:
            return
        self.scenario_name = message.data
        self.path.poses.clear()
        self.last_pose = None
        self._publish_map()
        self.get_logger().info(
            f'Warehouse map updated for scenario {self.scenario_name}'
        )

    def on_scenario_markers(self, message):
        self.scenario_markers = message

    def on_mission_waypoints(self, message):
        waypoints = mission_waypoints_from_poses(message.poses)
        if waypoints is None:
            self.get_logger().warning(
                'Ignoring mission waypoint preview: expected exactly 3 poses'
            )
            return
        self.mission_waypoints = waypoints

    def publish_markers(self):
        markers = []
        markers.extend(self._warehouse_markers())
        markers.extend(self._station_markers())
        markers.extend(self._mission_waypoint_markers())
        markers.extend(self._scenario_static_markers())
        markers.extend(self._robot_markers())
        markers.append(self._status_marker())
        markers.append(self._fault_obstacle_marker())
        markers.extend(self.scenario_markers.markers)
        self.marker_pub.publish(MarkerArray(markers=markers))

    def _warehouse_markers(self):
        markers = []
        floor = self._marker('warehouse', 0, Marker.CUBE)
        floor.pose.position.x = MAP_ORIGIN_X + MAP_WIDTH_METERS / 2.0
        floor.pose.position.y = MAP_ORIGIN_Y + MAP_HEIGHT_METERS / 2.0
        floor.pose.position.z = -0.035
        floor.scale.x = MAP_WIDTH_METERS
        floor.scale.y = MAP_HEIGHT_METERS
        floor.scale.z = 0.05
        self._set_color(floor, 0.16, 0.19, 0.24, 1.0)
        markers.append(floor)

        wall_specs = (
            (
                MAP_ORIGIN_X,
                MAP_ORIGIN_Y + MAP_HEIGHT_METERS / 2.0,
                0.12,
                MAP_HEIGHT_METERS,
            ),
            (
                MAP_ORIGIN_X + MAP_WIDTH_METERS,
                MAP_ORIGIN_Y + MAP_HEIGHT_METERS / 2.0,
                0.12,
                MAP_HEIGHT_METERS,
            ),
            (
                MAP_ORIGIN_X + MAP_WIDTH_METERS / 2.0,
                MAP_ORIGIN_Y,
                MAP_WIDTH_METERS,
                0.12,
            ),
            (
                MAP_ORIGIN_X + MAP_WIDTH_METERS / 2.0,
                MAP_ORIGIN_Y + MAP_HEIGHT_METERS,
                MAP_WIDTH_METERS,
                0.12,
            ),
        )
        for index, (x, y, width, height) in enumerate(wall_specs):
            wall = self._marker('warehouse_walls', index, Marker.CUBE)
            wall.pose.position.x = x
            wall.pose.position.y = y
            wall.pose.position.z = 0.22
            wall.scale.x = width
            wall.scale.y = height
            wall.scale.z = 0.44
            self._set_color(wall, 0.42, 0.48, 0.56, 1.0)
            markers.append(wall)

        for index, shelf in enumerate(SHELVES):
            marker = self._marker('shelves', index, Marker.CUBE)
            marker.pose.position.x = shelf.x
            marker.pose.position.y = shelf.y
            marker.pose.position.z = 0.55
            marker.scale.x = shelf.width
            marker.scale.y = shelf.height
            marker.scale.z = 1.10
            self._set_color(marker, 0.22, 0.34, 0.48, 1.0)
            markers.append(marker)

            for level in range(3):
                beam = self._marker(
                    'rack_levels', index * 3 + level, Marker.CUBE
                )
                beam.pose.position.x = shelf.x
                beam.pose.position.y = shelf.y
                beam.pose.position.z = 0.18 + level * 0.36
                beam.scale.x = shelf.width + 0.08
                beam.scale.y = shelf.height + 0.08
                beam.scale.z = 0.05
                self._set_color(beam, 0.95, 0.55, 0.12, 1.0)
                markers.append(beam)

            label = self._marker(
                'rack_labels', index, Marker.TEXT_VIEW_FACING
            )
            label.pose.position.x = shelf.x
            label.pose.position.y = shelf.y
            label.pose.position.z = 1.35
            label.scale.z = 0.24
            label.text = f'R{index + 1:02d}'
            self._set_color(label, 0.95, 0.95, 1.0, 1.0)
            markers.append(label)

            for pallet_index, offset in enumerate((-0.95, 0.0, 0.95)):
                pallet = self._marker(
                    'rack_inventory', index * 3 + pallet_index, Marker.CUBE
                )
                pallet.pose.position.x = shelf.x + offset
                pallet.pose.position.y = shelf.y
                pallet.pose.position.z = 1.18
                pallet.scale.x = 0.55
                pallet.scale.y = 0.42
                pallet.scale.z = 0.26
                self._set_color(pallet, 0.68, 0.42, 0.18, 1.0)
                markers.append(pallet)

        lane_lines = self._marker('lane_markings', 0, Marker.LINE_LIST)
        lane_lines.scale.x = 0.045
        self._set_color(lane_lines, 0.96, 0.79, 0.16, 0.9)
        segments = (
            ((-5.4, -2.75), (5.4, -2.75)),
            ((-5.4, 2.75), (5.4, 2.75)),
            ((-0.58, -3.45), (-0.58, 3.45)),
            ((0.58, -3.45), (0.58, 3.45)),
            ((-5.35, -0.95), (-4.05, -0.95)),
            ((-5.35, 0.95), (-4.05, 0.95)),
            ((4.05, -0.95), (5.35, -0.95)),
            ((4.05, 0.95), (5.35, 0.95)),
        )
        for (start_x, start_y), (end_x, end_y) in segments:
            lane_lines.points.extend([
                Point(x=start_x, y=start_y, z=0.015),
                Point(x=end_x, y=end_y, z=0.015),
            ])
        markers.append(lane_lines)

        for index, x in enumerate((-3.6, -1.8, 1.8, 3.6)):
            arrow = self._marker('lane_arrows', index, Marker.ARROW)
            arrow.points = [
                Point(x=x - 0.32, y=-2.75, z=0.025),
                Point(x=x + 0.32, y=-2.75, z=0.025),
            ]
            arrow.scale.x = 0.07
            arrow.scale.y = 0.16
            arrow.scale.z = 0.12
            self._set_color(arrow, 0.96, 0.79, 0.16, 0.95)
            markers.append(arrow)

        for index, x in enumerate((-4.8, 4.8)):
            dock = self._marker('loading_docks', index, Marker.CUBE)
            dock.pose.position.x = x
            dock.pose.position.y = 3.86
            dock.pose.position.z = 0.45
            dock.scale.x = 1.2
            dock.scale.y = 0.20
            dock.scale.z = 0.90
            self._set_color(dock, 0.38, 0.44, 0.52, 1.0)
            markers.append(dock)
        return markers

    def _station_markers(self):
        colors = (
            (0.15, 0.75, 0.95),
            (0.98, 0.69, 0.20),
            (0.35, 0.85, 0.45),
            (0.74, 0.45, 0.95),
            (0.95, 0.40, 0.55),
        )
        markers = []
        for index, (label, (x, y)) in enumerate(STATIONS.items()):
            color = colors[index % len(colors)]
            zone = self._marker('stations', index, Marker.CYLINDER)
            zone.pose.position.x = x
            zone.pose.position.y = y
            zone.pose.position.z = 0.015
            zone.scale.x = 0.80
            zone.scale.y = 0.80
            zone.scale.z = 0.03
            self._set_color(zone, *color, 0.65)
            markers.append(zone)

            text = self._marker(
                'station_labels', index, Marker.TEXT_VIEW_FACING
            )
            text.pose.position.x = x
            text.pose.position.y = y
            text.pose.position.z = 0.62
            text.scale.z = 0.22
            text.text = label
            self._set_color(text, 0.95, 0.95, 0.95, 1.0)
            markers.append(text)
        return markers

    def _mission_waypoint_markers(self):
        definitions = (
            ('① 取货点 PICKUP', (0.13, 0.77, 0.37)),
            ('② 投递点 DROPOFF', (0.98, 0.45, 0.09)),
            ('③ 充电区 CHARGER', (0.22, 0.74, 0.97)),
        )
        markers = []
        for index, ((label, color), waypoint) in enumerate(
            zip(definitions, self.mission_waypoints)
        ):
            x, y, yaw = waypoint

            zone = self._marker(
                'mission_waypoint_zones', index, Marker.CYLINDER
            )
            zone.header.frame_id = 'map'
            zone.pose.position.x = x
            zone.pose.position.y = y
            zone.pose.position.z = 0.08
            zone.scale.x = 0.58
            zone.scale.y = 0.58
            zone.scale.z = 0.14
            self._set_color(zone, *color, 0.92)
            markers.append(zone)

            beacon = self._marker(
                'mission_waypoint_beacons', index, Marker.CYLINDER
            )
            beacon.header.frame_id = 'map'
            beacon.pose.position.x = x
            beacon.pose.position.y = y
            beacon.pose.position.z = 0.52
            beacon.scale.x = 0.08
            beacon.scale.y = 0.08
            beacon.scale.z = 0.88
            self._set_color(beacon, *color, 0.95)
            markers.append(beacon)

            direction = self._marker(
                'mission_waypoint_directions', index, Marker.ARROW
            )
            direction.header.frame_id = 'map'
            direction.points = [
                Point(x=x, y=y, z=0.18),
                Point(
                    x=x + 0.55 * math.cos(yaw),
                    y=y + 0.55 * math.sin(yaw),
                    z=0.18,
                ),
            ]
            direction.scale.x = 0.07
            direction.scale.y = 0.15
            direction.scale.z = 0.12
            self._set_color(direction, *color, 1.0)
            markers.append(direction)

            text = self._marker(
                'mission_waypoint_labels', index, Marker.TEXT_VIEW_FACING
            )
            text.header.frame_id = 'map'
            text.pose.position.x = x
            text.pose.position.y = y
            text.pose.position.z = 1.18
            text.scale.z = 0.28
            text.text = f'{label}\n({x:.2f}, {y:.2f})'
            self._set_color(text, *color, 1.0)
            markers.append(text)
        return markers

    def _scenario_static_markers(self):
        markers = []
        obstacles = scenario_obstacles(self.scenario_name)
        for index in range(3):
            marker = self._marker('scenario_static', index, Marker.CUBE)
            if index >= len(obstacles):
                marker.action = Marker.DELETE
                markers.append(marker)
                continue
            obstacle = obstacles[index]
            marker.pose.position.x = obstacle.x
            marker.pose.position.y = obstacle.y
            marker.scale.x = obstacle.width
            marker.scale.y = obstacle.height
            if self.scenario_name == 'station_occupied':
                marker.pose.position.z = 0.35
                marker.scale.z = 0.70
                self._set_color(marker, 0.58, 0.32, 0.12, 1.0)
            else:
                marker.pose.position.z = 0.50
                marker.scale.z = 1.00
                self._set_color(marker, 0.90, 0.12, 0.12, 1.0)
            markers.append(marker)

        label = self._marker(
            'scenario_static_label', 0, Marker.TEXT_VIEW_FACING
        )
        if not obstacles:
            label.action = Marker.DELETE
        else:
            label.pose.position.x = obstacles[0].x
            label.pose.position.y = obstacles[0].y
            label.pose.position.z = 1.35
            label.scale.z = 0.25
            label.text = SCENARIO_LABELS.get(
                self.scenario_name, self.scenario_name
            )
            self._set_color(label, 1.0, 0.35, 0.25, 1.0)
        markers.append(label)
        return markers

    def _robot_markers(self):
        x, y, yaw = self.robot_pose
        body = self._marker('robot', 0, Marker.CUBE)
        body.pose.position.x = x
        body.pose.position.y = y
        body.pose.position.z = 0.12
        body.pose.orientation.z = math.sin(yaw / 2.0)
        body.pose.orientation.w = math.cos(yaw / 2.0)
        body.scale.x = 0.42
        body.scale.y = 0.32
        body.scale.z = 0.22
        if self.estop or self.bumper:
            self._set_color(body, 0.95, 0.15, 0.12, 1.0)
        else:
            self._set_color(body, 0.12, 0.55, 0.95, 1.0)

        direction = self._marker('robot', 1, Marker.ARROW)
        direction.points = [
            Point(x=x, y=y, z=0.26),
            Point(
                x=x + 0.42 * math.cos(yaw),
                y=y + 0.42 * math.sin(yaw),
                z=0.26,
            ),
        ]
        direction.scale.x = 0.06
        direction.scale.y = 0.11
        direction.scale.z = 0.11
        self._set_color(direction, 0.95, 0.95, 0.95, 1.0)
        return [body, direction]

    def _status_marker(self):
        marker = self._marker('status', 0, Marker.TEXT_VIEW_FACING)
        marker.pose.position.x = 0.0
        marker.pose.position.y = 3.62
        marker.pose.position.z = 0.35
        marker.scale.z = 0.22
        fault_text = self.fault.fault_type if self.fault.active else '无'
        safety = '急停' if self.estop else ('碰撞' if self.bumper else '正常')
        marker.text = (
            f'{PRODUCT_BRAND}｜{PRODUCT_NAME}\n'
            '场景: '
            f'{SCENARIO_LABELS.get(self.scenario_name, self.scenario_name)}   '
            f'任务: {self.mission_state}   '
            f'电量: {self.battery * 100.0:.0f}%   '
            f'安全: {safety}   故障: {fault_text}'
        )
        self._set_color(marker, 0.93, 0.95, 1.0, 1.0)
        return marker

    def _fault_obstacle_marker(self):
        marker = self._marker('fault_obstacle', 0, Marker.CYLINDER)
        if not self.fault.active or self.fault.fault_type != 'front_obstacle':
            marker.action = Marker.DELETE
            return marker
        x, y, yaw = self.robot_pose
        distance = max(float(self.fault.value), 0.1)
        marker.pose.position.x = x + distance * math.cos(yaw)
        marker.pose.position.y = y + distance * math.sin(yaw)
        marker.pose.position.z = 0.45
        marker.scale.x = 0.35
        marker.scale.y = 0.35
        marker.scale.z = 0.9
        self._set_color(marker, 0.95, 0.2, 0.15, 0.9)
        return marker

    def _marker(self, namespace, marker_id, marker_type):
        marker = Marker()
        marker.header.frame_id = 'odom'
        marker.header.stamp = self.get_clock().now().to_msg()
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
    node = WarehouseVisualizer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        known_shutdown_error = (
            'Unable to convert call argument to Python object'
        )
        if known_shutdown_error not in str(error):
            raise
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
