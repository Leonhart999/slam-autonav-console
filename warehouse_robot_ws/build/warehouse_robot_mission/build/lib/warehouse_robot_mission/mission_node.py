"""Warehouse transport mission implemented as a ROS 2 Action server."""

import math
import threading
import time

from geometry_msgs.msg import Pose2D, Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import String
from warehouse_robot_interfaces.action import ExecuteMission

from warehouse_robot_mission.controller import PlanarPose, WaypointController


class MissionNode(Node):
    """Execute pickup, drop-off and return-to-charger waypoints."""

    def __init__(self):
        super().__init__('warehouse_mission')
        self.declare_parameter('max_linear_speed', 0.5)
        self.declare_parameter('max_angular_speed', 1.2)
        self.declare_parameter('distance_tolerance', 0.08)
        self.declare_parameter('yaw_tolerance', 0.08)
        self.declare_parameter('waypoint_timeout_sec', 45.0)
        self.declare_parameter('low_battery_threshold', 0.15)
        self.declare_parameter('critical_battery_threshold', 0.05)

        self.controller = WaypointController(
            self.get_parameter('max_linear_speed').value,
            self.get_parameter('max_angular_speed').value,
            self.get_parameter('distance_tolerance').value,
            self.get_parameter('yaw_tolerance').value,
        )
        self.waypoint_timeout = float(
            self.get_parameter('waypoint_timeout_sec').value
        )
        self.low_battery_threshold = float(
            self.get_parameter('low_battery_threshold').value
        )
        self.critical_battery_threshold = float(
            self.get_parameter('critical_battery_threshold').value
        )

        self.callback_group = ReentrantCallbackGroup()
        self.pose_lock = threading.Lock()
        self.current_pose = None
        self.battery_percentage = 1.0
        self.busy = False
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel_nav', 10)
        self.state_pub = self.create_publisher(
            String, '/warehouse/mission_state', 10
        )
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.on_odometry,
            10,
            callback_group=self.callback_group,
        )
        self.battery_sub = self.create_subscription(
            BatteryState,
            '/battery_state',
            self.on_battery,
            10,
            callback_group=self.callback_group,
        )
        self.action_server = ActionServer(
            self,
            ExecuteMission,
            '/warehouse/execute_mission',
            execute_callback=self.execute,
            goal_callback=self.accept_goal,
            cancel_callback=self.accept_cancel,
            callback_group=self.callback_group,
        )
        self._publish_state('IDLE')
        self.get_logger().info('Warehouse mission Action server ready')

    def on_odometry(self, message):
        orientation = message.pose.pose.orientation
        yaw = 2.0 * math.atan2(orientation.z, orientation.w)
        with self.pose_lock:
            self.current_pose = PlanarPose(
                message.pose.pose.position.x,
                message.pose.pose.position.y,
                yaw,
            )

    def on_battery(self, message):
        self.battery_percentage = float(message.percentage)

    def accept_goal(self, goal_request):
        del goal_request
        with self.pose_lock:
            pose_ready = self.current_pose is not None
        if self.busy or not pose_ready:
            return GoalResponse.REJECT
        if self.battery_percentage <= self.low_battery_threshold:
            self.get_logger().warning('Mission rejected because battery is low')
            return GoalResponse.REJECT
        self.busy = True
        return GoalResponse.ACCEPT

    def accept_cancel(self, goal_handle):
        del goal_handle
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        request = goal_handle.request
        waypoints = [
            ('GO_PICKUP', request.pickup),
            ('GO_DROPOFF', request.dropoff),
            ('RETURN_CHARGER', request.charger),
        ]
        result = ExecuteMission.Result()
        try:
            for index, (stage, target) in enumerate(waypoints):
                if (
                    stage != 'RETURN_CHARGER'
                    and self.battery_percentage <= self.low_battery_threshold
                ):
                    self._publish_state('LOW_BATTERY_RETURN')
                    self._navigate(
                        goal_handle,
                        request.charger,
                        'LOW_BATTERY_RETURN',
                        index / len(waypoints),
                    )
                    goal_handle.abort()
                    result.success = False
                    result.final_state = 'LOW_BATTERY_RETURNED'
                    result.message = 'Mission diverted to charger'
                    return result

                reached, reason = self._navigate(
                    goal_handle,
                    target,
                    stage,
                    index / len(waypoints),
                )
                if not reached:
                    if reason == 'canceled':
                        goal_handle.canceled()
                        result.final_state = 'CANCELED'
                    else:
                        goal_handle.abort()
                        result.final_state = 'FAILED'
                    result.success = False
                    result.message = reason
                    self._publish_state(result.final_state)
                    return result
                time.sleep(0.3)

            self._stop()
            goal_handle.succeed()
            result.success = True
            result.final_state = 'COMPLETED'
            result.message = 'Pickup, drop-off and charger return completed'
            self._publish_state('COMPLETED')
            return result
        finally:
            self._stop()
            self.busy = False

    def _navigate(
        self, goal_handle, target_message, stage, base_progress
    ):
        target = PlanarPose(
            target_message.x, target_message.y, target_message.theta
        )
        self._publish_state(stage)
        start_time = self.get_clock().now()
        with self.pose_lock:
            start_pose = self.current_pose
        initial_distance = max(
            math.hypot(target.x - start_pose.x, target.y - start_pose.y),
            self.controller.distance_tolerance,
        )

        while rclpy.ok():
            if goal_handle.is_cancel_requested:
                self._stop()
                return False, 'canceled'
            if self.battery_percentage <= self.critical_battery_threshold:
                self._stop()
                return False, 'critical battery'
            elapsed = (
                self.get_clock().now() - start_time
            ).nanoseconds / 1_000_000_000
            if elapsed > self.waypoint_timeout:
                self._stop()
                return False, f'{stage} timed out'

            with self.pose_lock:
                pose = self.current_pose
            command = self.controller.compute(pose, target)
            velocity = Twist()
            velocity.linear.x = command.linear
            velocity.angular.z = command.angular
            self.cmd_pub.publish(velocity)

            feedback = ExecuteMission.Feedback()
            feedback.stage = stage
            stage_progress = 1.0 - min(
                command.distance / initial_distance, 1.0
            )
            feedback.progress = float(
                min(base_progress + stage_progress / 3.0, 1.0)
            )
            feedback.current_pose = Pose2D(
                x=pose.x, y=pose.y, theta=pose.yaw
            )
            goal_handle.publish_feedback(feedback)
            if command.reached:
                self._stop()
                return True, 'reached'
            time.sleep(0.05)
        return False, 'ROS shutdown'

    def _stop(self):
        self.cmd_pub.publish(Twist())

    def _publish_state(self, state):
        self.state_pub.publish(String(data=state))
        self.get_logger().info(f'Mission state: {state}')

    def destroy_node(self):
        self.action_server.destroy()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = MissionNode()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        if 'Unable to convert call argument to Python object' not in str(error):
            raise
    finally:
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
