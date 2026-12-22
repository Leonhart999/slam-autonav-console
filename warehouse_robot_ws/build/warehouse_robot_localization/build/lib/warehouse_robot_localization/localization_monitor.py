"""Publish initial pose and a structured localization-health status."""

import math

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import OccupancyGrid, Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from std_srvs.srv import Trigger
from tf2_ros import Buffer, TransformException, TransformListener
from warehouse_robot_interfaces.msg import LocalizationStatus

from warehouse_robot_localization.health import LocalizationHealth


STATE_VALUES = {
    'UNINITIALIZED': LocalizationStatus.STATE_UNINITIALIZED,
    'INITIALIZING': LocalizationStatus.STATE_INITIALIZING,
    'LOCALIZED': LocalizationStatus.STATE_LOCALIZED,
    'STALE': LocalizationStatus.STATE_STALE,
    'UNCERTAIN': LocalizationStatus.STATE_UNCERTAIN,
}


class LocalizationMonitor(Node):
    """Manage AMCL initial pose and turn covariance into a health gate."""

    def __init__(self):
        super().__init__('localization_monitor')
        self.declare_parameter('publish_rate_hz', 5.0)
        self.declare_parameter('pose_timeout_sec', 1.0)
        self.declare_parameter('max_position_variance', 0.25)
        self.declare_parameter('max_yaw_variance', 0.20)
        self.declare_parameter('auto_initialize', True)
        self.declare_parameter('initial_pose_delay_sec', 0.5)
        self.declare_parameter('initial_pose_retry_sec', 1.0)
        self.declare_parameter('initial_x', 0.0)
        self.declare_parameter('initial_y', 0.0)
        self.declare_parameter('initial_yaw', 0.0)
        self.declare_parameter('map_id', 'WAREHOUSE_V2')
        self.declare_parameter('map_checksum', 'unknown')

        self.health = LocalizationHealth(
            self.get_parameter('pose_timeout_sec').value,
            self.get_parameter('max_position_variance').value,
            self.get_parameter('max_yaw_variance').value,
        )
        self.auto_initialize = bool(
            self.get_parameter('auto_initialize').value
        )
        self.initial_pose_delay = float(
            self.get_parameter('initial_pose_delay_sec').value
        )
        self.initial_pose_retry = float(
            self.get_parameter('initial_pose_retry_sec').value
        )
        if self.initial_pose_retry <= 0.0:
            raise ValueError('initial_pose_retry_sec must be greater than zero')
        self.map_ready = False
        self.odom_ready = False
        self.initial_pose_sent = False
        self.last_initial_pose_time = None
        self.ready_since = None
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.initial_pose_pub = self.create_publisher(
            PoseWithCovarianceStamped, '/initialpose', latched_qos
        )
        self.status_pub = self.create_publisher(
            LocalizationStatus, '/warehouse/localization_status', latched_qos
        )
        self.diagnostics_pub = self.create_publisher(
            DiagnosticArray, '/diagnostics', 10
        )
        self.create_subscription(
            PoseWithCovarianceStamped, '/amcl_pose', self.on_amcl_pose, 10
        )
        self.create_subscription(OccupancyGrid, '/map', self.on_map, latched_qos)
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.create_service(
            Trigger,
            '/warehouse/localization/reset',
            self.reset_localization,
        )

        publish_rate = float(self.get_parameter('publish_rate_hz').value)
        if publish_rate <= 0.0:
            raise ValueError('publish_rate_hz must be greater than zero')
        self.create_timer(1.0 / publish_rate, self.publish)
        self.get_logger().info('Localization health monitor ready')

    def _now_seconds(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000

    def on_map(self, message):
        self.map_ready = bool(message.info.width and message.info.height)

    def on_odom(self, message):
        del message
        self.odom_ready = True

    def on_amcl_pose(self, message):
        self.health.update(self._now_seconds(), message.pose.covariance)

    def reset_localization(self, request, response):
        del request
        self.initial_pose_sent = False
        self.last_initial_pose_time = None
        self.ready_since = None
        self.health.last_pose_time = None
        self._publish_initial_pose(force=True)
        response.success = True
        response.message = 'initial pose republished; waiting for AMCL'
        return response

    def _publish_initial_pose(self, force=False):
        if not force and (
            not self.auto_initialize
            or self.health.last_pose_time is not None
            or not self.map_ready
            or not self.odom_ready
        ):
            return
        now = self._now_seconds()
        if self.ready_since is None:
            self.ready_since = now
        if not force and now - self.ready_since < self.initial_pose_delay:
            return
        if (
            not force
            and self.last_initial_pose_time is not None
            and now - self.last_initial_pose_time < self.initial_pose_retry
        ):
            return

        is_retry = self.last_initial_pose_time is not None
        message = PoseWithCovarianceStamped()
        # A zero timestamp asks TF for the latest odom transform and avoids an
        # initial-pose extrapolation race with the simulator publisher.
        message.header.stamp.sec = 0
        message.header.stamp.nanosec = 0
        message.header.frame_id = 'map'
        message.pose.pose.position.x = float(
            self.get_parameter('initial_x').value
        )
        message.pose.pose.position.y = float(
            self.get_parameter('initial_y').value
        )
        yaw = float(self.get_parameter('initial_yaw').value)
        message.pose.pose.orientation.z = math.sin(yaw / 2.0)
        message.pose.pose.orientation.w = math.cos(yaw / 2.0)
        message.pose.covariance[0] = 0.04
        message.pose.covariance[7] = 0.04
        message.pose.covariance[35] = 0.03
        self.initial_pose_pub.publish(message)
        self.initial_pose_sent = True
        self.last_initial_pose_time = now
        self.get_logger().info(
            'Republished approved initial pose to AMCL'
            if is_retry
            else 'Published approved initial pose to AMCL'
        )

    def publish(self):
        self._publish_initial_pose()
        self._refresh_from_map_transform()
        decision = self.health.evaluate(
            self._now_seconds(), initialized=self.initial_pose_sent
        )
        message = LocalizationStatus()
        message.localized = decision.localized
        message.state = STATE_VALUES[decision.state]
        message.state_label = decision.state
        message.position_variance = decision.position_variance
        message.yaw_variance = decision.yaw_variance
        message.data_age_sec = decision.data_age_sec
        message.map_id = str(self.get_parameter('map_id').value)
        message.map_checksum = str(
            self.get_parameter('map_checksum').value
        )
        message.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(message)

        diagnostic = DiagnosticStatus()
        diagnostic.name = 'warehouse_robot/localization'
        diagnostic.hardware_id = 'simulation'
        diagnostic.message = decision.state
        diagnostic.level = (
            DiagnosticStatus.OK
            if decision.localized
            else DiagnosticStatus.WARN
        )
        diagnostic.values = [
            KeyValue(key='localized', value=str(decision.localized).lower()),
            KeyValue(
                key='position_variance',
                value=str(decision.position_variance),
            ),
            KeyValue(key='yaw_variance', value=str(decision.yaw_variance)),
            KeyValue(key='data_age_sec', value=str(decision.data_age_sec)),
            KeyValue(key='map_id', value=message.map_id),
            KeyValue(key='map_checksum', value=message.map_checksum),
        ]
        array = DiagnosticArray()
        array.header.stamp = message.stamp
        array.status = [diagnostic]
        self.diagnostics_pub.publish(array)

    def _refresh_from_map_transform(self):
        """Treat AMCL's continuously refreshed map TF as live localization."""
        if self.health.last_pose_time is None:
            return
        try:
            transform = self.tf_buffer.lookup_transform(
                'map', 'odom', Time()
            )
        except TransformException:
            return
        stamp = transform.header.stamp
        transform_time = float(stamp.sec) + float(stamp.nanosec) / 1e9
        now = self._now_seconds()
        # AMCL intentionally future-dates TF by transform_tolerance.
        age = now - transform_time
        if -1.0 <= age <= self.health.pose_timeout_sec:
            self.health.refresh(now)


def main(args=None):
    rclpy.init(args=args)
    node = LocalizationMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        # Humble can unload generated Python message support while a
        # subscription callback is being taken during launch-test shutdown.
        # Treat only that exact teardown race as a clean stop.
        if 'Unable to convert call argument to Python object' not in str(error):
            raise
        node.get_logger().warning(
            'Ignored ROS message conversion race during shutdown'
        )
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
