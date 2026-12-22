"""Deterministic, headless smart mower simulator."""

import math

import rclpy
from geometry_msgs.msg import TransformStamped, Twist
from mower_interfaces.msg import (
    CoverageStatus,
    DynamicObstacleArray,
    HardwareStatus,
    LocalizationFaultStatus,
)
from mower_interfaces.srv import SetBattery, SetLocalizationFault
from nav_msgs.msg import OccupancyGrid, Odometry
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState, Imu, NavSatFix, NavSatStatus
from std_msgs.msg import Bool
from std_srvs.srv import SetBool, Trigger
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from mower_simulation.model import (
    CoverageGrid,
    DifferentialDriveModel,
    MowerState,
    energy_fraction,
)


class MowerSimulation(Node):
    """Simulate motion, battery use and the mowed-area union."""

    def __init__(self):
        super().__init__('mower_simulation')
        self.declare_parameter('update_rate_hz', 20.0)
        self.declare_parameter('publish_rate_hz', 10.0)
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('odom_frame_id', 'odom')
        self.declare_parameter('base_frame_id', 'base_link')
        self.declare_parameter('external_odometry', False)
        self.declare_parameter(
            'external_odometry_topic', '/gazebo/odom'
        )
        self.declare_parameter('initial_x', -3.5)
        self.declare_parameter('initial_y', -2.5)
        self.declare_parameter('initial_yaw', 0.0)
        self.declare_parameter('initial_battery', 1.0)
        self.declare_parameter('product_profile', 'generic')
        self.declare_parameter('model_name', 'Smart Mower Generic')
        self.declare_parameter('drive_type', 'differential')
        self.declare_parameter('localization_mode', 'odometry')
        self.declare_parameter('body_length', 0.58)
        self.declare_parameter('body_width', 0.50)
        self.declare_parameter('body_height', 0.22)
        self.declare_parameter('mass_kg', 14.0)
        self.declare_parameter('maximum_speed_mps', 0.60)
        self.declare_parameter('maximum_slope_degrees', 0.0)
        self.declare_parameter('battery_voltage', 20.0)
        self.declare_parameter('battery_capacity_ah', 5.0)
        self.declare_parameter('charger_current_a', 5.0)
        self.declare_parameter('energy_model_enabled', False)
        self.declare_parameter('idle_power_w', 8.0)
        self.declare_parameter('drive_power_w', 80.0)
        self.declare_parameter('blade_power_w', 120.0)
        self.declare_parameter('waterproof_rating', 'unrated')
        self.declare_parameter('all_wheel_drive', False)
        self.declare_parameter('rear_wheel_steering', False)
        self.declare_parameter('stereo_camera', False)
        self.declare_parameter('rtk_enabled', False)
        self.declare_parameter('lidar_enabled', True)
        self.declare_parameter('ultrasonic_enabled', True)
        self.declare_parameter('kinematic_approximation', False)
        self.declare_parameter('rtk_origin_latitude', 31.2304)
        self.declare_parameter('rtk_origin_longitude', 121.4737)
        self.declare_parameter('rtk_origin_altitude', 4.0)
        self.declare_parameter('min_x', -4.0)
        self.declare_parameter('min_y', -3.0)
        self.declare_parameter('max_x', 4.0)
        self.declare_parameter('max_y', 3.0)
        self.declare_parameter('coverage_resolution', 0.10)
        self.declare_parameter('cutting_width', 0.42)
        self.declare_parameter('safety_margin', 0.50)
        self.declare_parameter('idle_drain_per_sec', 0.00001)
        self.declare_parameter('drive_drain_per_meter', 0.0005)
        self.declare_parameter('blade_drain_per_sec', 0.00015)
        self.declare_parameter('dock_x', -3.5)
        self.declare_parameter('dock_y', -2.5)
        self.declare_parameter('dock_tolerance', 0.18)
        self.declare_parameter('charge_rate_per_sec', 0.05)
        self.declare_parameter('exclusion_xs', [1.2])
        self.declare_parameter('exclusion_ys', [0.8])
        self.declare_parameter('exclusion_radii', [0.65])
        self.declare_parameter('exclusion_clearance', 0.30)
        self.declare_parameter('robot_collision_radius', 0.25)

        self.update_rate = float(self.get_parameter('update_rate_hz').value)
        self.publish_rate = float(self.get_parameter('publish_rate_hz').value)
        if self.update_rate <= 0.0 or self.publish_rate <= 0.0:
            raise ValueError('simulation rates must be greater than zero')
        self.initial_state = MowerState(
            x=float(self.get_parameter('initial_x').value),
            y=float(self.get_parameter('initial_y').value),
            yaw=float(self.get_parameter('initial_yaw').value),
        )
        self.model = DifferentialDriveModel(self._copy_initial_state())
        self.external_odometry = bool(
            self.get_parameter('external_odometry').value
        )
        self.initial_battery = float(
            self.get_parameter('initial_battery').value
        )
        if not 0.0 <= self.initial_battery <= 1.0:
            raise ValueError('initial_battery must be in [0, 1]')
        self.battery = self.initial_battery
        self.energy_model_enabled = bool(
            self.get_parameter('energy_model_enabled').value
        )
        self.rtk_available = bool(self.get_parameter('rtk_enabled').value)
        self.current_power_w = 0.0
        self.command = Twist()
        self.blade_enabled = False
        self.cutting_pass_id = 0
        self.charging_requested = False
        self.charging = False
        self.out_of_bounds = False
        # Localization fault injection: the simulator keeps integrating the true
        # state while /odom (and odom -> base_link TF) reports a drifted estimate.
        self.loc_mode = 'none'
        self.loc_drift = (0.0, 0.0, 0.0)
        self.loc_offset = [0.0, 0.0, 0.0]
        self.loc_message = 'nominal odometry'
        self.dynamic_circles = ()
        self.contact = False
        self.contact_obstacle_id = ''
        exclusion_clearance = float(
            self.get_parameter('exclusion_clearance').value
        )
        exclusions = tuple(
            (x, y, radius + exclusion_clearance)
            for x, y, radius in self._exclusion_parameters()
        )
        self.grid = CoverageGrid(
            float(self.get_parameter('min_x').value),
            float(self.get_parameter('min_y').value),
            float(self.get_parameter('max_x').value),
            float(self.get_parameter('max_y').value),
            float(self.get_parameter('coverage_resolution').value),
            exclusions=exclusions,
            mowable_margin=float(
                self.get_parameter('safety_margin').value
            ),
        )
        self.tf_broadcaster = TransformBroadcaster(self)
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)
        self._publish_map_to_odom()

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.ground_truth_pub = self.create_publisher(
            Odometry, '/mower/ground_truth', 10
        )
        self.fault_pub = self.create_publisher(
            LocalizationFaultStatus,
            '/mower/localization_fault_status',
            latched_qos,
        )
        self.contact_pub = self.create_publisher(
            Bool, '/mower/contact', 10
        )
        self.imu_pub = self.create_publisher(Imu, '/imu/data', 10)
        self.battery_pub = self.create_publisher(
            BatteryState, '/battery_state', 10
        )
        self.rtk_pub = self.create_publisher(
            NavSatFix, '/mower/rtk/fix', 10
        )
        self.hardware_pub = self.create_publisher(
            HardwareStatus, '/mower/hardware_status', latched_qos
        )
        self.grid_pub = self.create_publisher(
            OccupancyGrid, '/mower/coverage_grid', latched_qos
        )
        self.coverage_pub = self.create_publisher(
            CoverageStatus, '/mower/coverage_status', 10
        )
        self.charging_pub = self.create_publisher(
            Bool, '/mower/charging', 10
        )
        self.out_of_bounds_pub = self.create_publisher(
            Bool, '/mower/out_of_bounds', 10
        )
        self.create_subscription(Twist, '/cmd_vel', self.on_velocity, 10)
        self.create_subscription(
            DynamicObstacleArray,
            '/mower/dynamic_obstacles',
            self.on_dynamic_obstacles,
            10,
        )
        if self.external_odometry:
            self.create_subscription(
                Odometry,
                str(self.get_parameter('external_odometry_topic').value),
                self.on_external_odometry,
                10,
            )
        self.create_subscription(
            Bool, '/mower/blade_enabled', self.on_blade_enabled, 10
        )
        self.create_subscription(
            Bool,
            '/mower/charging_command',
            self.on_charging_command,
            10,
        )
        self.create_service(
            Trigger, '/mower/reset_simulation', self.reset_simulation
        )
        self.create_service(
            SetBattery, '/mower/set_battery', self.set_battery
        )
        self.create_service(
            SetBool, '/mower/sensors/set_rtk', self.set_rtk
        )
        self.create_service(
            SetLocalizationFault,
            '/mower/faults/set_localization',
            self.set_localization_fault,
        )

        self.last_update = self.get_clock().now()
        self.create_timer(1.0 / self.update_rate, self.update)
        self.create_timer(1.0 / self.publish_rate, self.publish_state)
        motion_source = 'external odometry' if self.external_odometry else (
            'deterministic kinematics'
        )
        self.get_logger().info(
            f'Mower simulation support services ready ({motion_source})'
        )
        self._publish_hardware_status()
        self._publish_localization_fault()

    def on_dynamic_obstacles(self, message):
        self.dynamic_circles = tuple(
            (str(obstacle.obstacle_id), float(obstacle.x), float(obstacle.y),
             float(obstacle.radius))
            for obstacle in message.obstacles
            if obstacle.active
        )

    def _exclusion_parameters(self):
        xs = tuple(float(value) for value in self.get_parameter(
            'exclusion_xs'
        ).value)
        ys = tuple(float(value) for value in self.get_parameter(
            'exclusion_ys'
        ).value)
        radii = tuple(float(value) for value in self.get_parameter(
            'exclusion_radii'
        ).value)
        if not xs or len(xs) != len(ys) or len(xs) != len(radii):
            raise ValueError(
                'exclusion_xs, exclusion_ys and exclusion_radii must have '
                'the same non-zero length'
            )
        if any(radius <= 0.0 for radius in radii):
            raise ValueError('all exclusion radii must be positive')
        return tuple(zip(xs, ys, radii))

    def _copy_initial_state(self):
        return MowerState(
            x=self.initial_state.x,
            y=self.initial_state.y,
            yaw=self.initial_state.yaw,
        )

    def on_velocity(self, message):
        self.command = message

    def on_external_odometry(self, message):
        """Use Gazebo pose while retaining coverage and battery simulation."""
        orientation = message.pose.pose.orientation
        sin_yaw = 2.0 * (
            orientation.w * orientation.z
            + orientation.x * orientation.y
        )
        cos_yaw = 1.0 - 2.0 * (
            orientation.y * orientation.y
            + orientation.z * orientation.z
        )
        self.model.state = MowerState(
            x=float(message.pose.pose.position.x),
            y=float(message.pose.pose.position.y),
            yaw=math.atan2(sin_yaw, cos_yaw),
            linear_velocity=float(message.twist.twist.linear.x),
            angular_velocity=float(message.twist.twist.angular.z),
        )

    def on_blade_enabled(self, message):
        enabled = bool(message.data)
        if enabled and not self.blade_enabled:
            self.cutting_pass_id += 1
        self.blade_enabled = enabled

    def on_charging_command(self, message):
        self.charging_requested = bool(message.data)

    def update(self):
        now = self.get_clock().now()
        dt = max(0.0, (now - self.last_update).nanoseconds / 1.0e9)
        self.last_update = now
        if self.external_odometry:
            state = self.model.state
        else:
            maximum_speed = float(
                self.get_parameter('maximum_speed_mps').value
            )
            linear_command = max(
                -maximum_speed,
                min(maximum_speed, float(self.command.linear.x)),
            )
            state = self.model.step(
                linear_command,
                float(self.command.angular.z),
                dt,
            )
        dock_distance = math.hypot(
            state.x - float(self.get_parameter('dock_x').value),
            state.y - float(self.get_parameter('dock_y').value),
        )
        self.charging = (
            self.charging_requested
            and dock_distance
            <= float(self.get_parameter('dock_tolerance').value)
        )
        self.out_of_bounds = not (
            float(self.get_parameter('min_x').value) <= state.x
            <= float(self.get_parameter('max_x').value)
            and float(self.get_parameter('min_y').value) <= state.y
            <= float(self.get_parameter('max_y').value)
        )
        if self.loc_mode == 'drift':
            drift_x, drift_y, drift_yaw = self.loc_drift
            self.loc_offset[0] += drift_x * dt
            self.loc_offset[1] += drift_y * dt
            self.loc_offset[2] = math.atan2(
                math.sin(self.loc_offset[2] + drift_yaw * dt),
                math.cos(self.loc_offset[2] + drift_yaw * dt),
            )
        self._update_contact(state)
        if self.blade_enabled and not self.charging:
            self.grid.mark_disc(
                state.x,
                state.y,
                float(self.get_parameter('cutting_width').value) / 2.0,
                self.cutting_pass_id,
            )
        if self.charging:
            if self.energy_model_enabled:
                voltage = float(self.get_parameter('battery_voltage').value)
                capacity = float(
                    self.get_parameter('battery_capacity_ah').value
                )
                self.current_power_w = -voltage * float(
                    self.get_parameter('charger_current_a').value
                )
                charge_rate = energy_fraction(
                    -self.current_power_w, 1.0, voltage, capacity
                )
            else:
                self.current_power_w = 0.0
                charge_rate = float(
                    self.get_parameter('charge_rate_per_sec').value
                )
            self.battery = min(1.0, self.battery + charge_rate * dt)
            return
        if self.energy_model_enabled:
            voltage = float(self.get_parameter('battery_voltage').value)
            capacity = float(self.get_parameter('battery_capacity_ah').value)
            maximum_speed = max(
                0.01, float(self.get_parameter('maximum_speed_mps').value)
            )
            self.current_power_w = float(
                self.get_parameter('idle_power_w').value
            )
            self.current_power_w += float(
                self.get_parameter('drive_power_w').value
            ) * min(1.0, abs(state.linear_velocity) / maximum_speed)
            if self.blade_enabled:
                self.current_power_w += float(
                    self.get_parameter('blade_power_w').value
                )
            drain = energy_fraction(
                self.current_power_w, dt, voltage, capacity
            )
        else:
            self.current_power_w = 0.0
            drain = float(
                self.get_parameter('idle_drain_per_sec').value
            ) * dt
            drain += (
                float(self.get_parameter('drive_drain_per_meter').value)
                * abs(state.linear_velocity)
                * dt
            )
            if self.blade_enabled:
                drain += (
                    float(self.get_parameter('blade_drain_per_sec').value)
                    * dt
                )
        self.battery = max(0.0, self.battery - drain)

    def _update_contact(self, state):
        """Detect physical contact between the true body and active obstacles."""
        collision_radius = float(
            self.get_parameter('robot_collision_radius').value
        )
        touching = ''
        for obstacle_id, x, y, radius in self.dynamic_circles:
            if math.hypot(state.x - x, state.y - y) < radius + collision_radius:
                touching = obstacle_id
                break
        self.contact = bool(touching)
        self.contact_obstacle_id = touching

    def _estimated_pose(self, state):
        if self.loc_mode == 'none':
            return state.x, state.y, state.yaw
        offset_x, offset_y, offset_yaw = self.loc_offset
        return (
            state.x + offset_x,
            state.y + offset_y,
            math.atan2(
                math.sin(state.yaw + offset_yaw),
                math.cos(state.yaw + offset_yaw),
            ),
        )

    def publish_state(self):
        stamp = self.get_clock().now().to_msg()
        state = self.model.state
        est_x, est_y, est_yaw = self._estimated_pose(state)
        orientation_z = math.sin(est_yaw / 2.0)
        orientation_w = math.cos(est_yaw / 2.0)

        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id = str(
            self.get_parameter('odom_frame_id').value
        )
        odom.child_frame_id = str(
            self.get_parameter('base_frame_id').value
        )
        odom.pose.pose.position.x = est_x
        odom.pose.pose.position.y = est_y
        odom.pose.pose.orientation.z = orientation_z
        odom.pose.pose.orientation.w = orientation_w
        odom.twist.twist.linear.x = state.linear_velocity
        odom.twist.twist.angular.z = state.angular_velocity
        self.odom_pub.publish(odom)

        truth = Odometry()
        truth.header.stamp = stamp
        truth.header.frame_id = str(self.get_parameter('frame_id').value)
        truth.child_frame_id = str(
            self.get_parameter('base_frame_id').value
        )
        truth.pose.pose.position.x = state.x
        truth.pose.pose.position.y = state.y
        truth.pose.pose.orientation.z = math.sin(state.yaw / 2.0)
        truth.pose.pose.orientation.w = math.cos(state.yaw / 2.0)
        truth.twist.twist.linear.x = state.linear_velocity
        truth.twist.twist.angular.z = state.angular_velocity
        self.ground_truth_pub.publish(truth)
        self.contact_pub.publish(Bool(data=self.contact))
        self._publish_localization_fault()

        transform = TransformStamped()
        transform.header = odom.header
        transform.child_frame_id = odom.child_frame_id
        transform.transform.translation.x = state.x
        transform.transform.translation.y = state.y
        transform.transform.rotation = odom.pose.pose.orientation
        self.tf_broadcaster.sendTransform(transform)

        imu = Imu()
        imu.header = odom.header
        imu.header.frame_id = str(self.get_parameter('base_frame_id').value)
        imu.orientation.z = math.sin(state.yaw / 2.0)
        imu.orientation.w = math.cos(state.yaw / 2.0)
        imu.angular_velocity.z = state.angular_velocity
        self.imu_pub.publish(imu)

        battery = BatteryState()
        battery.header.stamp = stamp
        battery.percentage = self.battery
        battery.present = True
        battery.voltage = float(self.get_parameter('battery_voltage').value)
        battery.capacity = float(
            self.get_parameter('battery_capacity_ah').value
        )
        battery.design_capacity = battery.capacity
        battery.charge = battery.capacity * self.battery
        battery.current = (
            -self.current_power_w / battery.voltage
            if battery.voltage > 0.0 else float('nan')
        )
        if self.charging:
            battery.power_supply_status = (
                BatteryState.POWER_SUPPLY_STATUS_CHARGING
            )
        else:
            battery.power_supply_status = (
                BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
            )
        self.battery_pub.publish(battery)
        self._publish_rtk(stamp, state)
        self.charging_pub.publish(Bool(data=self.charging))
        self.out_of_bounds_pub.publish(Bool(data=self.out_of_bounds))

        coverage_grid = OccupancyGrid()
        coverage_grid.header.stamp = stamp
        coverage_grid.header.frame_id = str(
            self.get_parameter('frame_id').value
        )
        coverage_grid.info.resolution = self.grid.resolution
        coverage_grid.info.width = self.grid.width
        coverage_grid.info.height = self.grid.height
        coverage_grid.info.origin.position.x = self.grid.min_x
        coverage_grid.info.origin.position.y = self.grid.min_y
        coverage_grid.info.origin.orientation.w = 1.0
        coverage_grid.data = self.grid.data
        self.grid_pub.publish(coverage_grid)

        cell_area = self.grid.resolution ** 2
        coverage = CoverageStatus()
        coverage.stamp = stamp
        coverage.frame_id = coverage_grid.header.frame_id
        coverage.coverage_ratio = self.grid.coverage_ratio
        coverage.missed_ratio = 1.0 - self.grid.coverage_ratio
        coverage.repeated_coverage_ratio = (
            self.grid.repeated_coverage_ratio
        )
        coverage.total_mowable_area = self.grid.total_cells * cell_area
        coverage.covered_area = self.grid.covered_cells * cell_area
        coverage.total_mowable_cells = self.grid.total_cells
        coverage.covered_cells = self.grid.covered_cells
        coverage.repeated_cells = self.grid.repeated_cells
        coverage.excluded_cells = self.grid.excluded_cells
        self.coverage_pub.publish(coverage)

    def _publish_rtk(self, stamp, state):
        if not bool(self.get_parameter('rtk_enabled').value):
            return
        fix = NavSatFix()
        fix.header.stamp = stamp
        fix.header.frame_id = 'rtk_antenna_link'
        if self.rtk_available:
            origin_latitude = float(
                self.get_parameter('rtk_origin_latitude').value
            )
            origin_longitude = float(
                self.get_parameter('rtk_origin_longitude').value
            )
            latitude_scale = 111320.0
            longitude_scale = latitude_scale * max(
                0.01, math.cos(math.radians(origin_latitude))
            )
            fix.status.status = NavSatStatus.STATUS_GBAS_FIX
            fix.latitude = origin_latitude + state.y / latitude_scale
            fix.longitude = origin_longitude + state.x / longitude_scale
            fix.altitude = float(
                self.get_parameter('rtk_origin_altitude').value
            )
            fix.position_covariance = [
                0.0004, 0.0, 0.0,
                0.0, 0.0004, 0.0,
                0.0, 0.0, 0.0025,
            ]
            fix.position_covariance_type = (
                NavSatFix.COVARIANCE_TYPE_DIAGONAL_KNOWN
            )
        else:
            fix.status.status = NavSatStatus.STATUS_NO_FIX
            fix.latitude = float('nan')
            fix.longitude = float('nan')
            fix.altitude = float('nan')
        self.rtk_pub.publish(fix)

    def _publish_hardware_status(self):
        message = HardwareStatus()
        message.stamp = self.get_clock().now().to_msg()
        for field in (
            'product_profile', 'model_name', 'drive_type',
            'localization_mode', 'waterproof_rating',
        ):
            setattr(message, field, str(self.get_parameter(field).value))
        message.rtk_fix = (
            'FIXED' if self.rtk_available else 'NO_FIX'
        ) if bool(self.get_parameter('rtk_enabled').value) else 'DISABLED'
        for field, parameter in (
            ('body_length', 'body_length'),
            ('body_width', 'body_width'),
            ('body_height', 'body_height'),
            ('mass_kg', 'mass_kg'),
            ('cutting_width', 'cutting_width'),
            ('maximum_speed', 'maximum_speed_mps'),
            ('maximum_slope_degrees', 'maximum_slope_degrees'),
            ('battery_voltage', 'battery_voltage'),
            ('battery_capacity_ah', 'battery_capacity_ah'),
        ):
            setattr(message, field, float(self.get_parameter(parameter).value))
        message.battery_energy_wh = (
            message.battery_voltage * message.battery_capacity_ah
        )
        for field in (
            'all_wheel_drive', 'rear_wheel_steering', 'stereo_camera',
            'rtk_enabled', 'lidar_enabled', 'ultrasonic_enabled',
            'kinematic_approximation',
        ):
            setattr(message, field, bool(self.get_parameter(field).value))
        self.hardware_pub.publish(message)

    def _publish_map_to_odom(self):
        transform = TransformStamped()
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = str(
            self.get_parameter('frame_id').value
        )
        transform.child_frame_id = str(
            self.get_parameter('odom_frame_id').value
        )
        transform.transform.rotation.w = 1.0
        self.static_tf_broadcaster.sendTransform(transform)

    def reset_simulation(self, request, response):
        del request
        self.model = DifferentialDriveModel(self._copy_initial_state())
        self.battery = self.initial_battery
        self.command = Twist()
        self.blade_enabled = False
        self.cutting_pass_id = 0
        self.charging_requested = False
        self.charging = False
        self.out_of_bounds = False
        self.loc_mode = 'none'
        self.loc_drift = (0.0, 0.0, 0.0)
        self.loc_offset = [0.0, 0.0, 0.0]
        self.loc_message = 'nominal odometry'
        self.contact = False
        self.contact_obstacle_id = ''
        self.grid.reset()
        self.last_update = self.get_clock().now()
        self._publish_localization_fault()
        response.success = True
        response.message = 'simulation reset to configured initial state'
        return response

    def _publish_localization_fault(self):
        message = LocalizationFaultStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.mode = self.loc_mode
        message.drift_x = float(self.loc_drift[0])
        message.drift_y = float(self.loc_drift[1])
        message.drift_yaw = float(self.loc_drift[2])
        message.offset_x = float(self.loc_offset[0])
        message.offset_y = float(self.loc_offset[1])
        message.offset_yaw = float(self.loc_offset[2])
        message.message = self.loc_message
        self.fault_pub.publish(message)

    def set_localization_fault(self, request, response):
        mode = str(request.mode).strip().lower()
        if mode not in {'none', 'drift', 'jump'}:
            response.success = False
            response.message = (
                'supported localization modes: none, drift, jump'
            )
            response.active_mode = self.loc_mode
            return response
        if mode == 'none':
            self.loc_mode = 'none'
            self.loc_drift = (0.0, 0.0, 0.0)
            self.loc_offset = [0.0, 0.0, 0.0]
            self.loc_message = 'localization fault cleared'
        elif mode == 'drift':
            values = (
                float(request.drift_x),
                float(request.drift_y),
                float(request.drift_yaw),
            )
            if not all(math.isfinite(value) for value in values):
                response.success = False
                response.message = 'drift rates must be finite'
                response.active_mode = self.loc_mode
                return response
            self.loc_mode = 'drift'
            self.loc_drift = values
            self.loc_message = (
                f'localization drift injected '
                f'(vx={values[0]:.3f} m/s, vy={values[1]:.3f} m/s, '
                f'wz={values[2]:.3f} rad/s)'
            )
        else:
            values = (
                float(request.jump_x),
                float(request.jump_y),
                float(request.jump_yaw),
            )
            if not all(math.isfinite(value) for value in values):
                response.success = False
                response.message = 'jump offsets must be finite'
                response.active_mode = self.loc_mode
                return response
            self.loc_mode = 'jump'
            self.loc_drift = (0.0, 0.0, 0.0)
            self.loc_offset[0] += values[0]
            self.loc_offset[1] += values[1]
            self.loc_offset[2] = math.atan2(
                math.sin(self.loc_offset[2] + values[2]),
                math.cos(self.loc_offset[2] + values[2]),
            )
            self.loc_message = (
                f'localization jump injected '
                f'(dx={values[0]:.3f} m, dy={values[1]:.3f} m, '
                f'dyaw={values[2]:.3f} rad)'
            )
        self._publish_localization_fault()
        response.success = True
        response.message = self.loc_message
        response.active_mode = self.loc_mode
        return response

    def set_rtk(self, request, response):
        if not bool(self.get_parameter('rtk_enabled').value):
            response.success = False
            response.message = 'RTK is not installed in this profile'
            return response
        self.rtk_available = bool(request.data)
        self._publish_hardware_status()
        response.success = True
        response.message = (
            'RTK fixed solution restored'
            if self.rtk_available else 'RTK signal dropped'
        )
        return response

    def set_battery(self, request, response):
        percentage = float(request.percentage)
        if not math.isfinite(percentage) or not 0.0 <= percentage <= 1.0:
            response.success = False
            response.message = 'battery percentage must be in [0, 1]'
            return response
        self.battery = percentage
        response.success = True
        response.message = f'battery set to {percentage:.3f}'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = MowerSimulation()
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
