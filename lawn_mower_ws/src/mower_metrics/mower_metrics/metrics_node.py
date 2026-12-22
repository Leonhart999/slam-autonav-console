"""Collect mission metrics and emit reports on terminal states."""

import rclpy
from mower_interfaces.msg import (
    CoverageStatus,
    MissionMetrics,
    MissionStatus,
)
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool

from mower_metrics.accumulator import MetricsAccumulator
from mower_metrics.report_writer import write_reports


TERMINAL_STATES = {'COMPLETED', 'CANCELED', 'ABORTED'}


class MetricsNode(Node):
    def __init__(self):
        super().__init__('mower_metrics')
        self.declare_parameter('report_directory', '/tmp/mower_reports')
        self.declare_parameter('software_version', '0.5.0')
        self.accumulator = MetricsAccumulator()
        self.active_task_id = ''
        self.exported_tasks = set()
        self.battery = 1.0
        self.coverage = CoverageStatus()
        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.metrics_pub = self.create_publisher(
            MissionMetrics, '/mower/mission_metrics', latched_qos
        )
        self.create_subscription(
            MissionStatus,
            '/mower/mission_status',
            self.on_status,
            latched_qos,
        )
        self.create_subscription(Odometry, '/odom', self.on_odometry, 10)
        self.create_subscription(
            BatteryState, '/battery_state', self.on_battery, 10
        )
        self.create_subscription(
            CoverageStatus, '/mower/coverage_status', self.on_coverage, 10
        )
        self.create_subscription(
            Bool, '/mower/blade_enabled', self.on_blade, 10
        )
        self.get_logger().info('Mower mission metrics ready')

    def on_status(self, message):
        if not message.task_id:
            return
        if message.task_id != self.active_task_id:
            self.active_task_id = message.task_id
            self.accumulator.reset(
                message.task_id,
                message.lawn_id,
                self.battery,
                str(self.get_parameter('software_version').value),
            )
        if (
            message.state in TERMINAL_STATES
            and message.task_id not in self.exported_tasks
        ):
            summary = self.accumulator.finalize(
                message.state,
                self.battery,
                float(self.coverage.coverage_ratio),
                float(self.coverage.missed_ratio),
                float(self.coverage.repeated_coverage_ratio),
                int(message.pause_count),
                int(message.return_count),
                int(message.replan_count),
                int(message.recovery_count),
                int(message.obstacle_stop_count),
                int(message.skipped_segment_count),
                float(message.blocked_duration),
                message.message if message.state != 'COMPLETED' else '',
            )
            json_path, markdown_path = write_reports(
                summary, self.get_parameter('report_directory').value
            )
            self._publish_summary(summary, json_path, markdown_path)
            self.exported_tasks.add(message.task_id)
            self.get_logger().info(
                f'mission evidence written to {json_path}'
            )

    def on_odometry(self, message):
        if not self.active_task_id:
            return
        self.accumulator.add_pose(
            float(message.pose.pose.position.x),
            float(message.pose.pose.position.y),
        )

    def on_battery(self, message):
        self.battery = float(message.percentage)
        if self.active_task_id:
            self.accumulator.add_battery(self.battery)

    def on_coverage(self, message):
        self.coverage = message

    def on_blade(self, message):
        if self.active_task_id:
            self.accumulator.set_blade(message.data)

    def _publish_summary(self, summary, json_path, markdown_path):
        message = MissionMetrics()
        message.stamp = self.get_clock().now().to_msg()
        message.task_id = summary.task_id
        message.lawn_id = summary.lawn_id
        message.software_version = summary.software_version
        message.final_state = summary.final_state
        message.started_at = summary.started_at
        message.ended_at = summary.ended_at
        message.duration_sec = summary.duration_sec
        message.traveled_distance = summary.traveled_distance
        message.blade_work_time = summary.blade_work_time
        message.initial_battery = summary.initial_battery
        message.final_battery = summary.final_battery
        message.energy_consumed = summary.energy_consumed
        message.coverage_ratio = summary.coverage_ratio
        message.missed_ratio = summary.missed_ratio
        message.repeated_coverage_ratio = summary.repeated_coverage_ratio
        message.pause_count = summary.pause_count
        message.return_count = summary.return_count
        message.replan_count = summary.replan_count
        message.recovery_count = summary.recovery_count
        message.obstacle_stop_count = summary.obstacle_stop_count
        message.skipped_segment_count = summary.skipped_segment_count
        message.blocked_duration = summary.blocked_duration
        message.stop_reason = summary.stop_reason
        message.json_report_path = json_path
        message.markdown_report_path = markdown_path
        self.metrics_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = MetricsNode()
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
