"""Capture one configuration evidence file from the running stack."""

import argparse

import rclpy
from rclpy.node import Node
from warehouse_robot_interfaces.srv import CaptureConfiguration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reason', default='manual')
    parser.add_argument('--output-dir', default='')
    args = parser.parse_args()
    rclpy.init()
    node = Node('capture_configuration_cli')
    try:
        client = node.create_client(
            CaptureConfiguration, '/warehouse/configuration/capture'
        )
        if not client.wait_for_service(timeout_sec=3.0):
            raise SystemExit('configuration capture service is unavailable')
        request = CaptureConfiguration.Request(
            reason=args.reason,
            output_dir=args.output_dir,
        )
        future = client.call_async(request)
        rclpy.spin_until_future_complete(node, future, timeout_sec=10.0)
        if not future.done():
            raise SystemExit('configuration capture timed out')
        response = future.result()
        print(response.snapshot_path if response.success else response.message)
        if not response.success:
            raise SystemExit(2)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
