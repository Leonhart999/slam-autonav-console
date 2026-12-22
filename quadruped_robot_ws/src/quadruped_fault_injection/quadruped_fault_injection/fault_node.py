"""ROS 2 service that publishes validated fault commands."""

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import FaultCommand
from quadruped_interfaces.srv import InjectFault
from .validation import validate_fault


class FaultNode(Node):
    def __init__(self):
        super().__init__("quadruped_fault_node")
        self.publisher = self.create_publisher(
            FaultCommand, "/quadruped/faults/command", 10
        )
        self.create_service(InjectFault, "/quadruped/faults/inject", self._inject)

    def _inject(self, request, response):
        valid, reason = validate_fault(request.fault_type, request.value, request.duration)
        response.accepted = valid
        response.message = reason
        if valid:
            message = FaultCommand()
            message.header.stamp = self.get_clock().now().to_msg()
            message.fault_type = request.fault_type
            message.value = float(request.value)
            message.duration = float(request.duration)
            self.publisher.publish(message)
        return response


def main(args=None):
    rclpy.init(args=args)
    node = FaultNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
