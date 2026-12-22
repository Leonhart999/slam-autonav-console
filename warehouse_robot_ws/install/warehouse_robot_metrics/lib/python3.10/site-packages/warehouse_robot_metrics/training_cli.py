"""Command-line client for the course training controller."""

import argparse
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import rclpy
from rclpy.node import Node
from warehouse_robot_interfaces.srv import ControlTraining

from warehouse_robot_metrics.training_model import load_experiments


COMMANDS = {
    'start': ControlTraining.Request.START,
    'step': ControlTraining.Request.COMPLETE_STEP,
    'evaluate': ControlTraining.Request.EVALUATE,
    'reset': ControlTraining.Request.RESET,
}


def main(args=None):
    parser = argparse.ArgumentParser(description='Control a training experiment')
    parser.add_argument('command', choices=['list', *COMMANDS])
    parser.add_argument('--experiment', default='')
    parser.add_argument('--student', default='')
    parser.add_argument('--batch', default='')
    parser.add_argument('--evidence', default='{}')
    parser.add_argument('--output-dir', default='')
    parsed, ros_args = parser.parse_known_args(args)
    if parsed.command == 'list':
        directory = Path(
            get_package_share_directory('warehouse_robot_tests')
        ) / 'training' / 'experiments'
        for experiment in load_experiments(directory).values():
            print(f'{experiment.experiment_id}\t{experiment.name}')
        return 0

    rclpy.init(args=ros_args)
    node = Node('warehouse_training_cli')
    client = node.create_client(
        ControlTraining, '/warehouse/control_training'
    )
    if not client.wait_for_service(timeout_sec=10.0):
        node.get_logger().error('training controller is not ready')
        node.destroy_node()
        rclpy.shutdown()
        return 2
    request = ControlTraining.Request()
    request.command = COMMANDS[parsed.command]
    request.experiment_id = parsed.experiment
    request.student_id = parsed.student
    request.class_batch = parsed.batch
    request.evidence_json = parsed.evidence
    request.output_dir = parsed.output_dir
    future = client.call_async(request)
    rclpy.spin_until_future_complete(node, future, timeout_sec=15.0)
    response = future.result()
    if response is None:
        node.get_logger().error('training request timed out')
        code = 2
    else:
        print(response.message)
        if response.result_path:
            print(response.result_path)
        code = 0 if response.accepted else 1
    node.destroy_node()
    rclpy.shutdown()
    return code


if __name__ == '__main__':
    raise SystemExit(main())
