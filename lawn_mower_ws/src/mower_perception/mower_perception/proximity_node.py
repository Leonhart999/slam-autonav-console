"""Validate and fuse mower lidar and ultrasonic proximity data."""

import math

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from mower_interfaces.msg import ProximityStatus
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan, Range

from .fusion import DIRECTIONS, ProximityFusion, sector_minimum


class MowerProximityNode(Node):
    def __init__(self):
        super().__init__('mower_perception')
        self._declare_parameters()
        self.timeout = float(self.get_parameter('sensor_timeout_sec').value)
        self.ultrasonic_enabled = bool(
            self.get_parameter('ultrasonic_enabled').value
        )
        self.scan_source_label = str(
            self.get_parameter('scan_source_label').value
        )
        update_rate = float(self.get_parameter('update_rate_hz').value)
        if self.timeout <= 0.0 or update_rate <= 0.0:
            raise ValueError('perception rates and timeouts must be positive')
        self.fusion = ProximityFusion(
            float(self.get_parameter('stop_distance').value),
            float(self.get_parameter('slow_distance').value),
            float(self.get_parameter('clear_distance').value),
            float(self.get_parameter('maximum_speed').value),
        )
        self.scan = None
        self.scan_time = None
        self.ranges = {name: math.inf for name in DIRECTIONS}
        self.range_valid = {name: False for name in DIRECTIONS}
        self.range_times = {name: None for name in DIRECTIONS}

        self.status_pub = self.create_publisher(
            ProximityStatus, '/mower/proximity_status', 10
        )
        self.diagnostics_pub = self.create_publisher(
            DiagnosticArray, '/diagnostics', 10
        )
        self.create_subscription(
            LaserScan,
            str(self.get_parameter('scan_topic').value),
            self._on_scan,
            qos_profile_sensor_data,
        )
        if self.ultrasonic_enabled:
            for name in DIRECTIONS:
                self.create_subscription(
                    Range,
                    f'/mower/ultrasonic/{name}',
                    lambda message, direction=name: self._on_range(
                        direction, message
                    ),
                    qos_profile_sensor_data,
                )
        self.create_timer(1.0 / update_rate, self._publish)
        self.get_logger().info('Mower proximity fusion ready')

    def _declare_parameters(self):
        defaults = {
            'update_rate_hz': 20.0,
            'sensor_timeout_sec': 0.30,
            'ultrasonic_enabled': True,
            'scan_topic': '/mower/scan',
            'scan_source_label': 'lidar',
            'sector_half_width': math.pi / 6.0,
            'stop_distance': 0.18,
            'slow_distance': 0.40,
            'clear_distance': 0.50,
            'maximum_speed': 0.60,
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)

    def _now_seconds(self):
        return self.get_clock().now().nanoseconds / 1.0e9

    def _on_scan(self, message):
        self.scan = message
        self.scan_time = self._now_seconds()

    def _on_range(self, direction, message):
        value = float(message.range)
        valid = (
            not math.isnan(value)
            and value >= float(message.min_range)
            and (math.isinf(value) or value <= float(message.max_range))
        )
        self.ranges[direction] = value if valid else math.inf
        self.range_valid[direction] = valid
        self.range_times[direction] = self._now_seconds()

    def _fresh(self, timestamp, now):
        return timestamp is not None and 0.0 <= now - timestamp <= self.timeout

    def _publish(self):
        now = self._now_seconds()
        lidar_fresh = self._fresh(self.scan_time, now)
        range_fresh = {
            name: (
                self._fresh(self.range_times[name], now)
                and self.range_valid[name]
            )
            for name in DIRECTIONS
        }
        half_width = float(self.get_parameter('sector_half_width').value)
        centers = {
            'front': 0.0,
            'rear': math.pi,
            'left': math.pi / 2.0,
            'right': -math.pi / 2.0,
        }
        distances = {}
        sources = {}
        for name in DIRECTIONS:
            lidar_distance = (
                sector_minimum(self.scan, centers[name], half_width)
                if lidar_fresh else math.inf
            )
            sonar_distance = (
                self.ranges[name]
                if self.ultrasonic_enabled and range_fresh[name]
                else math.inf
            )
            if sonar_distance < lidar_distance:
                distances[name] = sonar_distance
                sources[name] = f'ultrasonic_{name}'
            else:
                distances[name] = lidar_distance
                sources[name] = self.scan_source_label
        all_fresh = (
            lidar_fresh
            and (
                not self.ultrasonic_enabled
                or all(range_fresh.values())
            )
        )
        decision = self.fusion.decide(distances, sources, all_fresh)

        message = ProximityStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.state = decision.state
        message.source = decision.source
        message.front_distance = distances['front']
        message.rear_distance = distances['rear']
        message.left_distance = distances['left']
        message.right_distance = distances['right']
        message.speed_limit = decision.speed_limit
        message.lidar_fresh = lidar_fresh
        message.ultrasonic_front_fresh = range_fresh['front']
        message.ultrasonic_left_fresh = range_fresh['left']
        message.ultrasonic_right_fresh = range_fresh['right']
        message.ultrasonic_rear_fresh = range_fresh['rear']
        message.reason = decision.reason
        self.status_pub.publish(message)
        self._publish_diagnostics(message)

    def _publish_diagnostics(self, message):
        status = DiagnosticStatus()
        status.name = 'mower/perception'
        status.hardware_id = 'sil_sensor_suite'
        if message.state == 'STALE':
            status.level = DiagnosticStatus.ERROR
            status.message = message.reason
        elif message.state == 'STOP':
            status.level = DiagnosticStatus.WARN
            status.message = message.reason
        else:
            status.level = DiagnosticStatus.OK
            status.message = message.state.lower()
        status.values = [
            KeyValue(key='source', value=message.source),
            KeyValue(key='front_m', value=f'{message.front_distance:.3f}'),
            KeyValue(key='rear_m', value=f'{message.rear_distance:.3f}'),
        ]
        array = DiagnosticArray()
        array.header.stamp = message.stamp
        array.status = [status]
        self.diagnostics_pub.publish(array)


def main(args=None):
    rclpy.init(args=args)
    node = MowerProximityNode()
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
