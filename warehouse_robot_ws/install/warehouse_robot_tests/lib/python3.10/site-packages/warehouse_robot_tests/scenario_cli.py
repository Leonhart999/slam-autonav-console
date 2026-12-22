"""Command-line client for the RunScenario action."""

import argparse

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from warehouse_robot_interfaces.action import RunScenario


def main(args=None):
    parser = argparse.ArgumentParser(description='Run a warehouse YAML scenario')
    parser.add_argument('scenario_file', nargs='?')
    parser.add_argument(
        '--scenario',
        dest='scenario_option',
        help='Scenario YAML path or installed scenario name',
    )
    parser.add_argument('--result-dir', default='')
    parser.add_argument('--repeats', type=int, default=1)
    parsed, ros_args = parser.parse_known_args(args)
    scenario_file = parsed.scenario_option or parsed.scenario_file
    if not scenario_file:
        parser.error('a scenario file is required')
    rclpy.init(args=ros_args)
    node = Node('warehouse_scenario_cli')
    client = ActionClient(node, RunScenario, '/warehouse/run_scenario')
    if not client.wait_for_server(timeout_sec=15.0):
        node.get_logger().error('scenario runner is not ready')
        rclpy.shutdown()
        return 2
    goal = RunScenario.Goal()
    goal.scenario_file = scenario_file
    goal.result_dir = parsed.result_dir
    goal.repeats = max(parsed.repeats, 1)
    future = client.send_goal_async(
        goal,
        feedback_callback=lambda message: node.get_logger().info(
            f"{message.feedback.stage}: iteration={message.feedback.iteration} "
            f"progress={message.feedback.progress:.0%}"
        ),
    )
    rclpy.spin_until_future_complete(node, future)
    handle = future.result()
    if handle is None or not handle.accepted:
        node.get_logger().error('scenario goal rejected')
        rclpy.shutdown()
        return 2
    result_future = handle.get_result_async()
    rclpy.spin_until_future_complete(node, result_future)
    result = result_future.result().result
    print(result.message)
    if result.report_path:
        print(result.report_path)
    code = 0 if result.success else 1
    node.destroy_node()
    rclpy.shutdown()
    return code
