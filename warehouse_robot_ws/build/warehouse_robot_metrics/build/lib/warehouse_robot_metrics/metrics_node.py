"""Collect structured mission evidence and export branded reports."""

from datetime import datetime
import json
from pathlib import Path

from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String
from warehouse_robot_interfaces.msg import (
    ConfigurationSnapshot,
    HardwareStatus,
    LocalizationStatus,
    MissionMetrics,
    MissionStatus,
    RecoveryStatus,
    SafetyStatus,
    TransportFaultStatus,
)
from warehouse_robot_interfaces.srv import ExportReport

from warehouse_robot_metrics.accumulator import MissionAccumulator


TERMINAL_STATES = {'COMPLETED', 'CANCELED', 'FAILED', 'REJECTED'}


class MetricsNode(Node):
    """Produce JSONL evidence, ROS metrics and Markdown reports."""

    def __init__(self):
        super().__init__('warehouse_metrics')
        self.declare_parameter('output_directory', '/tmp/warehouse_robot_reports')
        self.declare_parameter('configuration_id', 'warehouse-nav2-v0.5.0')
        self.output_directory = Path(
            str(self.get_parameter('output_directory').value)
        )
        self.accumulator = MissionAccumulator()
        self.scenario_name = 'unknown'
        self.map_id = 'unknown'
        self.map_checksum = 'unknown'
        self.records = []
        self.last_terminal_key = None
        self.configuration_id = str(
            self.get_parameter('configuration_id').value
        )
        self.configuration_checksum = 'unknown'
        self.run_mode = 'unknown'
        self.hardware_profile = 'unknown'
        self.recovery_events = set()
        self.recovery_count = 0
        self.fault_seed = 0
        self.transport_dropped_count = 0

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )

        self.metrics_pub = self.create_publisher(
            MissionMetrics, '/warehouse/mission_metrics', 10
        )
        self.create_subscription(
            MissionStatus, '/warehouse/mission_status', self.on_mission, 10
        )
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.create_subscription(
            SafetyStatus, '/warehouse/safety_status', self.on_safety, 10
        )
        self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self.on_localization,
            10,
        )
        self.create_subscription(
            String, '/simulation/scenario_state', self.on_scenario, 10
        )
        self.create_subscription(
            ConfigurationSnapshot,
            '/warehouse/configuration_snapshot',
            self.on_configuration,
            latched_qos,
        )
        self.create_subscription(
            HardwareStatus,
            '/warehouse/hardware_status',
            self.on_hardware,
            latched_qos,
        )
        self.create_subscription(
            RecoveryStatus,
            '/warehouse/recovery_status',
            self.on_recovery,
            latched_qos,
        )
        self.create_subscription(
            TransportFaultStatus,
            '/warehouse/transport_fault_status',
            self.on_transport_fault,
            latched_qos,
        )
        self.create_service(
            ExportReport, '/warehouse/export_report', self.export_report
        )
        self.get_logger().info('Metrics and evidence collector ready')

    def _now(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000

    def on_scenario(self, message):
        self.scenario_name = message.data

    def on_localization(self, message):
        self.map_id = message.map_id or 'unknown'
        self.map_checksum = message.map_checksum or 'unknown'

    def on_configuration(self, message):
        self.configuration_id = message.snapshot_id or self.configuration_id
        self.configuration_checksum = (
            message.configuration_checksum or 'unknown'
        )

    def on_hardware(self, message):
        self.run_mode = message.mode_label or 'unknown'
        self.hardware_profile = message.profile_name or 'unknown'

    def on_recovery(self, message):
        if (
            not self.accumulator.active
            or message.state != RecoveryStatus.STATE_RUNNING
        ):
            return
        key = (message.mission_id, message.stage, int(message.attempt))
        if key not in self.recovery_events:
            self.recovery_events.add(key)
            self.recovery_count += 1

    def on_transport_fault(self, message):
        if not self.accumulator.active:
            return
        if message.active:
            self.fault_seed = int(message.seed)
        self.transport_dropped_count = max(
            self.transport_dropped_count, int(message.dropped_count)
        )

    def on_odom(self, message):
        self.accumulator.update_pose(
            message.pose.pose.position.x, message.pose.pose.position.y
        )

    def on_safety(self, message):
        self.accumulator.update_safety(message.reason)

    def on_mission(self, message):
        if (
            message.mission_id
            and message.state_label == 'RUNNING'
            and (
                not self.accumulator.active
                or self.accumulator.mission_id != message.mission_id
            )
        ):
            self.accumulator.start(
                message.mission_id,
                self._now(),
                self.scenario_name,
                self.map_id,
                self.map_checksum,
            )
            self.recovery_events = set()
            self.recovery_count = 0
            self.fault_seed = 0
            self.transport_dropped_count = 0
        self.accumulator.update_retry_count(message.retry_count)

        terminal_key = (message.mission_id, message.state_label)
        if (
            message.mission_id
            and message.state_label in TERMINAL_STATES
            and terminal_key != self.last_terminal_key
        ):
            if (
                self.accumulator.active
                and self.accumulator.mission_id == message.mission_id
            ):
                record = self.accumulator.finish(
                    self._now(), message.state_label, message.error_code
                )
            else:
                record = self._instant_terminal_record(message)
                self.recovery_count = 0
                self.fault_seed = 0
                self.transport_dropped_count = 0
            self._store_record(record, terminal_key)

    def _instant_terminal_record(self, message):
        """Record admission failures that never enter the running state."""
        return {
            'mission_id': message.mission_id,
            'final_state': message.state_label,
            'error_code': int(message.error_code),
            'duration_sec': 0.0,
            'distance_m': 0.0,
            'safety_event_count': 0,
            'retry_count': int(message.retry_count),
            'scenario_name': self.scenario_name,
            'map_id': self.map_id,
            'map_checksum': self.map_checksum,
        }

    def _store_record(self, record, terminal_key):
        record['configuration_id'] = self.configuration_id
        record['configuration_checksum'] = self.configuration_checksum
        record['run_mode'] = self.run_mode
        record['hardware_profile'] = self.hardware_profile
        record['recovery_count'] = self.recovery_count
        record['fault_seed'] = self.fault_seed
        record['transport_dropped_count'] = self.transport_dropped_count
        record['recorded_at'] = datetime.now().astimezone().isoformat()
        self.records.append(record)
        self.last_terminal_key = terminal_key
        self._publish_metric(record)
        self._append_jsonl(record)

    def _publish_metric(self, record):
        message = MissionMetrics()
        message.mission_id = record['mission_id']
        message.final_state = record['final_state']
        message.error_code = record['error_code']
        message.duration_sec = record['duration_sec']
        message.distance_m = record['distance_m']
        message.safety_event_count = record['safety_event_count']
        message.retry_count = record['retry_count']
        message.scenario_name = record['scenario_name']
        message.map_id = record['map_id']
        message.map_checksum = record['map_checksum']
        message.configuration_id = record['configuration_id']
        message.configuration_checksum = record['configuration_checksum']
        message.run_mode = record['run_mode']
        message.hardware_profile = record['hardware_profile']
        message.recovery_count = record['recovery_count']
        message.fault_seed = record['fault_seed']
        message.transport_dropped_count = record[
            'transport_dropped_count'
        ]
        message.stamp = self.get_clock().now().to_msg()
        self.metrics_pub.publish(message)

    def _append_jsonl(self, record):
        self.output_directory.mkdir(parents=True, exist_ok=True)
        with (self.output_directory / 'mission_metrics.jsonl').open(
            'a', encoding='utf-8'
        ) as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + '\n')

    def export_report(self, request, response):
        output = Path(request.output_dir) if request.output_dir else self.output_directory
        try:
            output.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().astimezone().strftime('%Y%m%d-%H%M%S')
            json_path = output / f'warehouse-report-{stamp}.json'
            report_path = output / f'warehouse-report-{stamp}.md'
            json_path.write_text(
                json.dumps(self.records, ensure_ascii=False, indent=2) + '\n',
                encoding='utf-8',
            )
            completed = sum(
                record['final_state'] == 'COMPLETED' for record in self.records
            )
            rate = completed / len(self.records) * 100.0 if self.records else 0.0
            lines = [
                '# 凡猫测试学院｜仓储移动机器人测试报告',
                '',
                f'- 生成时间：{datetime.now().astimezone().isoformat()}',
                f'- 样本数：{len(self.records)}',
                f'- 任务成功率：{rate:.1f}%',
                '',
                '| 任务 ID | 场景 | 地图 ID | 结果 | 错误码 | 耗时/s | 距离/m | 安全事件 | 重试 |',
                '|---|---|---|---|---:|---:|---:|---:|---:|',
            ]
            for record in self.records:
                lines.append(
                    f"| {record['mission_id']} | {record['scenario_name']} | "
                    f"{record['map_id']} | {record['final_state']} | "
                    f"{record['error_code']} | "
                    f"{record['duration_sec']:.2f} | {record['distance_m']:.2f} | "
                    f"{record['safety_event_count']} | {record['retry_count']} |"
                )
            report_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
            response.success = True
            response.report_path = str(report_path)
            response.message = f'JSON evidence: {json_path}'
        except OSError as error:
            response.success = False
            response.report_path = ''
            response.message = str(error)
        return response


def main(args=None):
    rclpy.init(args=args)
    node = MetricsNode()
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
