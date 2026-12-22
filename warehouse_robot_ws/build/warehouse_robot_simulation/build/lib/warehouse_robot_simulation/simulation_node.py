"""A deterministic, headless differential-drive simulator for course tests."""

import math

import rclpy
from geometry_msgs.msg import PointStamped, Twist
from nav_msgs.msg import OccupancyGrid, Odometry
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState, Imu, LaserScan
from std_msgs.msg import Bool, Int32, String
from std_srvs.srv import SetBool, Trigger
from visualization_msgs.msg import Marker, MarkerArray
from warehouse_robot_interfaces.msg import FaultState
from warehouse_robot_interfaces.srv import SetScenario

from warehouse_robot_simulation.geometry import (
    ray_circle_distance,
    ray_occupancy_distance,
)
from warehouse_robot_simulation.scenario import (
    SUPPORTED_SCENARIOS,
    create_scenario_actors,
)


class WarehouseSimulation(Node):
    """Simulate robot motion and the minimum sensor/safety interfaces."""

    def __init__(self):
        super().__init__('warehouse_simulation')
        self.declare_parameter('update_rate_hz', 20.0)
        self.declare_parameter('scan_rate_hz', 10.0)
        self.declare_parameter('battery_drain_per_sec', 0.0002)
        self.declare_parameter('initial_x', 0.0)
        self.declare_parameter('initial_y', 0.0)
        self.declare_parameter('initial_yaw', 0.0)
        self.declare_parameter('dynamic_obstacle_enabled', False)
        self.declare_parameter('scenario_name', 'normal_operation')
        self.declare_parameter('static_map_obstacles_enabled', True)
        self.declare_parameter('occupied_threshold', 50)
        self.declare_parameter('map_topic', '/map')
        self.declare_parameter('dynamic_actor_yield_margin', 0.15)

        self.update_rate_hz = float(
            self.get_parameter('update_rate_hz').value
        )
        self.scan_rate_hz = float(self.get_parameter('scan_rate_hz').value)
        if self.update_rate_hz <= 0.0 or self.scan_rate_hz <= 0.0:
            raise ValueError('simulation rates must be greater than zero')

        self.x = float(self.get_parameter('initial_x').value)
        self.y = float(self.get_parameter('initial_y').value)
        self.yaw = float(self.get_parameter('initial_yaw').value)
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0
        self.battery_percentage = 1.0
        self.manual_bumper = False
        self.bumper_pressed = False
        self.emergency_stop = False
        self.dynamic_obstacle_enabled = bool(
            self.get_parameter('dynamic_obstacle_enabled').value
        )
        self.scenario_name = str(
            self.get_parameter('scenario_name').value
        )
        if self.scenario_name not in SUPPORTED_SCENARIOS:
            raise ValueError(f'unsupported scenario: {self.scenario_name}')
        self.scenario_actors = create_scenario_actors(self.scenario_name)
        self.fault = FaultState(fault_type='none', value=0.0, active=False)
        self.drift_x = 0.0
        self.drift_y = 0.0
        self.drift_yaw = 0.0
        self.static_map = None
        self.collision_count = 0
        self.last_collision_active = False

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.ground_truth_pub = self.create_publisher(
            Odometry, '/warehouse/ground_truth', 10
        )
        self.imu_pub = self.create_publisher(Imu, '/imu/data', 10)
        self.scan_pub = self.create_publisher(LaserScan, '/scan', 10)
        self.battery_pub = self.create_publisher(
            BatteryState, '/battery_state', 10
        )
        self.bumper_pub = self.create_publisher(Bool, '/bumper', 10)
        self.estop_pub = self.create_publisher(
            Bool, '/emergency_stop', 10
        )
        self.dynamic_obstacle_pub = self.create_publisher(
            PointStamped, '/simulation/dynamic_obstacle', 10
        )
        self.dynamic_obstacle_enabled_pub = self.create_publisher(
            Bool, '/simulation/dynamic_obstacle_enabled', 10
        )
        self.scenario_state_pub = self.create_publisher(
            String, '/simulation/scenario_state', latched_qos
        )
        self.scenario_marker_pub = self.create_publisher(
            MarkerArray, '/simulation/scenario_markers', 10
        )
        self.collision_count_pub = self.create_publisher(
            Int32, '/simulation/collision_count', 10
        )
        self.cmd_sub = self.create_subscription(
            Twist, '/cmd_vel', self.on_velocity, 10
        )
        self.fault_sub = self.create_subscription(
            FaultState,
            '/fault_injection/state',
            self.on_fault,
            latched_qos,
        )
        self.map_sub = self.create_subscription(
            OccupancyGrid,
            str(self.get_parameter('map_topic').value),
            self.on_map,
            latched_qos,
        )
        self.estop_service = self.create_service(
            SetBool,
            '/simulation/set_emergency_stop',
            self.set_emergency_stop,
        )
        self.bumper_service = self.create_service(
            SetBool,
            '/simulation/set_bumper',
            self.set_bumper,
        )
        self.dynamic_obstacle_service = self.create_service(
            SetBool,
            '/simulation/set_dynamic_obstacle',
            self.set_dynamic_obstacle,
        )
        self.scenario_service = self.create_service(
            SetScenario,
            '/simulation/set_scenario',
            self.set_scenario,
        )
        self.reset_service = self.create_service(
            Trigger,
            '/simulation/reset',
            self.reset_simulation,
        )

        self.last_update = self.get_clock().now()
        self.update_timer = self.create_timer(
            1.0 / self.update_rate_hz, self.update
        )
        self.scan_timer = self.create_timer(
            1.0 / self.scan_rate_hz, self.publish_scan
        )
        self._publish_scenario_state()
        self.get_logger().info(
            'Headless warehouse simulation ready at '
            f'({self.x:.2f}, {self.y:.2f}, {self.yaw:.2f}); '
            f'scenario={self.scenario_name}'
        )

    def on_velocity(self, message):
        """Store the latest safe velocity command."""
        self.linear_velocity = float(message.linear.x)
        self.angular_velocity = float(message.angular.z)

    def on_fault(self, message):
        """Apply the currently active teaching fault."""
        self.fault = message
        if not message.active or message.fault_type != 'localization_drift':
            self.drift_x = 0.0
            self.drift_y = 0.0
            self.drift_yaw = 0.0
        state = 'active' if message.active else 'cleared'
        self.get_logger().warning(
            f'Fault {message.fault_type} {state}, value={message.value:.3f}'
        )

    def on_map(self, message):
        """Cache the latest warehouse map for synthetic static laser hits."""
        expected_size = int(message.info.width) * int(message.info.height)
        if message.info.resolution <= 0.0 or len(message.data) != expected_size:
            self.get_logger().error('Ignoring invalid occupancy grid')
            return
        self.static_map = message
        self.get_logger().info(
            'Static warehouse map connected to synthetic laser'
        )

    def set_emergency_stop(self, request, response):
        """Set or release the simulated physical emergency-stop input."""
        self.emergency_stop = bool(request.data)
        response.success = True
        response.message = (
            'emergency stop active'
            if self.emergency_stop
            else 'emergency stop input released'
        )
        return response

    def set_bumper(self, request, response):
        """Set or release the simulated bumper input."""
        self.manual_bumper = bool(request.data)
        self.bumper_pressed = self.manual_bumper
        response.success = True
        response.message = (
            'bumper pressed' if self.bumper_pressed else 'bumper released'
        )
        return response

    def set_dynamic_obstacle(self, request, response):
        """Enable, pause or replay the current scenario's dynamic actors."""
        self.dynamic_obstacle_enabled = bool(request.data)
        if self.dynamic_obstacle_enabled:
            for actor in self.scenario_actors:
                actor.reset()
        response.success = True
        if not self.scenario_actors:
            response.message = (
                f'scenario {self.scenario_name} has no dynamic actors'
            )
        elif self.dynamic_obstacle_enabled:
            response.message = 'dynamic scenario actors enabled and reset'
        else:
            response.message = 'dynamic scenario actors paused'
        return response

    def set_scenario(self, request, response):
        """Switch the deterministic warehouse traffic scenario."""
        scenario_name = request.scenario_name.strip()
        if scenario_name not in SUPPORTED_SCENARIOS:
            response.success = False
            response.active_scenario = self.scenario_name
            response.message = (
                f'unsupported scenario {scenario_name}; allowed: '
                + ', '.join(SUPPORTED_SCENARIOS)
            )
            return response
        self.scenario_name = scenario_name
        self.scenario_actors = create_scenario_actors(scenario_name)
        self.dynamic_obstacle_enabled = bool(self.scenario_actors)
        self._publish_scenario_state()
        response.success = True
        response.active_scenario = scenario_name
        response.message = f'scenario changed to {scenario_name}'
        self.get_logger().info(response.message)
        return response

    def reset_simulation(self, request, response):
        """Restore deterministic initial conditions between scenario runs."""
        del request
        self.x = float(self.get_parameter('initial_x').value)
        self.y = float(self.get_parameter('initial_y').value)
        self.yaw = float(self.get_parameter('initial_yaw').value)
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0
        self.battery_percentage = 1.0
        self.manual_bumper = False
        self.bumper_pressed = False
        self.emergency_stop = False
        self.collision_count = 0
        self.last_collision_active = False
        self.drift_x = 0.0
        self.drift_y = 0.0
        self.drift_yaw = 0.0
        for actor in self.scenario_actors:
            actor.reset()
        response.success = True
        response.message = 'simulation reset to deterministic initial state'
        return response

    def update(self):
        """Integrate motion and publish odometry, IMU and safety state."""
        now = self.get_clock().now()
        dt = (now - self.last_update).nanoseconds / 1_000_000_000
        self.last_update = now
        dt = min(max(dt, 0.0), 0.2)

        self._update_dynamic_obstacles(dt)
        dynamic_collision = self.dynamic_obstacle_enabled and any(
            math.hypot(self.x - actor.x, self.y - actor.y)
            <= actor.radius + 0.22
            for actor in self.scenario_actors
        )
        self.bumper_pressed = self.manual_bumper or dynamic_collision
        if self.bumper_pressed and not self.last_collision_active:
            self.collision_count += 1
        self.last_collision_active = self.bumper_pressed
        stopped = self.emergency_stop or self.bumper_pressed
        linear = 0.0 if stopped else self.linear_velocity
        angular = 0.0 if stopped else self.angular_velocity
        self.yaw = self._normalize_angle(self.yaw + angular * dt)
        self.x += linear * math.cos(self.yaw) * dt
        self.y += linear * math.sin(self.yaw) * dt

        drain = float(self.get_parameter('battery_drain_per_sec').value)
        self.battery_percentage = max(
            0.0, self.battery_percentage - max(drain, 0.0) * dt
        )

        odom_x = self.x
        odom_y = self.y
        odom_yaw = self.yaw
        if self._fault_active('odom_jump'):
            odom_x += self.fault.value
        elif self._fault_active('localization_drift'):
            rate = self.fault.value if self.fault.value > 0.0 else 0.08
            self.drift_x += rate * dt
            self.drift_y += rate * 0.65 * dt
            self.drift_yaw = self._normalize_angle(
                self.drift_yaw + rate * 0.15 * dt
            )
            odom_x += self.drift_x
            odom_y += self.drift_y
            odom_yaw = self._normalize_angle(self.yaw + self.drift_yaw)
        self._publish_odometry(now, odom_x, odom_y, odom_yaw, linear, angular)
        self._publish_ground_truth(now, linear, angular)
        self._publish_imu(now, angular)
        self._publish_status(now)

    def _update_dynamic_obstacles(self, dt):
        if not self.dynamic_obstacle_enabled:
            return
        clearance = 0.22 + float(
            self.get_parameter('dynamic_actor_yield_margin').value
        )
        for actor in self.scenario_actors:
            actor.update_avoiding(dt, self.x, self.y, clearance)

    def _publish_odometry(self, now, odom_x, odom_y, odom_yaw, linear, angular):
        message = Odometry()
        message.header.stamp = now.to_msg()
        message.header.frame_id = 'odom'
        message.child_frame_id = 'base_link'
        message.pose.pose.position.x = odom_x
        message.pose.pose.position.y = odom_y
        message.pose.pose.orientation.z = math.sin(odom_yaw / 2.0)
        message.pose.pose.orientation.w = math.cos(odom_yaw / 2.0)
        message.twist.twist.linear.x = linear
        message.twist.twist.angular.z = angular
        self.odom_pub.publish(message)

    def _publish_ground_truth(self, now, linear, angular):
        message = Odometry()
        message.header.stamp = now.to_msg()
        message.header.frame_id = 'map'
        message.child_frame_id = 'base_link'
        message.pose.pose.position.x = self.x
        message.pose.pose.position.y = self.y
        message.pose.pose.orientation.z = math.sin(self.yaw / 2.0)
        message.pose.pose.orientation.w = math.cos(self.yaw / 2.0)
        message.twist.twist.linear.x = linear
        message.twist.twist.angular.z = angular
        self.ground_truth_pub.publish(message)

    def _publish_imu(self, now, angular):
        message = Imu()
        message.header.stamp = now.to_msg()
        message.header.frame_id = 'imu_link'
        message.orientation.z = math.sin(self.yaw / 2.0)
        message.orientation.w = math.cos(self.yaw / 2.0)
        message.angular_velocity.z = angular
        if self._fault_active('imu_drift'):
            message.angular_velocity.z += self.fault.value
        self.imu_pub.publish(message)

    def _publish_status(self, now):
        battery = BatteryState()
        battery.header.stamp = now.to_msg()
        battery.percentage = self.battery_percentage
        if self._fault_active('battery_low'):
            battery.percentage = min(max(self.fault.value, 0.0), 1.0)
        self.battery_pub.publish(battery)
        self.bumper_pub.publish(Bool(data=self.bumper_pressed))
        self.estop_pub.publish(Bool(data=self.emergency_stop))
        actors_active = (
            self.dynamic_obstacle_enabled and bool(self.scenario_actors)
        )
        self.dynamic_obstacle_enabled_pub.publish(Bool(data=actors_active))
        self.collision_count_pub.publish(Int32(data=self.collision_count))
        obstacle = PointStamped()
        obstacle.header.stamp = now.to_msg()
        obstacle.header.frame_id = 'odom'
        if actors_active:
            obstacle.point.x = self.scenario_actors[0].x
            obstacle.point.y = self.scenario_actors[0].y
            obstacle.point.z = self.scenario_actors[0].radius
        self.dynamic_obstacle_pub.publish(obstacle)
        self.scenario_marker_pub.publish(self._scenario_marker_array(now))

    def publish_scan(self):
        """Publish a simple 360-degree scan unless dropout is active."""
        if self._fault_active('scan_dropout'):
            return
        message = LaserScan()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'laser'
        message.angle_min = -math.pi
        message.angle_max = math.pi
        message.angle_increment = math.pi / 180.0
        message.range_min = 0.05
        message.range_max = 10.0
        count = 361
        message.ranges = [message.range_max] * count
        if not self._fault_active('scan_blind_all'):
            if bool(self.get_parameter('static_map_obstacles_enabled').value):
                self._render_static_map_scan(message)
            if (
                self.dynamic_obstacle_enabled
                and self.scenario_actors
                and not self._fault_active('obstacle_blind')
            ):
                self._render_dynamic_obstacle_scan(message)
        if self._fault_active('front_obstacle'):
            distance = min(
                max(self.fault.value, message.range_min), message.range_max
            )
            center = count // 2
            for index in range(center - 5, center + 6):
                message.ranges[index] = distance
        if self._fault_active('phantom_obstacle'):
            raw_dist = self.fault.value if self.fault.value > 0.0 else 0.45
            distance = min(
                max(raw_dist, message.range_min), message.range_max
            )
            center = count // 2
            for index in range(center - 10, center + 11):
                message.ranges[index] = min(message.ranges[index], distance)
        self.scan_pub.publish(message)

    def _render_static_map_scan(self, message):
        """Project occupied warehouse map cells into the laser scan."""
        if self.static_map is None:
            return
        info = self.static_map.info
        laser_x = self.x + 0.22 * math.cos(self.yaw)
        laser_y = self.y + 0.22 * math.sin(self.yaw)
        threshold = int(self.get_parameter('occupied_threshold').value)
        for index in range(len(message.ranges)):
            angle = (
                self.yaw + message.angle_min + index * message.angle_increment
            )
            distance = ray_occupancy_distance(
                laser_x,
                laser_y,
                angle,
                info.origin.position.x,
                info.origin.position.y,
                info.resolution,
                int(info.width),
                int(info.height),
                self.static_map.data,
                message.range_min,
                message.range_max,
                threshold,
            )
            if distance is not None:
                message.ranges[index] = min(
                    message.ranges[index], float(distance)
                )

    def _render_dynamic_obstacle_scan(self, message):
        """Project all moving scenario actors into the laser scan."""
        laser_x = self.x + 0.22 * math.cos(self.yaw)
        laser_y = self.y + 0.22 * math.sin(self.yaw)
        for index in range(len(message.ranges)):
            angle = (
                self.yaw + message.angle_min + index * message.angle_increment
            )
            for actor in self.scenario_actors:
                distance = ray_circle_distance(
                    laser_x,
                    laser_y,
                    angle,
                    actor.x,
                    actor.y,
                    actor.radius,
                )
                if distance is None:
                    continue
                if message.range_min <= distance <= message.range_max:
                    message.ranges[index] = min(
                        message.ranges[index], float(distance)
                    )

    def _publish_scenario_state(self):
        self.scenario_state_pub.publish(String(data=self.scenario_name))

    def _scenario_marker_array(self, now):
        markers = []
        for marker_id in range(4):
            for namespace in ('scenario_actors', 'scenario_actor_labels'):
                marker = Marker()
                marker.header.stamp = now.to_msg()
                marker.header.frame_id = 'odom'
                marker.ns = namespace
                marker.id = marker_id
                marker.action = Marker.DELETE
                markers.append(marker)

        if not self.dynamic_obstacle_enabled:
            return MarkerArray(markers=markers)
        for marker_id, actor in enumerate(self.scenario_actors):
            marker = Marker()
            marker.header.stamp = now.to_msg()
            marker.header.frame_id = 'odom'
            marker.ns = 'scenario_actors'
            marker.id = marker_id
            marker.action = Marker.ADD
            marker.pose.position.x = actor.x
            marker.pose.position.y = actor.y
            marker.pose.orientation.z = math.sin(actor.yaw / 2.0)
            marker.pose.orientation.w = math.cos(actor.yaw / 2.0)
            if actor.kind == 'forklift':
                marker.type = Marker.CUBE
                marker.pose.position.z = 0.35
                marker.scale.x = 1.05
                marker.scale.y = 0.70
                marker.scale.z = 0.70
                self._set_marker_color(marker, 0.98, 0.65, 0.08, 1.0)
            else:
                marker.type = Marker.CYLINDER
                marker.pose.position.z = 0.85
                marker.scale.x = actor.radius * 2.0
                marker.scale.y = actor.radius * 2.0
                marker.scale.z = 1.70
                self._set_marker_color(marker, 0.95, 0.25, 0.18, 1.0)
            markers.append(marker)

            label = Marker()
            label.header = marker.header
            label.ns = 'scenario_actor_labels'
            label.id = marker_id
            label.type = Marker.TEXT_VIEW_FACING
            label.action = Marker.ADD
            label.pose.position.x = actor.x
            label.pose.position.y = actor.y
            label.pose.position.z = 1.9
            label.pose.orientation.w = 1.0
            label.scale.z = 0.25
            label.text = actor.name
            self._set_marker_color(label, 1.0, 1.0, 1.0, 1.0)
            markers.append(label)
        return MarkerArray(markers=markers)

    @staticmethod
    def _set_marker_color(marker, red, green, blue, alpha):
        marker.color.r = red
        marker.color.g = green
        marker.color.b = blue
        marker.color.a = alpha

    def _fault_active(self, fault_type):
        return self.fault.active and self.fault.fault_type == fault_type

    @staticmethod
    def _normalize_angle(angle):
        return math.atan2(math.sin(angle), math.cos(angle))


def main(args=None):
    rclpy.init(args=args)
    node = WarehouseSimulation()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        if 'Unable to convert call argument to Python object' not in str(error):
            raise
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
