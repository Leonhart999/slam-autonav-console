"""ROS 2 service wrapper around the deterministic coverage planner."""

import math

import rclpy
from geometry_msgs.msg import PoseStamped
from mower_interfaces.srv import PlanCoverage
from nav_msgs.msg import Path
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy

from mower_coverage_planner.geometry import plan_rectangle


class CoveragePlannerNode(Node):
    """Serve rectangular coverage plans."""

    def __init__(self):
        super().__init__('mower_coverage_planner')
        self.declare_parameter('frame_id', 'map')
        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.path_pub = self.create_publisher(
            Path, '/mower/coverage_plan', latched_qos
        )
        self.service = self.create_service(
            PlanCoverage, '/mower/plan_coverage', self.plan_coverage
        )
        self.get_logger().info('Coverage planner ready')

    def plan_coverage(self, request, response):
        """Validate a request and return a nav_msgs Path."""
        try:
            plan = plan_rectangle(
                request.min_x,
                request.min_y,
                request.max_x,
                request.max_y,
                request.cutting_width,
                request.overlap_ratio,
                request.safety_margin,
                request.sweep_angle,
            )
        except ValueError as error:
            response.success = False
            response.message = str(error)
            return response

        stamp = self.get_clock().now().to_msg()
        frame_id = str(self.get_parameter('frame_id').value)
        path = Path()
        path.header.stamp = stamp
        path.header.frame_id = frame_id
        for point in plan.points:
            pose = PoseStamped()
            pose.header = path.header
            pose.pose.position.x = point.x
            pose.pose.position.y = point.y
            pose.pose.orientation.z = math.sin(point.yaw / 2.0)
            pose.pose.orientation.w = math.cos(point.yaw / 2.0)
            path.poses.append(pose)

        response.success = True
        response.path = path
        response.lane_count = plan.lane_count
        response.estimated_distance = plan.estimated_distance
        response.message = f'generated {plan.lane_count} coverage lanes'
        self.path_pub.publish(path)
        return response


def main(args=None):
    rclpy.init(args=args)
    node = CoveragePlannerNode()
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
