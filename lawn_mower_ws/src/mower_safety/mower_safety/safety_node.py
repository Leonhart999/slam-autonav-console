"""Final speed and blade safety supervisor."""

import math

import rclpy
from geometry_msgs.msg import Twist
from mower_interfaces.msg import ProximityStatus, SafetyStatus
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool
from std_srvs.srv import Trigger

from mower_safety.safety_logic import SafetyArbiter, SafetyInputs


class MowerSafetyNode(Node):
    """Ensure all simulated actuators pass through one fail-safe channel."""

    def __init__(self):
        super().__init__('mower_safety')
        self.declare_parameter('publish_rate_hz', 20.0)
        self.declare_parameter('max_linear_speed', 0.6)
        self.declare_parameter('max_angular_speed', 1.5)
        self.declare_parameter('command_timeout_sec', 0.5)
        self.declare_parameter('critical_battery', 0.05)
        self.declare_parameter('proximity_enabled', True)
        self.declare_parameter('proximity_stop_distance', 0.18)
        self.declare_parameter('proximity_slow_distance', 0.40)

        publish_rate = float(self.get_parameter('publish_rate_hz').value)
        self.command_timeout = float(
            self.get_parameter('command_timeout_sec').value
        )
        if publish_rate <= 0.0 or self.command_timeout <= 0.0:
            raise ValueError('safety rates and timeouts must be positive')
        self.arbiter = SafetyArbiter(
            float(self.get_parameter('max_linear_speed').value),
            float(self.get_parameter('max_angular_speed').value),
            float(self.get_parameter('critical_battery').value),
            float(self.get_parameter('proximity_stop_distance').value),
            float(self.get_parameter('proximity_slow_distance').value),
        )

        self.requested_velocity = Twist()
        self.blade_requested = False
        self.emergency_stop = False
        self.bumper = False
        self.lifted = False
        self.tilted = False
        self.out_of_bounds = False
        self.charging = False
        self.battery_percentage = 1.0
        self.latched = False
        self.latched_reason = ''
        self.last_command = self.get_clock().now()
        self.proximity = ProximityStatus()
        self.proximity.state = 'STALE'

        self.velocity_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.blade_pub = self.create_publisher(
            Bool, '/mower/blade_enabled', 10
        )
        self.status_pub = self.create_publisher(
            SafetyStatus, '/mower/safety_status', 10
        )
        self.create_subscription(
            Twist, '/cmd_vel_nav', self.on_velocity_request, 10
        )
        self.create_subscription(
            Bool, '/mower/blade_command', self.on_blade_request, 10
        )
        self.create_subscription(
            Bool, '/emergency_stop', self.on_emergency_stop, 10
        )
        self.create_subscription(Bool, '/bumper', self.on_bumper, 10)
        self.create_subscription(Bool, '/mower/lifted', self.on_lifted, 10)
        self.create_subscription(Bool, '/mower/tilted', self.on_tilted, 10)
        self.create_subscription(
            Bool,
            '/mower/out_of_bounds',
            self.on_out_of_bounds,
            10,
        )
        self.create_subscription(
            Bool, '/mower/charging', self.on_charging, 10
        )
        self.create_subscription(
            BatteryState, '/battery_state', self.on_battery, 10
        )
        self.create_subscription(
            ProximityStatus,
            '/mower/proximity_status',
            self.on_proximity,
            10,
        )
        self.create_service(
            Trigger, '/mower/reset_safety', self.reset_safety
        )
        self.create_timer(1.0 / publish_rate, self.publish_safe_commands)
        self.get_logger().info('Mower safety supervisor ready')

    def on_velocity_request(self, message):
        self.requested_velocity = message
        self.last_command = self.get_clock().now()

    def on_blade_request(self, message):
        self.blade_requested = bool(message.data)

    def _update_hazard(self, attribute, active, reason):
        setattr(self, attribute, bool(active))
        if active:
            self.latched = True
            if not self.latched_reason:
                self.latched_reason = reason

    def on_emergency_stop(self, message):
        self._update_hazard('emergency_stop', message.data, 'emergency_stop')

    def on_bumper(self, message):
        self._update_hazard('bumper', message.data, 'bumper')

    def on_lifted(self, message):
        self._update_hazard('lifted', message.data, 'lifted')

    def on_tilted(self, message):
        self._update_hazard('tilted', message.data, 'tilted')

    def on_out_of_bounds(self, message):
        self._update_hazard(
            'out_of_bounds', message.data, 'out_of_bounds'
        )

    def on_charging(self, message):
        self.charging = bool(message.data)

    def on_battery(self, message):
        self.battery_percentage = float(message.percentage)

    def on_proximity(self, message):
        self.proximity = message

    def publish_safe_commands(self):
        age = (self.get_clock().now() - self.last_command).nanoseconds / 1.0e9
        timed_out = age > self.command_timeout
        inputs = SafetyInputs(
            emergency_stop=self.emergency_stop,
            bumper=self.bumper,
            lifted=self.lifted,
            tilted=self.tilted,
            out_of_bounds=self.out_of_bounds,
            charging=self.charging,
            battery_percentage=self.battery_percentage,
            command_timed_out=timed_out,
            latched=self.latched,
            latched_reason=self.latched_reason,
            proximity_enabled=bool(
                self.get_parameter('proximity_enabled').value
            ),
            proximity_fresh=self.proximity.state != 'STALE',
            front_distance=float(self.proximity.front_distance),
            rear_distance=float(self.proximity.rear_distance),
            left_distance=float(self.proximity.left_distance),
            right_distance=float(self.proximity.right_distance),
        )
        decision = self.arbiter.decide(
            self.requested_velocity.linear.x,
            self.requested_velocity.angular.z,
            self.blade_requested,
            inputs,
        )
        safe_velocity = Twist()
        safe_velocity.linear.x = decision.linear_velocity
        safe_velocity.angular.z = decision.angular_velocity
        self.velocity_pub.publish(safe_velocity)
        self.blade_pub.publish(Bool(data=decision.blade_enabled))

        status = SafetyStatus()
        status.stamp = self.get_clock().now().to_msg()
        status.safe = decision.safe
        status.latched = self.latched
        status.emergency_stop = self.emergency_stop
        status.bumper = self.bumper
        status.lifted = self.lifted
        status.tilted = self.tilted
        status.out_of_bounds = self.out_of_bounds
        status.charging = self.charging
        status.command_timed_out = timed_out
        status.blade_enabled = decision.blade_enabled
        status.stop_reason = decision.stop_reason
        self.status_pub.publish(status)

    def reset_safety(self, request, response):
        del request
        if any((
            self.emergency_stop,
            self.bumper,
            self.lifted,
            self.tilted,
            self.out_of_bounds,
        )):
            response.success = False
            response.message = 'cannot reset while a physical hazard is active'
            return response
        if (
            not math.isfinite(self.battery_percentage)
            or self.battery_percentage
            <= float(self.get_parameter('critical_battery').value)
        ):
            response.success = False
            response.message = 'cannot reset with invalid or critical battery'
            return response
        self.latched = False
        self.latched_reason = ''
        self.requested_velocity = Twist()
        self.blade_requested = False
        self.last_command = self.get_clock().now()
        response.success = True
        response.message = 'safety latch reset; actuators remain stopped'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = MowerSafetyNode()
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
