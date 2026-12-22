"""Publish process metrics and capture versioned configuration snapshots."""

from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import resource

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from warehouse_robot_interfaces.msg import (
    ConfigurationSnapshot,
    HardwareStatus,
    LocalizationStatus,
    SystemMetrics,
)
from warehouse_robot_interfaces.srv import CaptureConfiguration

from warehouse_robot_diagnostics.snapshot import build_snapshot, write_snapshot


class DiagnosticsNode(Node):
    """Collect a minimal environment fingerprint without secret values."""

    def __init__(self):
        super().__init__('warehouse_diagnostics')
        self.declare_parameter(
            'output_directory', '/tmp/warehouse_robot_reports/configuration'
        )
        self.declare_parameter('workspace_root', os.getcwd())
        self.declare_parameter('profile_file', '')
        self.declare_parameter('configuration_files', [''])
        self.declare_parameter('publish_rate_hz', 1.0)
        self.declare_parameter('capture_on_startup', True)
        rate = float(self.get_parameter('publish_rate_hz').value)
        if rate <= 0.0:
            raise ValueError('publish_rate_hz must be positive')
        try:
            self.software_version = version('warehouse_robot_diagnostics')
        except PackageNotFoundError:
            self.software_version = 'development'
        self.run_mode = 'unknown'
        self.profile_name = 'unknown'
        self.profile_metadata = {}
        self.map_id = 'unknown'
        self.map_checksum = 'unknown'
        self.last_publish_time = None

        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.snapshot_pub = self.create_publisher(
            ConfigurationSnapshot,
            '/warehouse/configuration_snapshot',
            qos,
        )
        self.metrics_pub = self.create_publisher(
            SystemMetrics, '/warehouse/system_metrics', 10
        )
        self.create_subscription(
            HardwareStatus,
            '/warehouse/hardware_status',
            self.on_hardware,
            qos,
        )
        self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self.on_localization,
            qos,
        )
        self.create_service(
            CaptureConfiguration,
            '/warehouse/configuration/capture',
            self.capture,
        )
        self.create_timer(1.0 / rate, self.publish_metrics)
        self.startup_snapshot_captured = False
        self.create_timer(1.0, self.capture_startup_configuration)
        self.get_logger().info('Configuration and system diagnostics ready')

    def on_hardware(self, message):
        self.run_mode = message.mode_label or 'unknown'
        self.profile_name = message.profile_name or 'unknown'

    def on_localization(self, message):
        self.map_id = message.map_id or 'unknown'
        self.map_checksum = message.map_checksum or 'unknown'

    def _profile_metadata(self):
        profile_file = str(self.get_parameter('profile_file').value)
        if not profile_file or not Path(profile_file).is_file():
            return self.profile_metadata
        try:
            import yaml

            data = yaml.safe_load(
                Path(profile_file).read_text(encoding='utf-8')
            )
            return dict((data or {}).get('hardware', {}))
        except (OSError, ValueError):
            return self.profile_metadata

    def capture(self, request, response):
        output = request.output_dir or str(
            self.get_parameter('output_directory').value
        )
        config_files = [
            str(item)
            for item in self.get_parameter('configuration_files').value
            if str(item)
        ]
        profile_file = str(self.get_parameter('profile_file').value)
        if profile_file:
            config_files.append(profile_file)
        try:
            snapshot = build_snapshot(
                self.software_version,
                str(self.get_parameter('workspace_root').value),
                self.run_mode,
                self.profile_name,
                self._profile_metadata(),
                self.map_id,
                self.map_checksum,
                config_files,
                request.reason,
            )
            path = write_snapshot(snapshot, output)
            response.success = True
            response.snapshot_id = snapshot['snapshot_id']
            response.snapshot_path = path
            response.configuration_checksum = snapshot[
                'configuration_checksum'
            ]
            response.message = 'configuration snapshot captured'
            self._publish_snapshot(snapshot, path)
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
            response.success = False
            response.message = str(error)
        return response

    def capture_startup_configuration(self):
        if (
            self.startup_snapshot_captured
            or not bool(self.get_parameter('capture_on_startup').value)
            or self.run_mode == 'unknown'
            or self.map_id == 'unknown'
        ):
            return
        request = CaptureConfiguration.Request(
            reason='startup', output_dir=''
        )
        response = CaptureConfiguration.Response()
        self.capture(request, response)
        if response.success:
            self.startup_snapshot_captured = True
            self.get_logger().info(
                f'Startup configuration captured: {response.snapshot_id}'
            )

    def _publish_snapshot(self, snapshot, path):
        message = ConfigurationSnapshot()
        message.snapshot_id = snapshot['snapshot_id']
        message.schema_version = snapshot['schema_version']
        message.software_version = snapshot['software']['version']
        message.git_commit = snapshot['software']['git_commit']
        message.run_mode = snapshot['runtime']['mode']
        message.profile_name = snapshot['runtime']['profile_name']
        message.map_id = snapshot['map']['id']
        message.map_checksum = snapshot['map']['sha256']
        message.configuration_checksum = snapshot[
            'configuration_checksum'
        ]
        message.snapshot_path = path
        message.stamp = self.get_clock().now().to_msg()
        self.snapshot_pub.publish(message)

    def publish_metrics(self):
        now = self.get_clock().now().nanoseconds / 1_000_000_000
        frequency = 0.0
        if self.last_publish_time is not None and now > self.last_publish_time:
            frequency = 1.0 / (now - self.last_publish_time)
        self.last_publish_time = now
        usage = resource.getrusage(resource.RUSAGE_SELF)
        message = SystemMetrics()
        message.node_name = self.get_name()
        message.process_cpu_sec = usage.ru_utime + usage.ru_stime
        message.resident_memory_mib = usage.ru_maxrss / 1024.0
        message.publish_frequency_hz = frequency
        message.stamp = self.get_clock().now().to_msg()
        self.metrics_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = DiagnosticsNode()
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
