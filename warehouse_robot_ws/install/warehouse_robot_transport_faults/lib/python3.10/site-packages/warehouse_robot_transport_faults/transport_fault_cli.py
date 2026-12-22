"""Apply or clear deterministic transport faults from the command line."""

import argparse

import rclpy
from rclpy.node import Node
from warehouse_robot_interfaces.srv import (
    ApplyTransportFault,
    ClearTransportFault,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='command', required=True)
    apply_parser = subparsers.add_parser('apply')
    apply_parser.add_argument('--target', required=True)
    apply_parser.add_argument('--fault', required=True)
    apply_parser.add_argument('--value', type=float, default=0.0)
    apply_parser.add_argument('--duration', type=float, default=0.0)
    apply_parser.add_argument('--seed', type=int, default=1)
    subparsers.add_parser('clear')
    args = parser.parse_args()

    rclpy.init()
    node = Node('transport_fault_control')
    try:
        if args.command == 'apply':
            client = node.create_client(
                ApplyTransportFault,
                '/warehouse/transport_fault/apply',
            )
            request = ApplyTransportFault.Request(
                target=args.target,
                fault_type=args.fault,
                value=args.value,
                duration_sec=args.duration,
                seed=max(args.seed, 0),
            )
        else:
            client = node.create_client(
                ClearTransportFault,
                '/warehouse/transport_fault/clear',
            )
            request = ClearTransportFault.Request()
        if not client.wait_for_service(timeout_sec=3.0):
            raise SystemExit('transport fault service is unavailable')
        future = client.call_async(request)
        rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
        if not future.done():
            raise SystemExit('transport fault service timed out')
        response = future.result()
        success = getattr(response, 'accepted', getattr(response, 'success', False))
        print(response.message)
        if not success:
            raise SystemExit(2)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
