"""Warehouse mission Action server backed by Nav2 NavigateToPose."""

import math
import threading
import time
import uuid

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import Pose2D, PoseStamped
from nav2_msgs.action import NavigateToPose
from nav2_msgs.srv import ClearEntireCostmap
from nav_msgs.msg import OccupancyGrid, Odometry
import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import String
from warehouse_robot_interfaces.action import ExecuteMission
from warehouse_robot_interfaces.msg import (
    HardwareStatus,
    LocalizationStatus,
    MissionStatus,
    RecoveryStatus,
    SafetyStatus,
)
from warehouse_robot_interfaces.srv import ControlMission

from warehouse_robot_mission.map_validation import pose_has_clearance
from warehouse_robot_mission.mission_control import MissionControl
from warehouse_robot_mission.progress_monitor import MovementMonitor


STATE_VALUES = {
    'IDLE': MissionStatus.STATE_IDLE,
    'RUNNING': MissionStatus.STATE_RUNNING,
    'PAUSED': MissionStatus.STATE_PAUSED,
    'COMPLETED': MissionStatus.STATE_COMPLETED,
    'CANCELED': MissionStatus.STATE_CANCELED,
    'FAILED': MissionStatus.STATE_FAILED,
    'REJECTED': MissionStatus.STATE_REJECTED,
}


class Nav2MissionNode(Node):
    """Translate one warehouse mission into controllable Nav2 goals."""

    def __init__(self):
        super().__init__('warehouse_mission')
        self.declare_parameter('waypoint_timeout_sec', 90.0)
        self.declare_parameter('nav2_server_timeout_sec', 15.0)
        self.declare_parameter('low_battery_threshold', 0.15)
        self.declare_parameter('critical_battery_threshold', 0.05)
        self.declare_parameter('require_map_for_mission', True)
        self.declare_parameter('require_localization', False)
        self.declare_parameter('require_hardware', False)
        self.declare_parameter('goal_clearance_radius', 0.22)
        self.declare_parameter('occupied_threshold', 50)
        self.declare_parameter('stage_retry_count', 1)
        self.declare_parameter('progress_timeout_sec', 12.0)
        self.declare_parameter('minimum_progress_m', 0.15)
        self.declare_parameter('progress_goal_tolerance_m', 0.30)
        self.declare_parameter('map_topic', '/map')

        self.waypoint_timeout = float(
            self.get_parameter('waypoint_timeout_sec').value
        )
        self.nav2_server_timeout = float(
            self.get_parameter('nav2_server_timeout_sec').value
        )
        self.low_battery_threshold = float(
            self.get_parameter('low_battery_threshold').value
        )
        self.critical_battery_threshold = float(
            self.get_parameter('critical_battery_threshold').value
        )
        self.require_map_for_mission = bool(
            self.get_parameter('require_map_for_mission').value
        )
        self.require_localization = bool(
            self.get_parameter('require_localization').value
        )
        self.require_hardware = bool(
            self.get_parameter('require_hardware').value
        )
        self.goal_clearance_radius = float(
            self.get_parameter('goal_clearance_radius').value
        )
        self.occupied_threshold = int(
            self.get_parameter('occupied_threshold').value
        )
        self.stage_retry_count = int(
            self.get_parameter('stage_retry_count').value
        )
        self.progress_timeout = float(
            self.get_parameter('progress_timeout_sec').value
        )
        self.minimum_progress = float(
            self.get_parameter('minimum_progress_m').value
        )
        self.progress_goal_tolerance = float(
            self.get_parameter('progress_goal_tolerance_m').value
        )
        if self.progress_goal_tolerance <= 0.0:
            raise ValueError('progress_goal_tolerance_m must be positive')
        if self.stage_retry_count < 0:
            raise ValueError('stage_retry_count must not be negative')

        self.callback_group = ReentrantCallbackGroup()
        self.state_lock = threading.RLock()
        self.current_pose = None
        self.warehouse_map = None
        self.battery_percentage = 1.0
        self.localization_healthy = False
        self.hardware_ready = False
        self.safety_block_reason = None
        self.control = MissionControl()
        self.current_stage = 'IDLE'
        self.current_progress = 0.0
        self.last_feedback_time = 0.0

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.state_pub = self.create_publisher(
            String, '/warehouse/mission_state', 10
        )
        self.status_pub = self.create_publisher(
            MissionStatus, '/warehouse/mission_status', latched_qos
        )
        self.recovery_pub = self.create_publisher(
            RecoveryStatus, '/warehouse/recovery_status', latched_qos
        )
        self.create_subscription(
            Odometry,
            '/odom',
            self.on_odometry,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            BatteryState,
            '/battery_state',
            self.on_battery,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            OccupancyGrid,
            str(self.get_parameter('map_topic').value),
            self.on_map,
            latched_qos,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self.on_localization,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            SafetyStatus,
            '/warehouse/safety_status',
            self.on_safety,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            HardwareStatus,
            '/warehouse/hardware_status',
            self.on_hardware,
            10,
            callback_group=self.callback_group,
        )
        self.nav2_client = ActionClient(
            self,
            NavigateToPose,
            '/navigate_to_pose',
            callback_group=self.callback_group,
        )
        self.clear_local_costmap_client = self.create_client(
            ClearEntireCostmap,
            '/local_costmap/clear_entirely_local_costmap',
            callback_group=self.callback_group,
        )
        self.clear_global_costmap_client = self.create_client(
            ClearEntireCostmap,
            '/global_costmap/clear_entirely_global_costmap',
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
        self.control_service = self.create_service(
            ControlMission,
            '/warehouse/control_mission',
            self.control_mission,
            callback_group=self.callback_group,
        )
        self._publish_status('IDLE', 'IDLE', 0.0)
        self._publish_recovery(
            RecoveryStatus.STATE_IDLE, 'IDLE', 'IDLE', 0, 0, 'no recovery'
        )
        self.get_logger().info(
            'Nav2 mission server ready with mission IDs and pause/resume control'
        )

    def on_odometry(self, message):
        orientation = message.pose.pose.orientation
        yaw = 2.0 * math.atan2(orientation.z, orientation.w)
        with self.state_lock:
            self.current_pose = Pose2D(
                x=message.pose.pose.position.x,
                y=message.pose.pose.position.y,
                theta=yaw,
            )

    def on_battery(self, message):
        with self.state_lock:
            self.battery_percentage = float(message.percentage)

    def on_localization(self, message):
        with self.state_lock:
            self.localization_healthy = bool(message.localized)

    def on_safety(self, message):
        blocking = (
            message.latched
            or (
                not message.command_allowed
                and message.reason
                not in ('no_command', 'command_timeout', 'command_allowed')
            )
        )
        with self.state_lock:
            self.safety_block_reason = message.reason if blocking else None

    def on_hardware(self, message):
        with self.state_lock:
            self.hardware_ready = bool(message.ready)

    def on_map(self, message):
        expected_size = int(message.info.width) * int(message.info.height)
        if message.info.resolution <= 0.0 or len(message.data) != expected_size:
            self.get_logger().error('Ignoring invalid mission validation map')
            return
        with self.state_lock:
            self.warehouse_map = message

    def accept_goal(self, goal_request):
        request_id = f'M-{uuid.uuid4().hex[:12].upper()}'

        def reject(error_code, message):
            return self._reject(error_code, message, request_id)

        with self.state_lock:
            pose_ready = self.current_pose is not None
            map_message = self.warehouse_map
            battery_percentage = self.battery_percentage
            localized = self.localization_healthy
            hardware_ready = self.hardware_ready
            busy = self.control.active
        if busy:
            return reject(MissionStatus.ERROR_BUSY, 'mission already active')
        if not pose_ready:
            return reject(
                MissionStatus.ERROR_ODOMETRY_UNAVAILABLE,
                'odometry is not ready',
            )
        if battery_percentage <= self.low_battery_threshold:
            return reject(MissionStatus.ERROR_LOW_BATTERY, 'battery is low')
        if self.require_localization and not localized:
            return reject(
                MissionStatus.ERROR_LOCALIZATION_UNAVAILABLE,
                'localization is not healthy',
            )
        if self.require_hardware and not hardware_ready:
            return reject(
                MissionStatus.ERROR_HARDWARE_UNAVAILABLE,
                'hardware profile is not ready',
            )
        if map_message is None and self.require_map_for_mission:
            return reject(
                MissionStatus.ERROR_MAP_UNAVAILABLE, 'map is not ready'
            )
        if map_message is not None:
            for label, target in (
                ('pickup', goal_request.pickup),
                ('dropoff', goal_request.dropoff),
                ('charger', goal_request.charger),
            ):
                if not self._target_is_traversable(map_message, target):
                    return reject(
                        MissionStatus.ERROR_TARGET_INVALID,
                        f'{label} target is not traversable',
                    )
        if not self.nav2_client.wait_for_server(
            timeout_sec=self.nav2_server_timeout
        ):
            return reject(
                MissionStatus.ERROR_NAV2_UNAVAILABLE, 'Nav2 is not ready'
            )

        with self.state_lock:
            decision = self.control.start(request_id)
        if not decision.accepted:
            return reject(MissionStatus.ERROR_BUSY, decision.message)
        self._publish_status('RUNNING', 'ACCEPTED', 0.0)
        return GoalResponse.ACCEPT

    def _reject(self, error_code, message, mission_id):
        self._publish_status(
            'REJECTED',
            'VALIDATION',
            0.0,
            error_code,
            message,
            mission_id=mission_id,
        )
        self.get_logger().warning(f'Mission rejected: {message}')
        return GoalResponse.REJECT

    def _target_is_traversable(self, map_message, target):
        info = map_message.info
        return pose_has_clearance(
            target.x,
            target.y,
            info.origin.position.x,
            info.origin.position.y,
            info.resolution,
            int(info.width),
            int(info.height),
            map_message.data,
            self.goal_clearance_radius,
            self.occupied_threshold,
        )

    def accept_cancel(self, goal_handle):
        del goal_handle
        with self.state_lock:
            if self.control.active:
                self.control.cancel(self.control.mission_id)
        return CancelResponse.ACCEPT

    def control_mission(self, request, response):
        with self.state_lock:
            if request.command == ControlMission.Request.PAUSE:
                decision = self.control.pause(request.mission_id)
            elif request.command == ControlMission.Request.RESUME:
                decision = self.control.resume(request.mission_id)
            elif request.command == ControlMission.Request.CANCEL:
                decision = self.control.cancel(request.mission_id)
            else:
                decision = type('Decision', (), {
                    'accepted': False,
                    'state': self.control.state,
                    'message': 'unknown control command',
                })()
        response.accepted = decision.accepted
        response.state = STATE_VALUES.get(decision.state, MissionStatus.STATE_IDLE)
        response.message = decision.message
        if decision.accepted:
            self._publish_status(
                decision.state,
                self.current_stage,
                self.current_progress,
            )
        return response

    def execute(self, goal_handle):
        result = ExecuteMission.Result()
        request = goal_handle.request
        waypoints = [
            ('GO_PICKUP', request.pickup),
            ('GO_DROPOFF', request.dropoff),
            ('RETURN_CHARGER', request.charger),
        ]
        try:
            if not self.nav2_client.wait_for_server(
                timeout_sec=self.nav2_server_timeout
            ):
                return self._finish_failed(
                    goal_handle,
                    result,
                    MissionStatus.ERROR_NAV2_UNAVAILABLE,
                    'Nav2 unavailable',
                )

            for index, (stage, target) in enumerate(waypoints):
                diverted = False
                if (
                    stage != 'RETURN_CHARGER'
                    and self.battery_percentage <= self.low_battery_threshold
                ):
                    stage = 'LOW_BATTERY_RETURN'
                    target = request.charger
                    diverted = True

                outcome, error_code, message = self._run_stage(
                    goal_handle, target, stage, index / len(waypoints)
                )
                if outcome == 'canceled':
                    return self._finish_canceled(goal_handle, result, message)
                if outcome != 'reached':
                    return self._finish_failed(
                        goal_handle, result, error_code, message
                    )
                if diverted:
                    return self._finish_failed(
                        goal_handle,
                        result,
                        MissionStatus.ERROR_LOW_BATTERY,
                        'Mission diverted to charger because battery is low',
                        final_state='LOW_BATTERY_RETURNED',
                    )
                time.sleep(0.2)

            goal_handle.succeed()
            result.success = True
            result.final_state = 'COMPLETED'
            result.message = 'Nav2 pickup, drop-off and return completed'
            with self.state_lock:
                self.control.complete()
            self._publish_status('COMPLETED', 'COMPLETED', 1.0)
            return result
        finally:
            # Terminal status remains latched; a new accepted goal starts a new ID.
            pass

    def _run_stage(self, mission_handle, target, stage, base_progress):
        attempts = 0
        recovering = False
        while rclpy.ok():
            outcome, error_code, message = self._navigate_once(
                mission_handle, target, stage, base_progress
            )
            if outcome == 'paused':
                if not self._wait_while_paused(mission_handle, stage):
                    return 'canceled', MissionStatus.ERROR_CANCELED, 'canceled'
                continue
            if outcome == 'reached' and recovering:
                self._publish_recovery(
                    RecoveryStatus.STATE_SUCCEEDED,
                    'SUCCEEDED',
                    stage,
                    attempts,
                    error_code,
                    'stage replanning recovered navigation',
                )
            if outcome in ('reached', 'canceled'):
                return outcome, error_code, message
            retryable = error_code in (
                MissionStatus.ERROR_NAV2_REJECTED,
                MissionStatus.ERROR_NAV2_FAILED,
                MissionStatus.ERROR_NAVIGATION_TIMEOUT,
                MissionStatus.ERROR_NAVIGATION_STALLED,
            )
            if not retryable or attempts >= self.stage_retry_count:
                if recovering or retryable:
                    self._publish_recovery(
                        RecoveryStatus.STATE_FAILED,
                        'FAILED',
                        stage,
                        attempts,
                        error_code,
                        message,
                    )
                return outcome, error_code, message
            attempts += 1
            recovering = True
            with self.state_lock:
                self.control.add_retry()
            self._publish_recovery(
                RecoveryStatus.STATE_RUNNING,
                'RUNNING',
                stage,
                attempts,
                error_code,
                message,
            )
            self._clear_costmaps()
            self._publish_status(
                'RUNNING', stage, base_progress, error_code, f'retrying: {message}'
            )
            time.sleep(0.5)
        return 'failed', MissionStatus.ERROR_NAV2_FAILED, 'ROS shutdown'

    def _publish_recovery(
        self,
        state,
        state_label,
        stage,
        attempt,
        error_code,
        reason,
    ):
        message = RecoveryStatus()
        message.state = int(state)
        message.state_label = state_label
        message.mission_id = self.control.mission_id
        message.stage = stage
        message.strategy = (
            'CLEAR_COSTMAPS_AND_REPLAN' if attempt else 'NONE'
        )
        message.attempt = int(attempt)
        message.maximum_attempts = int(self.stage_retry_count)
        message.trigger_error_code = int(error_code)
        message.reason = reason
        message.stamp = self.get_clock().now().to_msg()
        self.recovery_pub.publish(message)

    def _navigate_once(self, mission_handle, target, stage, base_progress):
        self._publish_status('RUNNING', stage, base_progress)
        self.last_feedback_time = 0.0
        with self.state_lock:
            start_pose = self.current_pose
        initial_distance = max(
            math.hypot(target.x - start_pose.x, target.y - start_pose.y), 0.1
        )
        movement_monitor = MovementMonitor(
            self.progress_timeout, self.minimum_progress
        )
        movement_monitor.update(
            start_pose.x, start_pose.y, time.monotonic()
        )

        nav_goal = NavigateToPose.Goal()
        nav_goal.pose = self._pose_stamped(target)
        send_future = self.nav2_client.send_goal_async(
            nav_goal,
            feedback_callback=lambda message: self._forward_feedback(
                mission_handle,
                message.feedback,
                stage,
                base_progress,
                initial_distance,
            ),
        )
        if not self._wait_for_future(send_future, 5.0):
            return (
                'failed',
                MissionStatus.ERROR_NAV2_UNAVAILABLE,
                f'{stage}: Nav2 goal response timed out',
            )
        nav_handle = send_future.result()
        if nav_handle is None or not nav_handle.accepted:
            return (
                'failed',
                MissionStatus.ERROR_NAV2_REJECTED,
                f'{stage}: Nav2 rejected goal',
            )

        result_future = nav_handle.get_result_async()
        start_time = time.monotonic()
        while rclpy.ok() and not result_future.done():
            with self.state_lock:
                state = self.control.state
                cancel_requested = self.control.cancel_requested
                localized = self.localization_healthy
                hardware_ready = self.hardware_ready
                safety_reason = self.safety_block_reason
                battery = self.battery_percentage
                current_pose = self.current_pose
            movement_monitor.update(
                current_pose.x, current_pose.y, time.monotonic()
            )
            if mission_handle.is_cancel_requested or cancel_requested:
                nav_handle.cancel_goal_async()
                return 'canceled', MissionStatus.ERROR_CANCELED, 'canceled'
            if state == MissionControl.PAUSED:
                nav_handle.cancel_goal_async()
                self._publish_status('PAUSED', stage, self.current_progress)
                return 'paused', MissionStatus.ERROR_NONE, 'paused'
            if battery <= self.critical_battery_threshold:
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_CRITICAL_BATTERY,
                    'critical battery',
                )
            if self.require_localization and not localized:
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_LOCALIZATION_UNAVAILABLE,
                    'localization became unhealthy',
                )
            if self.require_hardware and not hardware_ready:
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_HARDWARE_UNAVAILABLE,
                    'hardware profile became unhealthy',
                )
            if safety_reason:
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_SAFETY_STOP,
                    f'safety stop: {safety_reason}',
                )
            if time.monotonic() - start_time > self.waypoint_timeout:
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_NAVIGATION_TIMEOUT,
                    f'{stage}: navigation timed out',
                )
            position_distance = math.hypot(
                target.x - current_pose.x, target.y - current_pose.y
            )
            if (
                position_distance > self.progress_goal_tolerance
                and movement_monitor.stalled(time.monotonic())
            ):
                nav_handle.cancel_goal_async()
                return (
                    'failed',
                    MissionStatus.ERROR_NAVIGATION_STALLED,
                    f'{stage}: no progress for {self.progress_timeout:.1f}s',
                )
            time.sleep(0.05)

        if not result_future.done():
            return 'failed', MissionStatus.ERROR_NAV2_FAILED, 'ROS shutdown'
        wrapped_result = result_future.result()
        if wrapped_result.status == GoalStatus.STATUS_SUCCEEDED:
            return 'reached', MissionStatus.ERROR_NONE, 'reached'
        return (
            'failed',
            MissionStatus.ERROR_NAV2_FAILED,
            f'{stage}: Nav2 status {wrapped_result.status}',
        )

    def _wait_while_paused(self, mission_handle, stage):
        while rclpy.ok():
            with self.state_lock:
                state = self.control.state
                canceled = self.control.cancel_requested
            if mission_handle.is_cancel_requested or canceled:
                return False
            if state == MissionControl.RUNNING:
                self._publish_status('RUNNING', stage, self.current_progress)
                return True
            if state != MissionControl.PAUSED:
                return False
            time.sleep(0.05)
        return False

    @staticmethod
    def _wait_for_future(future, timeout_sec):
        deadline = time.monotonic() + timeout_sec
        while rclpy.ok() and not future.done() and time.monotonic() < deadline:
            time.sleep(0.02)
        return future.done()

    def _forward_feedback(
        self,
        mission_handle,
        nav_feedback,
        stage,
        base_progress,
        initial_distance,
    ):
        now = time.monotonic()
        if now - self.last_feedback_time < 0.2:
            return
        self.last_feedback_time = now
        stage_progress = 1.0 - min(
            float(nav_feedback.distance_remaining) / initial_distance, 1.0
        )
        progress = float(
            min(base_progress + max(stage_progress, 0.0) / 3.0, 1.0)
        )
        feedback = ExecuteMission.Feedback()
        feedback.stage = stage
        feedback.progress = progress
        pose = nav_feedback.current_pose.pose
        yaw = 2.0 * math.atan2(pose.orientation.z, pose.orientation.w)
        feedback.current_pose = Pose2D(
            x=pose.position.x, y=pose.position.y, theta=yaw
        )
        mission_handle.publish_feedback(feedback)
        self._publish_status('RUNNING', stage, progress)

    def _clear_costmaps(self):
        """Best-effort Nav2 recovery; failure remains visible in node logs."""
        for label, client in (
            ('local', self.clear_local_costmap_client),
            ('global', self.clear_global_costmap_client),
        ):
            if not client.wait_for_service(timeout_sec=0.5):
                self.get_logger().warning(
                    f'{label} costmap clear service unavailable'
                )
                continue
            future = client.call_async(ClearEntireCostmap.Request())
            if not self._wait_for_future(future, 2.0):
                self.get_logger().warning(f'{label} costmap clear timed out')

    def _pose_stamped(self, target):
        pose = PoseStamped()
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.header.frame_id = 'map'
        pose.pose.position.x = target.x
        pose.pose.position.y = target.y
        pose.pose.orientation.z = math.sin(target.theta / 2.0)
        pose.pose.orientation.w = math.cos(target.theta / 2.0)
        return pose

    def _finish_canceled(self, handle, result, message):
        handle.canceled()
        result.success = False
        result.final_state = 'CANCELED'
        result.message = message
        with self.state_lock:
            self.control.canceled()
        self._publish_status(
            'CANCELED', self.current_stage, self.current_progress,
            MissionStatus.ERROR_CANCELED, message
        )
        return result

    def _finish_failed(
        self, handle, result, error_code, message, final_state='FAILED'
    ):
        handle.abort()
        result.success = False
        result.final_state = final_state
        result.message = message
        with self.state_lock:
            self.control.fail()
        self._publish_status(
            'FAILED', self.current_stage, self.current_progress, error_code, message
        )
        return result

    def _publish_status(
        self,
        state,
        stage,
        progress,
        error_code=0,
        error_message='',
        mission_id=None,
    ):
        with self.state_lock:
            self.current_stage = stage
            self.current_progress = float(progress)
            message = MissionStatus()
            message.mission_id = (
                self.control.mission_id
                if mission_id is None
                else mission_id
            )
            message.state = STATE_VALUES[state]
            message.state_label = state
            message.stage = stage
            message.progress = float(progress)
            message.error_code = int(error_code)
            message.error_message = str(error_message)
            message.retry_count = int(self.control.retry_count)
            if self.current_pose is not None:
                message.current_pose = Pose2D(
                    x=self.current_pose.x,
                    y=self.current_pose.y,
                    theta=self.current_pose.theta,
                )
            message.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(message)
        legacy_state = stage if state == 'RUNNING' else state
        self.state_pub.publish(String(data=legacy_state))
        if error_message:
            self.get_logger().warning(
                f'Mission {message.mission_id or "-"}: {state}/{stage} '
                f'error={error_code} {error_message}'
            )

    def destroy_node(self):
        self.action_server.destroy()
        self.nav2_client.destroy()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = Nav2MissionNode()
    executor = MultiThreadedExecutor(num_threads=6)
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
