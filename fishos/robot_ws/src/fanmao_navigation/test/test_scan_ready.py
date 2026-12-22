"""Scan/TF ordering regression; no ROS graph or motion output."""
from collections import deque
from types import SimpleNamespace as NS
import time
import unittest

from rclpy.time import Time
from rclpy.clock import ClockType
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

from fanmao_navigation.scan_ready import ScanReady
from fanmao_navigation.velocity_guard import VelocityGuard


class ScanReadyTests(unittest.TestCase):
    def relay(self, frames):
        relay = ScanReady.__new__(ScanReady)
        now = time.time()
        relay.get_clock = lambda: NS(now=lambda: Time(nanoseconds=int(now*1e9), clock_type=ClockType.ROS_TIME))
        relay.frames, relay.pending = frames, deque(maxlen=20)
        relay.last_warning, relay.blocked = 0., False
        published, warnings = [], []
        relay.output = NS(publish=published.append, topic_name='/test/scan')
        relay.get_logger = lambda: NS(warn=warnings.append, info=lambda text: None)
        relay.buffer = NS(can_transform=lambda frame, source, stamp: frame == 'odom')
        msg = LaserScan()
        msg.header.frame_id = 'laser_frame'
        msg.header.stamp = Time(nanoseconds=int((now-.2)*1e9)).to_msg()
        msg.time_increment = .001
        msg.ranges = [1.]*100
        relay.receive(msg)
        return relay, msg, published, warnings

    def test_localization_bootstraps_without_map_and_preserves_full_scan(self):
        relay, msg, output, _ = self.relay(['odom'])
        original = msg.header.stamp.sec, msg.header.stamp.nanosec, list(msg.ranges)
        relay.publish_ready()
        self.assertEqual(output, [msg])
        self.assertEqual(original, (msg.header.stamp.sec, msg.header.stamp.nanosec, list(msg.ranges)))
        self.assertFalse(relay.pending)

    def test_navigation_waits_for_scan_end_tf_then_recovers(self):
        relay, msg, output, _ = self.relay(['map', 'odom'])
        relay.publish_ready()
        self.assertEqual(output, [])
        end_ns = Time.from_msg(msg.header.stamp).nanoseconds+int(.099*1e9)
        relay.buffer.can_transform = lambda frame, source, stamp: stamp.nanoseconds < end_ns
        relay.publish_ready()
        self.assertEqual(output, [], 'Start TF alone is insufficient for a full scan')
        relay.buffer.can_transform = lambda *args: True
        relay.publish_ready()
        self.assertEqual(output, [msg])

    def test_stale_future_and_missing_tf_never_publish(self):
        for delta in (-2., 2.):
            relay, msg, output, warnings = self.relay(['odom'])
            msg.header.stamp = Time(nanoseconds=int((time.time()+delta)*1e9)).to_msg()
            relay.publish_ready()
            self.assertEqual(output, [])
            self.assertTrue(warnings)
        relay, msg, output, warnings = self.relay(['map', 'odom'])
        relay.pending = deque([(time.monotonic()-.35, msg)], maxlen=20)
        relay.publish_ready()
        self.assertEqual(output, [])
        self.assertTrue(any('map' in text for text in warnings))

    def test_wait_guard_discards_previous_and_inflight_commands(self):
        guard = VelocityGuard.__new__(VelocityGuard)
        guard.enabled, guard.waiting = True, False
        output = []
        guard.output = NS(publish=output.append)
        command = Twist()
        command.linear.x = .1
        guard.velocity(command)
        self.assertGreater(guard.command.linear.x, 0)
        guard.wait_status(NS(status_list=[NS(status=2)]))
        guard.velocity(command)
        self.assertEqual(guard.command.linear.x, 0)
        self.assertEqual(output[-1].linear.x, 0)
        guard.wait_status(NS(status_list=[NS(status=4)]))
        self.assertEqual(guard.command_at, 0, 'Wait completion never replays an earlier command')
        self.assertEqual(guard.command.linear.x, 0)
        guard.velocity(command)
        self.assertGreater(guard.command.linear.x, 0, 'Only a new path-following command can move')


if __name__ == '__main__': unittest.main()
