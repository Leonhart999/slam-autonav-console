"""ROS 2 node that arbitrates navigation commands and safety inputs."""

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState, LaserScan
from std_msgs.msg import Bool
from warehouse_robot_interfaces.msg import LocalizationStatus, SafetyStatus
from warehouse_robot_interfaces.srv import ResetSafety

from warehouse_robot_safety.freshness import FreshnessMonitor
from warehouse_robot_safety.input_validation import (
    validate_battery,
    validate_localization,
    validate_odom,
    validate_scan,
    validate_source_timestamp,
)
from warehouse_robot_safety.safety_logic import SafetyController


class SafetySupervisor(Node):
    """Publish only velocity commands allowed by current safety state."""

    def __init__(self):
        super().__init__('safety_supervisor')
        self.declare_parameter('max_linear_speed', 0.6)
        self.declare_parameter('max_angular_speed', 1.5)
        self.declare_parameter('command_timeout_sec', 0.5)
        self.declare_parameter('publish_rate_hz', 20.0)
        self.declare_parameter('require_scan', False)
        self.declare_parameter('require_odom', False)
        self.declare_parameter('require_battery', False)
        self.declare_parameter('require_localization', False)
        self.declare_parameter('scan_timeout_sec', 0.6)
        self.declare_parameter('odom_timeout_sec', 0.6)
        self.declare_parameter('battery_timeout_sec', 2.5)
        self.declare_parameter('localization_timeout_sec', 1.5)
        self.declare_parameter('future_timestamp_tolerance_sec', 0.15)

        self.controller = SafetyController(
            self.get_parameter('max_linear_speed').value,
            self.get_parameter('max_angular_speed').value,
            self.get_parameter('command_timeout_sec').value,
        )
        publish_rate = float(self.get_parameter('publish_rate_hz').value)
        if publish_rate <= 0.0:
            raise ValueError('publish_rate_hz must be greater than zero')

        self.required_inputs = [
            name
            for name in ('scan', 'odom', 'battery', 'localization')
            if bool(self.get_parameter(f'require_{name}').value)
        ]
        self.freshness = FreshnessMonitor(
            {
                'scan': self.get_parameter('scan_timeout_sec').value,
                'odom': self.get_parameter('odom_timeout_sec').value,
                'battery': self.get_parameter('battery_timeout_sec').value,
                'localization': self.get_parameter(
                    'localization_timeout_sec'
                ).value,
            }
        )
        self.localization_healthy = False
        self.invalid_inputs = {}

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.status_pub = self.create_publisher(
            SafetyStatus, '/warehouse/safety_status', 10
        )
        self.diagnostics_pub = self.create_publisher(
            DiagnosticArray, '/diagnostics', 10
        )
        self.nav_cmd_sub = self.create_subscription(
            Twist, '/cmd_vel_nav', self.on_command, 10
        )
        self.estop_sub = self.create_subscription(
            Bool, '/emergency_stop', self.on_emergency_stop, 10
        )
        self.bumper_sub = self.create_subscription(
            Bool, '/bumper', self.on_bumper, 10
        )
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.on_scan, 10
        )
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.on_odom, 10
        )
        self.battery_sub = self.create_subscription(
            BatteryState, '/battery_state', self.on_battery, 10
        )
        self.localization_sub = self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self.on_localization,
            10,
        )
        self.reset_service = self.create_service(
            ResetSafety, '/safety/reset', self.reset_safety
        )
        self.last_reason = None
        self.timer = self.create_timer(1.0 / publish_rate, self.publish)
        self.get_logger().info('Safety supervisor ready')

    def _now_seconds(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000

    def on_command(self, message):
        self.controller.set_command(
            message.linear.x,
            message.angular.z,
            self._now_seconds(),
        )

    def on_emergency_stop(self, message):
        self.controller.set_emergency_stop(message.data)

    def on_bumper(self, message):
        self.controller.set_bumper(message.data)

    def _mark_fresh(self, name):
        self.freshness.update(name, self._now_seconds())

    @staticmethod
    def _stamp_seconds(stamp):
        return float(stamp.sec) + float(stamp.nanosec) / 1_000_000_000

    def _accept_input(self, name, stamp, content_reason=''):
        reason = content_reason
        if not reason:
            reason = validate_source_timestamp(
                self._now_seconds(),
                self._stamp_seconds(stamp),
                self.freshness.timeouts[name],
                self.get_parameter('future_timestamp_tolerance_sec').value,
            )
        if reason:
            self.invalid_inputs[name] = f'{name}_{reason}'
            return False
        self.invalid_inputs.pop(name, None)
        self._mark_fresh(name)
        return True

    def on_scan(self, message):
        self._accept_input(
            'scan',
            message.header.stamp,
            validate_scan(message.ranges, message.range_min, message.range_max),
        )

    def on_odom(self, message):
        pose = message.pose.pose
        twist = message.twist.twist
        values = [
            pose.position.x,
            pose.position.y,
            pose.position.z,
            pose.orientation.x,
            pose.orientation.y,
            pose.orientation.z,
            pose.orientation.w,
            twist.linear.x,
            twist.linear.y,
            twist.linear.z,
            twist.angular.x,
            twist.angular.y,
            twist.angular.z,
            *message.pose.covariance,
            *message.twist.covariance,
        ]
        self._accept_input(
            'odom', message.header.stamp, validate_odom(values)
        )

    def on_battery(self, message):
        self._accept_input(
            'battery',
            message.header.stamp,
            validate_battery(message.percentage),
        )

    def on_localization(self, message):
        self.localization_healthy = bool(message.localized)
        self._accept_input(
            'localization',
            message.stamp,
            validate_localization(
                message.position_variance,
                message.yaw_variance,
                message.data_age_sec,
            ),
        )

    def _evaluate_inputs(self, timestamp):
        decision = self.freshness.evaluate(
            timestamp, required=self.required_inputs
        )
        for name in self.required_inputs:
            if name in self.invalid_inputs:
                return type(decision)(
                    False, self.invalid_inputs[name], decision.ages
                )
        if not decision.safe:
            return decision
        if (
            'localization' in self.required_inputs
            and not self.localization_healthy
        ):
            return type(decision)(False, 'localization_unhealthy', decision.ages)
        return decision

    def reset_safety(self, request, response):
        del request
        input_decision = self._evaluate_inputs(self._now_seconds())
        self.controller.set_external_stop(
            None if input_decision.safe else input_decision.reason
        )
        response.success = input_decision.safe and self.controller.reset()
        response.message = (
            'safety latch reset'
            if response.success
            else (
                'cannot reset: '
                + (
                    input_decision.reason
                    if not input_decision.safe
                    else 'a safety input is active'
                )
            )
        )
        return response

    def publish(self):
        timestamp = self._now_seconds()
        input_decision = self._evaluate_inputs(timestamp)
        self.controller.set_external_stop(
            None if input_decision.safe else input_decision.reason
        )
        decision = self.controller.decide(timestamp)
        command = Twist()
        command.linear.x = decision.linear
        command.angular.z = decision.angular
        self.cmd_pub.publish(command)
        self._publish_status(decision, input_decision.ages)
        self._publish_diagnostics(decision, input_decision.ages)
        if decision.reason != self.last_reason:
            if decision.reason != 'command_allowed':
                self.get_logger().warning(
                    f'Safety decision changed to {decision.reason}'
                )
            else:
                self.get_logger().info(
                    f'Safety decision changed to {decision.reason}'
                )
            self.last_reason = decision.reason

    def _publish_status(self, decision, ages):
        status = SafetyStatus()
        status.command_allowed = decision.reason == 'command_allowed'
        status.latched = decision.latched
        status.reason = decision.reason
        status.emergency_stop = self.controller.emergency_stop
        status.bumper_pressed = self.controller.bumper_pressed
        status.localization_required = 'localization' in self.required_inputs
        status.scan_age_sec = ages['scan']
        status.odom_age_sec = ages['odom']
        status.battery_age_sec = ages['battery']
        status.localization_age_sec = ages['localization']
        status.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(status)

    def _publish_diagnostics(self, decision, ages):
        status = DiagnosticStatus()
        status.name = 'warehouse_robot/safety_supervisor'
        status.hardware_id = 'simulation'
        status.message = decision.reason
        if decision.latched:
            status.level = DiagnosticStatus.ERROR
        elif decision.reason != 'command_allowed':
            status.level = DiagnosticStatus.WARN
        else:
            status.level = DiagnosticStatus.OK
        status.values = [
            KeyValue(key='reason', value=decision.reason),
            KeyValue(key='latched', value=str(decision.latched).lower()),
            KeyValue(key='required_inputs', value=','.join(self.required_inputs)),
            KeyValue(key='scan_age_sec', value=str(ages['scan'])),
            KeyValue(key='odom_age_sec', value=str(ages['odom'])),
            KeyValue(key='battery_age_sec', value=str(ages['battery'])),
            KeyValue(
                key='localization_age_sec',
                value=str(ages['localization']),
            ),
        ]
        array = DiagnosticArray()
        array.header.stamp = self.get_clock().now().to_msg()
        array.status = [status]
        self.diagnostics_pub.publish(array)


def main(args=None):
    rclpy.init(args=args)
    node = SafetySupervisor()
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
