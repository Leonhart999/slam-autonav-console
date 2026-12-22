"""Publish runtime mode, capability and input-health status."""

import math
import os

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState, LaserScan
from std_msgs.msg import Bool
from warehouse_robot_interfaces.msg import HardwareStatus
from warehouse_robot_interfaces.srv import ResetHardware

from warehouse_robot_hardware.profile import load_profile


MODE_VALUES = {
    'sil': HardwareStatus.MODE_SIL,
    'gazebo': HardwareStatus.MODE_GAZEBO,
    'hardware': HardwareStatus.MODE_HARDWARE,
}


class HardwareStatusNode(Node):
    """Check canonical input freshness against a validated profile."""

    def __init__(self):
        super().__init__('warehouse_hardware_status')
        default_profile = os.path.join(
            get_package_share_directory('warehouse_robot_hardware'),
            'config',
            'profiles',
            'sil.yaml',
        )
        self.declare_parameter('profile_file', default_profile)
        self.declare_parameter('mode', 'sil')
        self.declare_parameter('publish_rate_hz', 5.0)
        self.profile = load_profile(
            str(self.get_parameter('profile_file').value)
        )
        requested_mode = str(self.get_parameter('mode').value)
        if requested_mode != self.profile.mode:
            raise ValueError(
                f'requested mode {requested_mode} does not match profile '
                f'mode {self.profile.mode}'
            )
        rate = float(self.get_parameter('publish_rate_hz').value)
        if rate <= 0.0:
            raise ValueError('publish_rate_hz must be positive')
        self.requirements = {
            item.key: item for item in self.profile.requirements
        }
        self.last_updates = {}

        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.status_pub = self.create_publisher(
            HardwareStatus, '/warehouse/hardware_status', qos
        )
        self.diagnostics_pub = self.create_publisher(
            DiagnosticArray, '/diagnostics', 10
        )
        self.create_subscription(LaserScan, '/scan', self._scan, 10)
        self.create_subscription(Odometry, '/odom', self._odom, 10)
        self.create_subscription(
            BatteryState, '/battery_state', self._battery, 10
        )
        self.create_subscription(
            Bool, '/emergency_stop', self._emergency_stop, 10
        )
        self.create_subscription(Bool, '/bumper', self._bumper, 10)
        self.create_service(
            ResetHardware, '/warehouse/hardware/reset', self.reset_health
        )
        self.create_timer(1.0 / rate, self.publish)
        self.publish()
        self.get_logger().info(
            f'Hardware profile loaded: {self.profile.profile_name} '
            f'({self.profile.mode})'
        )

    def _now(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000

    def _mark(self, name):
        self.last_updates[name] = self._now()

    def _scan(self, message):
        del message
        self._mark('scan')

    def _odom(self, message):
        del message
        self._mark('odom')

    def _battery(self, message):
        del message
        self._mark('battery')

    def _emergency_stop(self, message):
        del message
        self._mark('emergency_stop')

    def _bumper(self, message):
        del message
        self._mark('bumper')

    def reset_health(self, request, response):
        if request.clear_health_history:
            self.last_updates.clear()
        response.success = True
        response.message = 'hardware health history cleared'
        return response

    def _missing(self, now):
        missing = []
        for name, requirement in self.requirements.items():
            updated = self.last_updates.get(name)
            age = math.inf if updated is None else now - updated
            if age < 0.0 or age > requirement.timeout_sec:
                missing.append(name)
        return missing

    def publish(self):
        missing = self._missing(self._now())
        status = HardwareStatus()
        status.mode = MODE_VALUES[self.profile.mode]
        status.mode_label = self.profile.mode
        status.profile_name = self.profile.profile_name
        status.ready = self.profile.available and not missing
        status.capabilities = list(self.profile.capabilities)
        status.missing_requirements = missing
        if not self.profile.available:
            status.error_code = 'PROFILE_UNAVAILABLE'
            status.error_message = (
                f'{self.profile.mode} profile is not enabled in this build'
            )
        elif missing:
            status.error_code = 'INPUTS_NOT_READY'
            status.error_message = 'missing or stale: ' + ', '.join(missing)
        else:
            status.error_code = ''
            status.error_message = ''
        status.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(status)
        self._publish_diagnostics(status)

    def _publish_diagnostics(self, message):
        diagnostic = DiagnosticStatus()
        diagnostic.name = 'warehouse_robot/hardware_profile'
        diagnostic.hardware_id = self.profile.profile_name
        diagnostic.level = (
            DiagnosticStatus.OK if message.ready else DiagnosticStatus.WARN
        )
        diagnostic.message = 'ready' if message.ready else message.error_code
        diagnostic.values = [
            KeyValue(key='mode', value=message.mode_label),
            KeyValue(key='profile', value=message.profile_name),
            KeyValue(key='ready', value=str(message.ready).lower()),
            KeyValue(
                key='missing', value=','.join(message.missing_requirements)
            ),
        ]
        array = DiagnosticArray()
        array.header.stamp = message.stamp
        array.status = [diagnostic]
        self.diagnostics_pub.publish(array)


def main(args=None):
    rclpy.init(args=args)
    node = HardwareStatusNode()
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
