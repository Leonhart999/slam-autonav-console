"""Publish deterministic camera, lidar and ultrasonic SIL data."""

import math

from nav_msgs.msg import Odometry
from mower_interfaces.msg import (
    DynamicObstacleArray,
    PerceptionFaultStatus,
)
from mower_interfaces.srv import SetPerceptionFault
import rclpy
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    QoSProfile,
    ReliabilityPolicy,
    qos_profile_sensor_data,
)
from sensor_msgs.msg import CameraInfo, Image, LaserScan, Range
from std_srvs.srv import SetBool

from .geometry import Bounds, Circle, cone_distance, scan_ranges


SONARS = {
    'front': ('ultrasonic_front_link', 0.0),
    'left': ('ultrasonic_left_link', math.pi / 2.0),
    'right': ('ultrasonic_right_link', -math.pi / 2.0),
    'rear': ('ultrasonic_rear_link', math.pi),
}


class MowerSensorNode(Node):
    """Generate repeatable sensor messages from configured world geometry."""

    def __init__(self):
        super().__init__('mower_sensors')
        self._declare_parameters()
        self.pose = None
        self.truth_pose = None
        self.perception_mode = 'none'
        self.phantom = None
        self.perception_message = 'nominal obstacle perception'
        self.bounds = Bounds(
            float(self.get_parameter('min_x').value),
            float(self.get_parameter('min_y').value),
            float(self.get_parameter('max_x').value),
            float(self.get_parameter('max_y').value),
        )
        self.static_circles = self._circles(
            'exclusion_xs', 'exclusion_ys', 'exclusion_radii'
        )
        self.obstacle = Circle(
            float(self.get_parameter('obstacle_x').value),
            float(self.get_parameter('obstacle_y').value),
            float(self.get_parameter('obstacle_radius').value),
        )
        self.obstacle_enabled = bool(
            self.get_parameter('obstacle_enabled').value
        )
        self.dynamic_circles = ()
        self.lidar_enabled = bool(
            self.get_parameter('lidar_enabled').value
        )
        self.ultrasonic_enabled = bool(
            self.get_parameter('ultrasonic_enabled').value
        )
        self.camera_enabled = bool(
            self.get_parameter('camera_enabled').value
        )
        self.stereo_enabled = bool(
            self.get_parameter('stereo_enabled').value
        )

        self.scan_pub = self.create_publisher(
            LaserScan, '/mower/scan', qos_profile_sensor_data
        )
        self.vision_scan_pub = self.create_publisher(
            LaserScan, '/mower/vision_scan', qos_profile_sensor_data
        )
        self.range_pubs = {
            name: self.create_publisher(
                Range,
                f'/mower/ultrasonic/{name}',
                qos_profile_sensor_data,
            )
            for name in SONARS
        }
        self.image_pub = self.create_publisher(
            Image, '/mower/camera/image_raw', qos_profile_sensor_data
        )
        self.camera_info_pub = self.create_publisher(
            CameraInfo,
            '/mower/camera/camera_info',
            qos_profile_sensor_data,
        )
        self.stereo_image_pubs = {
            side: self.create_publisher(
                Image,
                f'/mower/camera/{side}/image_raw',
                qos_profile_sensor_data,
            )
            for side in ('left', 'right')
        }
        self.stereo_info_pubs = {
            side: self.create_publisher(
                CameraInfo,
                f'/mower/camera/{side}/camera_info',
                qos_profile_sensor_data,
            )
            for side in ('left', 'right')
        }
        self.create_subscription(Odometry, '/odom', self._on_odom, 10)
        self.create_subscription(
            Odometry,
            '/mower/ground_truth',
            self._on_ground_truth,
            10,
        )
        self.create_subscription(
            DynamicObstacleArray,
            '/mower/dynamic_obstacles',
            self._on_dynamic_obstacles,
            10,
        )
        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.fault_pub = self.create_publisher(
            PerceptionFaultStatus,
            '/mower/perception_fault_status',
            latched_qos,
        )
        self.create_service(
            SetPerceptionFault,
            '/mower/faults/set_perception',
            self._set_perception_fault,
        )
        self.create_service(
            SetBool,
            '/mower/sensors/set_obstacle',
            self._set_obstacle,
        )
        self.create_service(
            SetBool, '/mower/sensors/set_lidar', self._set_lidar
        )
        self.create_service(
            SetBool,
            '/mower/sensors/set_ultrasonic',
            self._set_ultrasonic,
        )
        self.create_service(
            SetBool, '/mower/sensors/set_camera', self._set_camera
        )
        scan_rate = float(self.get_parameter('scan_rate_hz').value)
        camera_rate = float(self.get_parameter('camera_rate_hz').value)
        if scan_rate <= 0.0 or camera_rate <= 0.0:
            raise ValueError('sensor rates must be positive')
        self.camera_data = self._test_pattern()
        self.right_camera_data = self._test_pattern(column_offset=8)
        self.create_timer(1.0 / scan_rate, self._publish_ranges)
        self.create_timer(1.0 / camera_rate, self._publish_camera)
        self._publish_perception_fault()
        self.get_logger().info(
            'Deterministic stereo camera, lidar and ultrasonic sensors ready'
        )

    def _declare_parameters(self):
        defaults = {
            'min_x': -4.0,
            'min_y': -3.0,
            'max_x': 4.0,
            'max_y': 3.0,
            'exclusion_xs': [1.2],
            'exclusion_ys': [0.8],
            'exclusion_radii': [0.65],
            'obstacle_enabled': False,
            'obstacle_x': 0.0,
            'obstacle_y': 0.0,
            'obstacle_radius': 0.20,
            'scan_rate_hz': 10.0,
            'scan_angle_increment': math.pi / 180.0,
            'lidar_range_min': 0.05,
            'lidar_range_max': 10.0,
            'ultrasonic_field_of_view': math.pi / 6.0,
            'ultrasonic_samples': 7,
            'ultrasonic_range_min': 0.03,
            'ultrasonic_range_max': 2.0,
            'camera_rate_hz': 15.0,
            'camera_enabled': True,
            'stereo_enabled': False,
            'camera_baseline': 0.12,
            'lidar_enabled': True,
            'ultrasonic_enabled': True,
            'camera_width': 640,
            'camera_height': 360,
            'camera_horizontal_fov': math.pi / 2.0,
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)

    def _circles(self, x_name, y_name, radius_name):
        xs = tuple(float(value) for value in self.get_parameter(x_name).value)
        ys = tuple(float(value) for value in self.get_parameter(y_name).value)
        radii = tuple(
            float(value) for value in self.get_parameter(radius_name).value
        )
        if not xs or len(xs) != len(ys) or len(xs) != len(radii):
            raise ValueError('circle parameter arrays must have equal length')
        return tuple(
            Circle(x, y, radius)
            for x, y, radius in zip(xs, ys, radii)
        )

    @staticmethod
    def _pose_from_odometry(message):
        orientation = message.pose.pose.orientation
        yaw = 2.0 * math.atan2(orientation.z, orientation.w)
        return (
            float(message.pose.pose.position.x),
            float(message.pose.pose.position.y),
            yaw,
        )

    def _on_odom(self, message):
        self.pose = self._pose_from_odometry(message)

    def _on_ground_truth(self, message):
        # Ranging uses the true body pose so a localization fault in /odom
        # does not silently corrupt the measured laser and ultrasonic data.
        self.truth_pose = self._pose_from_odometry(message)

    def _world_circles(self):
        if self.perception_mode == 'blind_all':
            return ()
        if self.perception_mode == 'blind_dynamic':
            circles = self.static_circles
        else:
            circles = self.static_circles + self.dynamic_circles
        if self.obstacle_enabled:
            circles = circles + (self.obstacle,)
        if self.perception_mode == 'phantom' and self.phantom is not None:
            circles = circles + (self.phantom,)
        return circles

    def _publish_perception_fault(self):
        message = PerceptionFaultStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.mode = self.perception_mode
        if self.phantom is not None:
            message.phantom_x = float(self.phantom.x)
            message.phantom_y = float(self.phantom.y)
            message.phantom_radius = float(self.phantom.radius)
        message.message = self.perception_message
        self.fault_pub.publish(message)

    def _set_perception_fault(self, request, response):
        mode = str(request.mode).strip().lower()
        if mode not in {'none', 'blind_dynamic', 'blind_all', 'phantom'}:
            response.success = False
            response.message = (
                'supported perception modes: none, blind_dynamic, '
                'blind_all, phantom'
            )
            response.active_mode = self.perception_mode
            return response
        if mode == 'phantom':
            values = (
                float(request.phantom_x),
                float(request.phantom_y),
                float(request.phantom_radius),
            )
            if not all(math.isfinite(value) for value in values):
                response.success = False
                response.message = 'phantom obstacle values must be finite'
                response.active_mode = self.perception_mode
                return response
            if values[2] <= 0.0:
                response.success = False
                response.message = 'phantom obstacle radius must be positive'
                response.active_mode = self.perception_mode
                return response
            self.perception_mode = 'phantom'
            self.phantom = Circle(values[0], values[1], values[2])
            self.perception_message = (
                f'phantom obstacle injected at ({values[0]:.2f}, '
                f'{values[1]:.2f}) r={values[2]:.2f}'
            )
        elif mode == 'blind_dynamic':
            self.perception_mode = 'blind_dynamic'
            self.phantom = None
            self.perception_message = 'dynamic obstacles are not recognised'
        elif mode == 'blind_all':
            self.perception_mode = 'blind_all'
            self.phantom = None
            self.perception_message = 'all obstacles are not recognised'
        else:
            self.perception_mode = 'none'
            self.phantom = None
            self.perception_message = 'perception fault cleared'
        self._publish_perception_fault()
        response.success = True
        response.message = self.perception_message
        response.active_mode = self.perception_mode
        return response

    def _on_dynamic_obstacles(self, message):
        self.dynamic_circles = tuple(
            Circle(
                float(obstacle.x),
                float(obstacle.y),
                float(obstacle.radius),
            )
            for obstacle in message.obstacles
            if obstacle.active
        )

    def _publish_ranges(self):
        pose = self.truth_pose if self.truth_pose is not None else self.pose
        if pose is None:
            return
        stamp = self.get_clock().now().to_msg()
        x, y, yaw = pose
        circles = self._world_circles()
        angle_min = -math.pi
        angle_max = math.pi
        increment = float(
            self.get_parameter('scan_angle_increment').value
        )
        range_min = float(self.get_parameter('lidar_range_min').value)
        range_max = float(self.get_parameter('lidar_range_max').value)
        values = scan_ranges(
            (x, y),
            yaw,
            self.bounds,
            circles,
            angle_min,
            angle_max,
            increment,
            range_min,
            range_max,
        )
        if self.lidar_enabled or self.stereo_enabled:
            scan = LaserScan()
            scan.header.stamp = stamp
            scan.header.frame_id = (
                'lidar_link' if self.lidar_enabled
                else 'camera_left_optical_frame'
            )
            scan.angle_min = angle_min
            scan.angle_max = angle_max
            scan.angle_increment = increment
            scan.time_increment = 0.0
            scan.scan_time = 1.0 / float(
                self.get_parameter('scan_rate_hz').value
            )
            scan.range_min = range_min
            scan.range_max = range_max
            scan.ranges = list(values)
            if self.lidar_enabled:
                self.scan_pub.publish(scan)
            if self.stereo_enabled:
                scan.header.frame_id = 'camera_left_optical_frame'
                self.vision_scan_pub.publish(scan)

        field_of_view = float(
            self.get_parameter('ultrasonic_field_of_view').value
        )
        ultrasonic_min = float(
            self.get_parameter('ultrasonic_range_min').value
        )
        ultrasonic_max = float(
            self.get_parameter('ultrasonic_range_max').value
        )
        samples = int(self.get_parameter('ultrasonic_samples').value)
        if not self.ultrasonic_enabled:
            return
        for name, (frame_id, offset) in SONARS.items():
            message = Range()
            message.header.stamp = stamp
            message.header.frame_id = frame_id
            message.radiation_type = Range.ULTRASOUND
            message.field_of_view = field_of_view
            message.min_range = ultrasonic_min
            message.max_range = ultrasonic_max
            message.range = cone_distance(
                (x, y),
                yaw + offset,
                field_of_view,
                samples,
                self.bounds,
                circles,
                ultrasonic_min,
                ultrasonic_max,
            )
            self.range_pubs[name].publish(message)

    def _publish_camera(self):
        if not self.camera_enabled:
            return
        stamp = self.get_clock().now().to_msg()
        width = int(self.get_parameter('camera_width').value)
        image = self._image_message(
            stamp, 'camera_optical_frame', self.camera_data
        )
        self.image_pub.publish(image)

        horizontal_fov = float(
            self.get_parameter('camera_horizontal_fov').value
        )
        focal = width / (2.0 * math.tan(horizontal_fov / 2.0))
        info = self._camera_info(image, focal)
        self.camera_info_pub.publish(info)

        if not self.stereo_enabled:
            return
        baseline = float(self.get_parameter('camera_baseline').value)
        for side, data in (
            ('left', self.camera_data),
            ('right', self.right_camera_data),
        ):
            stereo_image = self._image_message(
                stamp, f'camera_{side}_optical_frame', data
            )
            projection_offset = -focal * baseline if side == 'right' else 0.0
            stereo_info = self._camera_info(
                stereo_image, focal, projection_offset
            )
            self.stereo_image_pubs[side].publish(stereo_image)
            self.stereo_info_pubs[side].publish(stereo_info)

    def _image_message(self, stamp, frame_id, data):
        width = int(self.get_parameter('camera_width').value)
        height = int(self.get_parameter('camera_height').value)
        image = Image()
        image.header.stamp = stamp
        image.header.frame_id = frame_id
        image.height = height
        image.width = width
        image.encoding = 'rgb8'
        image.is_bigendian = False
        image.step = width * 3
        image.data = data
        return image

    @staticmethod
    def _camera_info(image, focal, projection_offset=0.0):
        info = CameraInfo()
        info.header = image.header
        info.height = image.height
        info.width = image.width
        info.distortion_model = 'plumb_bob'
        info.k = [
            focal, 0.0, image.width / 2.0,
            0.0, focal, image.height / 2.0,
            0.0, 0.0, 1.0,
        ]
        info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
        info.p = [
            focal, 0.0, image.width / 2.0, projection_offset,
            0.0, focal, image.height / 2.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
        ]
        return info

    def _test_pattern(self, column_offset=0):
        width = int(self.get_parameter('camera_width').value)
        height = int(self.get_parameter('camera_height').value)
        if width <= 0 or height <= 0:
            raise ValueError('camera dimensions must be positive')
        data = bytearray(width * height * 3)
        for row in range(height):
            for column in range(width):
                offset = (row * width + column) * 3
                shifted_column = (column + column_offset) % width
                checker = 35 if (
                    (row // 32) + (shifted_column // 32)
                ) % 2 else 0
                data[offset] = min(255, 35 + checker)
                data[offset + 1] = min(255, 105 + row * 110 // height)
                data[offset + 2] = min(
                    255, 35 + shifted_column * 80 // width
                )
        return bytes(data)

    def _set_obstacle(self, request, response):
        self.obstacle_enabled = bool(request.data)
        response.success = True
        state = 'enabled' if self.obstacle_enabled else 'disabled'
        response.message = f'deterministic obstacle {state}'
        return response

    @staticmethod
    def _toggle_response(response, label, enabled):
        response.success = True
        state = 'enabled' if enabled else 'disabled'
        response.message = f'{label} stream {state}'
        return response

    def _set_lidar(self, request, response):
        self.lidar_enabled = bool(request.data)
        return self._toggle_response(
            response, 'lidar', self.lidar_enabled
        )

    def _set_ultrasonic(self, request, response):
        self.ultrasonic_enabled = bool(request.data)
        return self._toggle_response(
            response, 'ultrasonic', self.ultrasonic_enabled
        )

    def _set_camera(self, request, response):
        self.camera_enabled = bool(request.data)
        return self._toggle_response(
            response, 'camera', self.camera_enabled
        )


def main(args=None):
    rclpy.init(args=args)
    node = MowerSensorNode()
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
