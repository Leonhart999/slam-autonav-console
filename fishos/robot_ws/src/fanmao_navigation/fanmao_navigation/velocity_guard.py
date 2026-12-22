"""Latched software stop on stale sensors/TF or competing velocity publishers."""
import math
import time

import rclpy
from geometry_msgs.msg import Twist
from action_msgs.msg import GoalStatusArray
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
from std_srvs.srv import SetBool
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener, TransformException


class VelocityGuard(Node):
    def __init__(self):
        super().__init__('fishos_velocity_guard')
        self.enabled = False
        self.waiting = False
        self.sensors = {}
        self.command = Twist()
        self.command_at = 0.0
        self.client_at = 0.0
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.output = self.create_publisher(Twist, '/cmd_vel', 10)
        self.status = self.create_publisher(Bool, '/fishos/navigation_enabled', 1)
        self.create_subscription(LaserScan, '/scan', self.scan, qos_profile_sensor_data)
        self.create_subscription(LaserScan, '/fishos/scan_navigation',
                                 lambda m: self.sensor('navigation_scan', m), qos_profile_sensor_data)
        self.create_subscription(Odometry, '/odom', lambda m: self.sensor('odom', m), qos_profile_sensor_data)
        self.create_subscription(Twist, '/fishos/cmd_vel_nav', self.velocity, 10)
        self.create_subscription(GoalStatusArray, '/wait/_action/status', self.wait_status, 1)
        self.create_subscription(Bool, '/fishos/navigation_heartbeat',
                                 lambda m: setattr(self, 'client_at', time.monotonic()) if m.data else None, 1)
        self.create_service(SetBool, '/fishos/navigation_enable', self.enable)
        self.create_timer(0.05, self.tick)

    def sensor(self, name, msg):
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec/1e9
        self.sensors[name] = (time.monotonic(), stamp)

    def scan(self, msg):
        if not any(math.isfinite(r) and msg.range_min <= r <= msg.range_max for r in msg.ranges):
            self.sensors.pop('scan', None)
            return
        self.sensor('scan', msg)

    def health(self, require_client=True):
        now, wall = time.monotonic(), self.get_clock().now().nanoseconds/1e9
        if require_client and now-self.client_at > 0.8:
            return '导航客户端心跳中断'
        for name in ('scan', 'navigation_scan', 'odom'):
            arrival, stamp = self.sensors.get(name, (0, 0))
            if now-arrival > 0.6 or not -0.1 <= wall-stamp <= 0.6:
                return f'{name} 数据缺失、过期或时间戳异常'
        for source in ('odom', 'base_footprint'):
            try:
                tf = self.buffer.lookup_transform('map', source, Time())
                stamp = tf.header.stamp.sec + tf.header.stamp.nanosec/1e9
                if not -1.5 <= wall-stamp <= 1.5:
                    return '定位 TF 过期'
            except TransformException:
                return '定位 TF 尚未连通'
        publishers = self.get_publishers_info_by_topic('/cmd_vel')
        if any(p.node_name != self.get_name() or p.node_namespace != self.get_namespace() for p in publishers):
            return '发现其他 /cmd_vel 发布者，请退出遥控或其他控制程序'
        return ''

    def enable(self, request, response):
        error = self.health(require_client=False) if request.data else ''
        self.enabled = request.data and not error
        if self.enabled:
            self.client_at = time.monotonic()
        self.command_at = 0.0
        self.command = Twist()
        response.success = not error
        response.message = error or ('导航输出已启用' if self.enabled else '导航输出已锁定停车')
        if not self.enabled:
            self.output.publish(Twist())
        return response

    def velocity(self, msg):
        if not self.enabled or self.waiting:
            return
        if not all(math.isfinite(v) for v in (msg.linear.x, msg.linear.y, msg.linear.z,
                                              msg.angular.x, msg.angular.y, msg.angular.z)):
            self.enabled = False
            return
        self.command = Twist()
        self.command.linear.x = max(0.0, min(0.10, msg.linear.x))
        self.command.angular.z = max(-0.4, min(0.4, msg.angular.z))
        self.command_at = time.monotonic()

    def wait_status(self, msg):
        waiting = any(item.status in (1, 2) for item in msg.status_list)
        if waiting != self.waiting:
            self.waiting = waiting
            self.command, self.command_at = Twist(), 0.0
            self.output.publish(Twist())

    def tick(self):
        if self.enabled:
            error = self.health()
            if error:
                self.enabled = False
                self.get_logger().error(f'{error}；已锁定停车，请排查后重新发起导航。')
        moving = self.enabled and not self.waiting and time.monotonic()-self.command_at <= 0.3
        self.output.publish(self.command if moving else Twist())
        self.status.publish(Bool(data=self.enabled))


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = VelocityGuard()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        for _ in range(3):
            node.output.publish(Twist())
            time.sleep(0.05)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
