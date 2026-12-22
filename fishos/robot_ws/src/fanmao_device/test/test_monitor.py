import array
import json
import math
import os
import time
import unittest
import subprocess
import selectors
import tempfile
from pathlib import Path
from unittest.mock import patch

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from example_interfaces.srv import Trigger
from example_interfaces.action import Fibonacci

from fanmao_device.monitor import Monitor, bounded_message


class MonitorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # These tests run in tools/test-python.sh's localhost-only Domain 187.
        if os.environ.get('ROS_LOCALHOST_ONLY') != '1' or os.environ.get('ROS_DOMAIN_ID') != '187':
            raise unittest.SkipTest('Requires isolated localhost Domain 187')
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        with patch.object(Monitor, 'read_input'):
            self.monitor = Monitor()
        self.device = Node('monitor_test_device')
        self.publisher = self.device.create_publisher(LaserScan, '/monitor_test_scan', qos_profile_sensor_data)
        self.service = self.device.create_service(Trigger, '/monitor_test_service', lambda req, res: res)
        self.action = ActionServer(self.device, Fibonacci, '/monitor_test_action', execute_callback=lambda goal: Fibonacci.Result())

    def tearDown(self):
        self.action.destroy()
        self.device.destroy_node()
        self.monitor.select(None)
        self.monitor.destroy_node()

    def discover(self):
        deadline = time.monotonic()+5
        while time.monotonic() < deadline:
            rclpy.spin_once(self.monitor, timeout_sec=.02)
            self.monitor.refresh()
            if any(item['name'] == '/monitor_test_action' and item['kind'] == 'action' for item in self.monitor.resources):
                return
        self.fail('Synthetic ROS resources were not discovered')

    def test_graph_details_qos_and_read_only_interfaces(self):
        self.discover()
        for kind, name in [('topic', '/monitor_test_scan'), ('service', '/monitor_test_service'), ('action', '/monitor_test_action')]:
            self.monitor.select(dict(kind=kind, name=name))
            detail = self.monitor.detail()
            self.assertEqual(detail['error'], '')
            self.assertTrue(any(item['node'] == '/monitor_test_device' for item in detail['endpoints']))
            if kind == 'topic':
                endpoint = next(item for item in detail['endpoints'] if item['role'] == '发布者')
                self.assertEqual(endpoint['qos']['reliability'], 'BEST_EFFORT')
        self.monitor.select(dict(kind='node', name='/monitor_test_device'))
        relations = self.monitor.detail()['relations']
        self.assertTrue(any(item['name'] == '/monitor_test_action' for item in relations))
        # The observer contributes no publishing or callable control endpoints.
        self.assertTrue(all(name == '/parameter_events' for name, _ in
                            self.monitor.get_publisher_names_and_types_by_node(self.monitor.get_name(), '/')))
        self.assertEqual(self.monitor.get_client_names_and_types_by_node(self.monitor.get_name(), '/'), [])

    def test_on_demand_subscription_and_stale_sample(self):
        self.discover()
        self.assertEqual(self.monitor.count_subscribers('/monitor_test_scan'), 0)
        self.monitor.select(dict(kind='topic', name='/monitor_test_scan'))
        deadline = time.monotonic()+5
        message = LaserScan()
        message.ranges = [1.0, math.inf, math.nan]*240
        while self.monitor.count < 3 and time.monotonic() < deadline:
            self.publisher.publish(message)
            rclpy.spin_once(self.monitor, timeout_sec=.05)
        sample = self.monitor.snapshot()['sample']
        self.assertGreaterEqual(sample['count'], 3)
        self.assertEqual(sample['message']['ranges']['length'], 720)
        self.assertTrue(sample['message']['ranges']['truncated'])
        json.dumps(sample, allow_nan=False)
        self.monitor.received_mono -= 4
        self.monitor.arrivals.clear()
        sample = self.monitor.snapshot()['sample']
        self.assertGreater(sample['ageMs'], 3000)
        self.assertEqual(sample['hz'], 0)
        self.monitor.select(dict(kind='service', name='/monitor_test_service'))
        self.assertIsNone(self.monitor.subscription)
        self.assertIsNone(self.monitor.snapshot()['sample'])

    def test_missing_type_and_ambiguous_type_are_explicit(self):
        for types, expected in [(['missing_package/msg/Unknown'], '消息类型'), (['std_msgs/msg/String', 'std_msgs/msg/Bool'], '多个消息类型')]:
            self.monitor.select(None)
            self.monitor.resources = [dict(kind='topic', name='/bad_type', types=types)]
            self.monitor.select(dict(kind='topic', name='/bad_type'))
            self.assertIn(expected, self.monitor.sample_error)
            self.assertIsNone(self.monitor.subscription)

    def test_large_arrays_nonfinite_and_recursive_values_are_bounded(self):
        value = bounded_message(array.array('B', [10])*5_000_000)
        self.assertEqual(len(value['items']), 16)
        self.assertEqual(value['length'], 5_000_000)
        nested = {'long': 'a'*10000, 'nan': math.nan}
        nested['loop'] = nested
        self.assertLess(len(json.dumps(bounded_message(nested), allow_nan=False)), 10000)

    def test_launcher_domain_protocol_and_eof_cleanup(self):
        root = Path(__file__).resolve().parents[4]
        with tempfile.TemporaryDirectory() as folder:
            workspace = Path(folder)
            (workspace/'bin').mkdir()
            (workspace/'bin/env.sh').write_text(
                'source /opt/ros/humble/setup.bash\n'
                'export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1 FISHBOT_DOMAIN_ID=187\n')
            env = dict(os.environ, FISHBOT_DESKTOP_WS=str(workspace))
            with (workspace/'stderr.log').open('w+') as errors:
                child = subprocess.Popen(['bash', str(root/'tools/run-monitor.sh')], env=env,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors, text=True)
                selector = selectors.DefaultSelector()
                selector.register(child.stdout, selectors.EVENT_READ)
                try:
                    child.stdin.write(json.dumps(dict(id=1, method='snapshot', selection=None, refresh=True))+'\n')
                    child.stdin.flush()
                    self.assertTrue(selector.select(timeout=8), 'Worker did not return a snapshot')
                    result = json.loads(child.stdout.readline())
                    self.assertEqual(result['id'], 1)
                    self.assertEqual(result['result']['domainId'], 187)
                    self.assertEqual(result['result']['error'], '')
                    self.assertIn('resources', result['result'])
                    child.stdin.close()
                    self.assertEqual(child.wait(timeout=5), 0)
                finally:
                    selector.close()
                    if child.poll() is None:
                        child.kill()
                        child.wait(timeout=3)
                    child.stdout.close()
                    if not child.stdin.closed: child.stdin.close()


if __name__ == '__main__':
    unittest.main()
