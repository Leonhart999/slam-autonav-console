"""Launch-testing smoke check for the complete headless 0.3.0 stack."""

import os
import time
import unittest

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
import launch_testing.asserts
import rclpy
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import Bool


def generate_test_description():
    share = get_package_share_directory('warehouse_robot_tests')
    launch_file = os.path.join(
        share, 'launch', 'warehouse_scenario.launch.py'
    )
    include = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(launch_file)
    )
    return (
        LaunchDescription([
            include,
            TimerAction(
                period=12.0,
                actions=[launch_testing.actions.ReadyToTest()],
            ),
        ]),
        {},
    )


class TestWarehouseStack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node('warehouse_stack_launch_test')
        cls.navigation_ready = False
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        cls.subscription = cls.node.create_subscription(
            Bool,
            '/warehouse/navigation_ready',
            lambda message: setattr(
                cls, 'navigation_ready', bool(message.data)
            ),
            qos,
        )

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def test_required_nodes_and_services_are_discoverable(self):
        deadline = time.monotonic() + 20.0
        names = set()
        services = set()
        required = {
            'map_server',
            'amcl',
            'localization_monitor',
            'collision_monitor',
            'warehouse_scenario_runner',
            'warehouse_metrics',
            'warehouse_training',
        }
        while time.monotonic() < deadline:
            rclpy.spin_once(self.node, timeout_sec=0.2)
            names = set(self.node.get_node_names())
            services = {
                name for name, _ in self.node.get_service_names_and_types()
            }
            if required.issubset(names) and self.navigation_ready:
                break
        self.assertTrue(required.issubset(names), names)
        self.assertTrue(self.navigation_ready, 'navigation lifecycle not active')
        self.assertIn('/warehouse/control_mission', services)
        self.assertIn('/warehouse/control_training', services)
        self.assertIn('/warehouse/export_report', services)
        self.assertIn('/simulation/reset', services)


@launch_testing.post_shutdown_test()
class TestWarehouseStackShutdown(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info)
