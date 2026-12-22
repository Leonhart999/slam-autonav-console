"""Relay original scans only after their map/odom transforms are available.

Some Humble MessageFilter versions stall when scan delivery wins the race with
odometry TF. Keep timestamps/ranges unchanged and bound the delivery delay.
"""
from collections import deque
import time
import math

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener


class ScanReady(Node):
    def __init__(self):
        super().__init__('fishos_scan_ready')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.pending = deque(maxlen=20)
        self.frames = self.declare_parameter('target_frames', ['map', 'odom']).value
        self.last_warning = 0.0
        self.blocked = False
        output_topic = self.declare_parameter('output_topic', '/fishos/scan_navigation').value
        self.output = self.create_publisher(LaserScan, output_topic, qos_profile_sensor_data)
        self.create_subscription(LaserScan, '/scan', self.receive, qos_profile_sensor_data)
        self.create_timer(0.02, self.publish_ready)

    def receive(self, msg):
        if msg.header.frame_id and math.isfinite(msg.time_increment) and msg.time_increment >= 0:
            self.pending.append((time.monotonic(), msg))

    def warn(self, reason):
        self.blocked = True
        if time.monotonic()-self.last_warning >= 5:
            self.last_warning = time.monotonic()
            self.get_logger().warn(f'雷达转发受阻（{self.output.topic_name}）：{reason}；不会使用过期扫描或修改时间戳')

    def publish_ready(self):
        now = self.get_clock().now()
        for index in range(len(self.pending)-1, -1, -1):
            arrival, msg = self.pending[index]
            stamp = Time.from_msg(msg.header.stamp)
            age = (now-stamp).nanoseconds/1e9
            if age > 0.5 or time.monotonic()-arrival > 0.5:
                self.warn('等待对应坐标变换超过 0.5 秒' if age <= 0.5 else '扫描时间戳已过期')
                del self.pending[index]
                continue
            if age < -0.1:
                self.warn('扫描时间戳超前，请检查设备时钟同步')
                del self.pending[index]
                continue
            # Allow RViz/Nav2 listeners to consume the same TF before the scan.
            if age < 0.15:
                continue
            end = stamp + Duration(seconds=max(0.05, msg.time_increment*max(0,len(msg.ranges)-1)))
            missing = [frame for frame in self.frames if not all(
                self.buffer.can_transform(frame, msg.header.frame_id, instant)
                for instant in (stamp,end))]
            if not missing:
                self.output.publish(msg)
                if self.blocked:
                    self.get_logger().info(f'雷达转发已恢复（{self.output.topic_name}）')
                    self.blocked = False
                for _ in range(index+1):
                    self.pending.popleft()
                break
            if time.monotonic()-arrival > 0.3:
                self.warn(f'缺少 {msg.header.frame_id} → {", ".join(missing)} 的扫描时刻坐标变换')


def main():
    rclpy.init()
    node = ScanReady()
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
