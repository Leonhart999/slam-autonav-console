"""Launch-test the 0.4 unified SIL profile and transport safety path."""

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
from warehouse_robot_interfaces.msg import (
    HardwareStatus,
    LocalizationStatus,
    RecoveryStatus,
    SafetyStatus,
    TransportFaultStatus,
)
from warehouse_robot_interfaces.srv import (
    ApplyTransportFault,
    CaptureConfiguration,
)


def generate_test_description():
    share = get_package_share_directory('warehouse_robot_bringup')
    launch_file = os.path.join(
        share, 'launch', 'warehouse_robot.launch.py'
    )
    include = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(launch_file),
        launch_arguments={'rviz': 'false', 'panel': 'false'}.items(),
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


class TestUnifiedStack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node('warehouse_unified_stack_test')
        cls.navigation_ready = False
        cls.hardware_status = None
        cls.localization_status = None
        cls.transport_status = None
        cls.safety_status = None
        cls.recovery_status = None
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        cls.node.create_subscription(
            Bool,
            '/warehouse/navigation_ready',
            lambda message: setattr(
                cls, 'navigation_ready', bool(message.data)
            ),
            qos,
        )
        for message_type, topic, attribute in (
            (HardwareStatus, '/warehouse/hardware_status', 'hardware_status'),
            (
                LocalizationStatus,
                '/warehouse/localization_status',
                'localization_status',
            ),
            (
                TransportFaultStatus,
                '/warehouse/transport_fault_status',
                'transport_status',
            ),
            (RecoveryStatus, '/warehouse/recovery_status', 'recovery_status'),
        ):
            cls.node.create_subscription(
                message_type,
                topic,
                lambda message, name=attribute: setattr(cls, name, message),
                qos,
            )
        cls.node.create_subscription(
            SafetyStatus,
            '/warehouse/safety_status',
            lambda message: setattr(cls, 'safety_status', message),
            10,
        )

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def wait_for(cls, predicate, timeout=20.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(cls.node, timeout_sec=0.1)
            if predicate():
                return True
        return False

    @classmethod
    def call(cls, service_type, service_name, request, timeout=5.0):
        client = cls.node.create_client(service_type, service_name)
        if not client.wait_for_service(timeout_sec=timeout):
            return None
        future = client.call_async(request)
        deadline = time.monotonic() + timeout
        while not future.done() and time.monotonic() < deadline:
            rclpy.spin_once(cls.node, timeout_sec=0.1)
        return future.result() if future.done() else None

    def test_01_profile_and_navigation_are_ready(self):
        required_node_names = {
            'warehouse_transport_faults',
            'warehouse_hardware_status',
            'warehouse_diagnostics',
        }
        ready = self.wait_for(
            lambda: (
                self.navigation_ready
                and self.hardware_status is not None
                and self.hardware_status.ready
                and self.localization_status is not None
                and self.localization_status.localized
                and self.transport_status is not None
                and self.recovery_status is not None
                and required_node_names.issubset(
                    set(self.node.get_node_names())
                )
            ),
            timeout=25.0,
        )
        self.assertTrue(ready)
        self.assertEqual(self.hardware_status.mode_label, 'sil')
        self.assertEqual(
            self.hardware_status.profile_name, 'warehouse_sil_v1'
        )

    def test_02_scan_burst_drop_stops_and_recovers(self):
        request = ApplyTransportFault.Request(
            target='scan',
            fault_type='burst_drop',
            value=0.0,
            duration_sec=1.5,
            seed=42,
        )
        response = self.call(
            ApplyTransportFault,
            '/warehouse/transport_fault/apply',
            request,
        )
        self.assertIsNotNone(response)
        self.assertTrue(response.accepted, response.message)
        stopped = self.wait_for(
            lambda: (
                self.safety_status is not None
                and self.safety_status.reason == 'scan_stale'
                and not self.safety_status.command_allowed
            ),
            timeout=3.0,
        )
        self.assertTrue(stopped, self.safety_status)
        recovered = self.wait_for(
            lambda: (
                self.transport_status is not None
                and not self.transport_status.active
                and self.transport_status.dropped_count > 0
                and self.hardware_status is not None
                and self.hardware_status.ready
            ),
            timeout=5.0,
        )
        self.assertTrue(recovered)

    def test_03_invalid_scan_value_is_rejected_and_recovers(self):
        request = ApplyTransportFault.Request(
            target='scan',
            fault_type='invalid_value',
            value=0.0,
            duration_sec=1.0,
            seed=43,
        )
        response = self.call(
            ApplyTransportFault,
            '/warehouse/transport_fault/apply',
            request,
        )
        self.assertIsNotNone(response)
        self.assertTrue(response.accepted, response.message)
        self.assertTrue(self.wait_for(
            lambda: (
                self.safety_status is not None
                and self.safety_status.reason == 'scan_invalid_value'
            ),
            timeout=3.0,
        ))
        self.assertTrue(self.wait_for(
            lambda: (
                self.transport_status is not None
                and not self.transport_status.active
                and self.safety_status is not None
                and self.safety_status.reason != 'scan_invalid_value'
            ),
            timeout=4.0,
        ))

    def test_04_old_odom_timestamp_is_rejected(self):
        request = ApplyTransportFault.Request(
            target='odom',
            fault_type='past_stamp',
            value=2.0,
            duration_sec=1.0,
            seed=44,
        )
        response = self.call(
            ApplyTransportFault,
            '/warehouse/transport_fault/apply',
            request,
        )
        self.assertIsNotNone(response)
        self.assertTrue(response.accepted, response.message)
        self.assertTrue(self.wait_for(
            lambda: (
                self.safety_status is not None
                and self.safety_status.reason == 'odom_timestamp_stale'
            ),
            timeout=3.0,
        ))
        self.assertTrue(self.wait_for(
            lambda: (
                self.transport_status is not None
                and not self.transport_status.active
                and self.safety_status is not None
                and self.safety_status.reason != 'odom_timestamp_stale'
            ),
            timeout=4.0,
        ))

    def test_05_configuration_snapshot_is_captured(self):
        request = CaptureConfiguration.Request(
            reason='launch-test', output_dir='/tmp/warehouse_robot_040_launch_test'
        )
        response = self.call(
            CaptureConfiguration,
            '/warehouse/configuration/capture',
            request,
        )
        self.assertIsNotNone(response)
        self.assertTrue(response.success, response.message)
        self.assertTrue(response.snapshot_id.startswith('CFG-'))
        self.assertTrue(os.path.isfile(response.snapshot_path))
        self.assertEqual(len(response.configuration_checksum), 64)


@launch_testing.post_shutdown_test()
class TestUnifiedStackShutdown(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info)
