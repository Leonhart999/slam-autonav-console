"""Run the release scenario suite through one long-lived action client."""

import argparse

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from warehouse_robot_interfaces.action import RunScenario


DEFAULT_SCENARIOS = (
    'baseline.yaml',
    'low_battery.yaml',
    'mixed_traffic.yaml',
    'aisle_blocked.yaml',
    'station_occupied.yaml',
)


def main(args=None):
    parser = argparse.ArgumentParser(description='Run the 0.5.0 scenario suite')
    parser.add_argument('scenarios', nargs='*', default=DEFAULT_SCENARIOS)
    parser.add_argument('--result-dir', default='')
    parser.add_argument('--repeats', type=int, default=1)
    parser.add_argument(
        '--keep-going',
        action='store_true',
        help='Continue after a failed or rejected scenario',
    )
    parsed, ros_args = parser.parse_known_args(args)
    rclpy.init(args=ros_args)
    node = Node('warehouse_scenario_suite_cli')
    client = ActionClient(node, RunScenario, '/warehouse/run_scenario')
    if not client.wait_for_server(timeout_sec=20.0):
        node.get_logger().error('scenario runner is not ready')
        node.destroy_node()
        rclpy.shutdown()
        return 2

    failures = []
    for scenario in parsed.scenarios:
        print(f'RUN {scenario}')
        goal = RunScenario.Goal()
        goal.scenario_file = scenario
        goal.result_dir = parsed.result_dir
        goal.repeats = max(parsed.repeats, 1)
        send_future = client.send_goal_async(goal)
        rclpy.spin_until_future_complete(node, send_future)
        handle = send_future.result()
        if handle is None or not handle.accepted:
            failures.append(f'{scenario}: goal rejected')
        else:
            result_future = handle.get_result_async()
            rclpy.spin_until_future_complete(node, result_future)
            result = result_future.result().result
            print(result.message)
            if result.report_path:
                print(result.report_path)
            if not result.success:
                failures.append(f'{scenario}: {result.message}')
        if failures and not parsed.keep_going:
            break

    if failures:
        for failure in failures:
            node.get_logger().error(failure)
    else:
        print(f'PASS: {len(parsed.scenarios)} scenario(s)')
    node.destroy_node()
    rclpy.shutdown()
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
