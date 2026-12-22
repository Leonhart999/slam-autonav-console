"""Autonomous mowing Action server with recharge and resume."""

import math
import os
import threading
import time
import uuid

from action_msgs.msg import GoalStatus
import rclpy
from geometry_msgs.msg import PointStamped, Twist
from mower_coverage_planner.geometry import (
    CircleExclusion,
    CoverageSegment,
    Point2D,
    plan_coverage_segments,
    plan_grid_path,
)
from mower_interfaces.action import ExecuteMowingMission
from mower_interfaces.msg import (
    CoverageStatus,
    DynamicObstacleArray,
    MissionStatus,
    NavigationStatus,
    ProximityStatus,
    SafetyStatus,
)
from mower_interfaces.srv import ControlMission
from nav2_msgs.action import ComputePathToPose, FollowPath
from nav2_msgs.srv import ClearEntireCostmap
from nav_msgs.msg import Odometry, Path
from geometry_msgs.msg import PoseStamped
from rclpy.action import (
    ActionClient,
    ActionServer,
    CancelResponse,
    GoalResponse,
)
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool

from mower_mission.controller import (
    PathFollower,
    Pose2D,
    run_with_limited_retries,
)
from mower_mission.mission_plan import build_mission_legs
from mower_mission.navigation import NavigationTelemetry


TERMINAL_STATES = {'COMPLETED', 'CANCELED', 'ABORTED'}


class MowerMission(Node):
    """Run one autonomous mowing mission at a time."""

    def __init__(self):
        super().__init__('mower_mission')
        self._declare_parameters()
        self.callback_group = ReentrantCallbackGroup()
        self.lock = threading.Lock()
        self.active = False
        self.paused = False
        self.pause_count = 0
        self.return_count = 0
        self.state = 'IDLE'
        self.state_message = 'ready'
        self.task_id = ''
        self.lawn_id = ''
        self.current_segment = 0
        self.total_segments = 0
        self.blade_requested = False
        self.pose = None
        self.battery = 1.0
        self.battery_received = False
        self.coverage = CoverageStatus()
        self.safety = SafetyStatus()
        self.safety_received = False
        self.charging = False
        self.traveled_distance = 0.0
        self.last_odom_point = None
        self.started_monotonic = 0.0
        self.initial_battery = 1.0
        self.last_feedback_monotonic = 0.0
        self.navigation_backend = str(
            self.get_parameter('navigation_backend').value
        ).strip().lower()
        self.navigation = NavigationTelemetry(self.navigation_backend)
        self.proximity = ProximityStatus()
        self.proximity.state = 'STALE'
        self.dynamic_obstacles = ()
        self.replan_requested = False
        self.skip_requested = False
        self.nav2_goal_handle = None

        self.follower = PathFollower(
            max_linear_speed=float(
                self.get_parameter('max_linear_speed').value
            ),
            max_angular_speed=float(
                self.get_parameter('max_angular_speed').value
            ),
            distance_tolerance=float(
                self.get_parameter('distance_tolerance').value
            ),
        )
        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.velocity_pub = self.create_publisher(
            Twist, '/cmd_vel_nav', 10
        )
        self.blade_pub = self.create_publisher(
            Bool, '/mower/blade_command', 10
        )
        self.charging_pub = self.create_publisher(
            Bool, '/mower/charging_command', 10
        )
        self.status_pub = self.create_publisher(
            MissionStatus, '/mower/mission_status', latched_qos
        )
        self.plan_pub = self.create_publisher(
            Path, '/mower/mission_plan', latched_qos
        )
        self.goal_pub = self.create_publisher(
            PointStamped, '/mower/current_goal', 10
        )
        self.navigation_pub = self.create_publisher(
            NavigationStatus, '/mower/navigation_status', latched_qos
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
            CoverageStatus,
            '/mower/coverage_status',
            self.on_coverage,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            SafetyStatus,
            '/mower/safety_status',
            self.on_safety,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            ProximityStatus,
            '/mower/proximity_status',
            self.on_proximity,
            10,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            DynamicObstacleArray,
            '/mower/dynamic_obstacles',
            self.on_dynamic_obstacles,
            latched_qos,
            callback_group=self.callback_group,
        )
        self.create_subscription(
            Bool,
            '/mower/charging',
            self.on_charging,
            10,
            callback_group=self.callback_group,
        )
        self.create_service(
            ControlMission,
            '/mower/control_mission',
            self.control_mission,
            callback_group=self.callback_group,
        )
        self.action_server = ActionServer(
            self,
            ExecuteMowingMission,
            '/mower/execute_mowing_mission',
            execute_callback=self.execute_mission,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=self.callback_group,
        )
        self.nav2_client = ActionClient(
            self,
            FollowPath,
            '/follow_path',
            callback_group=self.callback_group,
        )
        self.nav2_planner_client = ActionClient(
            self,
            ComputePathToPose,
            '/compute_path_to_pose',
            callback_group=self.callback_group,
        )
        self.local_costmap_clear = self.create_client(
            ClearEntireCostmap,
            '/local_costmap/clear_entirely_local_costmap',
            callback_group=self.callback_group,
        )
        self.global_costmap_clear = self.create_client(
            ClearEntireCostmap,
            '/global_costmap/clear_entirely_global_costmap',
            callback_group=self.callback_group,
        )
        self.create_timer(0.5, self.publish_status)
        self.get_logger().info('Autonomous mower mission server ready')

    def _declare_parameters(self):
        defaults = {
            'frame_id': 'map',
            'min_x': -4.0,
            'min_y': -3.0,
            'max_x': 4.0,
            'max_y': 3.0,
            'safety_margin': 0.50,
            'cutting_width': 0.42,
            'overlap_ratio': 0.10,
            'exclusion_xs': [1.2],
            'exclusion_ys': [0.8],
            'exclusion_radii': [0.65],
            'exclusion_clearance': 0.30,
            'transition_resolution': 0.20,
            'dock_x': -3.5,
            'dock_y': -2.5,
            'max_linear_speed': 0.55,
            'max_angular_speed': 1.3,
            'distance_tolerance': 0.10,
            'minimum_start_battery': 0.30,
            'return_battery': 0.20,
            'critical_battery': 0.05,
            'resume_battery': 0.80,
            'default_target_coverage': 0.98,
            'progress_timeout_sec': 20.0,
            'segment_retry_count': 1,
            'charging_timeout_sec': 90.0,
            'report_directory': '/tmp/mower_reports',
            'navigation_backend': 'deterministic',
            'nav2_server_timeout_sec': 5.0,
            'navigation_goal_timeout_sec': 45.0,
            'obstacle_wait_timeout_sec': 3.0,
            'navigation_retry_count': 2,
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)

    def on_odometry(self, message):
        orientation = message.pose.pose.orientation
        yaw = 2.0 * math.atan2(orientation.z, orientation.w)
        x = float(message.pose.pose.position.x)
        y = float(message.pose.pose.position.y)
        if self.last_odom_point is not None and self.active:
            self.traveled_distance += math.hypot(
                x - self.last_odom_point[0], y - self.last_odom_point[1]
            )
        self.last_odom_point = (x, y)
        self.pose = Pose2D(x, y, yaw)

    def on_battery(self, message):
        self.battery = float(message.percentage)
        self.battery_received = True

    def on_coverage(self, message):
        self.coverage = message

    def on_safety(self, message):
        self.safety = message
        self.safety_received = True

    def on_proximity(self, message):
        self.proximity = message

    def on_dynamic_obstacles(self, message):
        self.dynamic_obstacles = tuple(
            obstacle
            for obstacle in message.obstacles
            if obstacle.active
        )

    def on_charging(self, message):
        self.charging = bool(message.data)

    def goal_callback(self, goal_request):
        target = float(goal_request.target_coverage_ratio)
        minimum = float(
            self.get_parameter('minimum_start_battery').value
        )
        with self.lock:
            if self.active:
                return GoalResponse.REJECT
            if target != 0.0 and not 0.0 < target <= 1.0:
                return GoalResponse.REJECT
            if self.battery_received and self.battery < minimum:
                return GoalResponse.REJECT
            if self.safety_received and self.safety.latched:
                return GoalResponse.REJECT
            self.active = True
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        del goal_handle
        return CancelResponse.ACCEPT

    def control_mission(self, request, response):
        command = request.command.strip().lower()
        if not self.active:
            response.success = False
            response.state = self.state
            response.message = 'no active mission'
            return response
        if command == 'pause':
            if not self.paused:
                self.paused = True
                self.pause_count += 1
            response.success = True
            response.message = 'mission pause requested'
        elif command == 'resume':
            self.paused = False
            response.success = True
            response.message = 'mission resume requested'
        elif command == 'replan':
            if self.navigation_backend != 'nav2':
                response.success = False
                response.message = 'replan requires navigation_backend=nav2'
            else:
                self.replan_requested = True
                response.success = True
                response.message = 'navigation replan requested'
        elif command == 'skip':
            self.skip_requested = True
            response.success = True
            response.message = 'current path segment skip requested'
        else:
            response.success = False
            response.message = (
                'supported commands: pause, resume, replan, skip'
            )
        response.state = self.state
        return response

    def execute_mission(self, goal_handle):
        goal = goal_handle.request
        self._start_mission(goal)
        try:
            error = self._preflight_error(goal)
            if error:
                return self._finish(goal_handle, 'ABORTED', error)
            if not self._wait_for_pose(3.0):
                return self._finish(
                    goal_handle, 'ABORTED', 'odometry unavailable'
                )
            self._set_state('PLANNING', 'generating coverage mission')
            try:
                legs = self._create_legs(goal)
            except ValueError as error:
                return self._finish(goal_handle, 'ABORTED', str(error))
            self.total_segments = len(legs)
            self._publish_plan(legs)
            target_coverage = float(goal.target_coverage_ratio)
            if target_coverage <= 0.0:
                target_coverage = float(
                    self.get_parameter('default_target_coverage').value
                )

            index = 0
            self._set_state('MOWING', 'coverage execution started')
            while index < len(legs):
                self.current_segment = index + 1
                if self.coverage.coverage_ratio >= target_coverage:
                    break
                outcome = self._follow_target_with_retries(
                    legs[index].target,
                    legs[index].blade_on,
                    goal_handle,
                    allow_low_battery=bool(goal.enable_recharge),
                )
                if outcome == 'reached':
                    index += 1
                    continue
                if outcome == 'skipped':
                    self.navigation.record_skip()
                    index += 1
                    self._set_state(
                        'MOWING',
                        'operator skipped one blocked coverage segment',
                    )
                    continue
                if outcome == 'low_battery':
                    resume_point = (self.pose.x, self.pose.y)
                    if not self._recharge_cycle(goal_handle, resume_point):
                        return self._finish(
                            goal_handle,
                            'ABORTED',
                            self.state_message,
                        )
                    self._set_state('MOWING', 'resumed coverage work')
                    continue
                if outcome == 'canceled':
                    return self._finish(
                        goal_handle, 'CANCELED', 'mission canceled'
                    )
                return self._finish(
                    goal_handle, 'ABORTED', self.state_message
                )

            if self.coverage.coverage_ratio + 1.0e-6 < target_coverage:
                return self._finish(
                    goal_handle,
                    'ABORTED',
                    'coverage target not reached after all segments',
                )
            self._set_state('FINAL_RETURN', 'returning to charging dock')
            if not self._follow_safe_route(
                (self.pose.x, self.pose.y),
                self._dock_point(),
                goal_handle,
                'FINAL_RETURN',
            ):
                if goal_handle.is_cancel_requested:
                    return self._finish(
                        goal_handle, 'CANCELED', 'mission canceled'
                    )
                return self._finish(
                    goal_handle, 'ABORTED', self.state_message
                )
            return self._finish(
                goal_handle, 'COMPLETED', 'mowing mission completed'
            )
        except Exception as error:
            self.get_logger().error(f'mission failed: {error}')
            return self._finish(goal_handle, 'ABORTED', str(error))

    def _start_mission(self, goal):
        self.task_id = uuid.uuid4().hex[:12]
        self.lawn_id = goal.lawn_id or 'simple_lawn_v1'
        self.paused = False
        self.pause_count = 0
        self.return_count = 0
        self.current_segment = 0
        self.total_segments = 0
        self.traveled_distance = 0.0
        self.navigation.reset()
        self.replan_requested = False
        self.skip_requested = False
        self.started_monotonic = time.monotonic()
        self.initial_battery = self.battery
        self._set_state('PLANNING', 'mission accepted')

    def _preflight_error(self, goal):
        target = float(goal.target_coverage_ratio)
        if target != 0.0 and not 0.0 < target <= 1.0:
            return 'target_coverage_ratio must be in (0, 1]'
        minimum = float(
            self.get_parameter('minimum_start_battery').value
        )
        if self.battery < minimum:
            return f'battery below minimum start threshold {minimum:.2f}'
        if self.safety.latched:
            return f'safety is latched: {self.safety.stop_reason}'
        return ''

    def _wait_for_pose(self, timeout):
        deadline = time.monotonic() + timeout
        while self.pose is None and time.monotonic() < deadline:
            time.sleep(0.05)
        return self.pose is not None

    def _create_legs(self, goal):
        cutting_width = float(goal.cutting_width) or float(
            self.get_parameter('cutting_width').value
        )
        overlap = float(goal.overlap_ratio)
        if overlap == 0.0:
            overlap = float(self.get_parameter('overlap_ratio').value)
        if abs(float(goal.sweep_angle)) > 1.0e-6:
            raise ValueError(
                '0.2.0 exclusion planning supports horizontal sweeps only'
            )
        exclusions = self._exclusions()
        segments = plan_coverage_segments(
            float(self.get_parameter('min_x').value),
            float(self.get_parameter('min_y').value),
            float(self.get_parameter('max_x').value),
            float(self.get_parameter('max_y').value),
            cutting_width,
            overlap,
            float(self.get_parameter('safety_margin').value),
            exclusions=exclusions,
            exclusion_clearance=float(
                self.get_parameter('exclusion_clearance').value
            ),
        )
        if goal.include_edge_pass:
            min_x, min_y, max_x, max_y = self._inner_bounds()
            edge_points = (
                Point2D(min_x, min_y, 0.0),
                Point2D(max_x, min_y, math.pi / 2.0),
                Point2D(max_x, max_y, math.pi),
                Point2D(min_x, max_y, -math.pi / 2.0),
                Point2D(min_x, min_y, 0.0),
            )
            edge_segments = tuple(
                CoverageSegment(first, second, -1)
                for first, second in zip(edge_points, edge_points[1:])
            )
            segments = tuple(segments) + edge_segments
        return build_mission_legs(
            (self.pose.x, self.pose.y),
            segments,
            self._inner_bounds(),
            exclusions,
            float(self.get_parameter('exclusion_clearance').value),
            float(self.get_parameter('transition_resolution').value),
        )

    def _follow_target_with_retries(
        self,
        target,
        blade_on,
        goal_handle,
        allow_low_battery=False,
    ):
        retry_parameter = (
            'navigation_retry_count'
            if self.navigation_backend == 'nav2'
            else 'segment_retry_count'
        )
        maximum = int(self.get_parameter(retry_parameter).value)

        def attempt():
            return self._follow_target(
                target,
                blade_on,
                goal_handle,
                allow_low_battery=allow_low_battery,
            )

        def on_retry(retry_number):
            if self.navigation_backend == 'nav2':
                self.navigation.record_recovery()
                self._set_state(
                    'RECOVERING',
                    f'clearing navigation costmaps ({retry_number}/{maximum})',
                )
                self._clear_nav2_costmaps()
                self.navigation.record_replan()
                self._set_state(
                    'REPLANNING',
                    f'replanning path ({retry_number}/{maximum})',
                )
            else:
                self._set_state(
                    self.state,
                    f'retrying path segment ({retry_number}/{maximum})',
                )

        return run_with_limited_retries(attempt, maximum, on_retry)

    def _follow_target(
        self,
        target,
        blade_on,
        goal_handle,
        allow_low_battery=False,
    ):
        if self.navigation_backend == 'nav2':
            return self._follow_target_nav2(
                target,
                blade_on,
                goal_handle,
                allow_low_battery,
            )
        return self._follow_target_deterministic(
            target,
            blade_on,
            goal_handle,
            allow_low_battery,
        )

    def _follow_target_deterministic(
        self,
        target,
        blade_on,
        goal_handle,
        allow_low_battery=False,
    ):
        best_distance = math.inf
        last_progress = time.monotonic()
        resume_state = self.state
        timeout = float(self.get_parameter('progress_timeout_sec').value)
        point = PointStamped()
        point.header.frame_id = str(self.get_parameter('frame_id').value)
        point.point.x = target.x
        point.point.y = target.y
        self.goal_pub.publish(point)
        while rclpy.ok():
            if goal_handle.is_cancel_requested:
                self._stop_actuators()
                return 'canceled'
            if self.skip_requested:
                self.skip_requested = False
                self._stop_motion_and_blade()
                return 'skipped'
            if self.paused:
                if self.state != 'PAUSED':
                    resume_state = self.state
                    self._set_state('PAUSED', 'mission paused')
                self._stop_motion_and_blade()
                self._publish_feedback(goal_handle)
                time.sleep(0.05)
                continue
            if self.state == 'PAUSED':
                self._set_state(resume_state, 'mission resumed')
            if self.safety.latched:
                self.state_message = (
                    f'safety latched: {self.safety.stop_reason}'
                )
                self._stop_actuators()
                return 'failed'
            critical = float(self.get_parameter('critical_battery').value)
            if self.battery <= critical:
                self.state_message = 'critical battery reached'
                self._stop_actuators()
                return 'failed'
            threshold = float(self.get_parameter('return_battery').value)
            if allow_low_battery and self.battery <= threshold:
                self._stop_motion_and_blade()
                return 'low_battery'
            navigation_state = self.navigation.observe_proximity(
                self.proximity.state
            )
            if navigation_state == 'BLOCKED' and self.state != 'BLOCKED':
                self._set_state('BLOCKED', self.navigation.message)
            elif navigation_state != 'BLOCKED' and self.state == 'BLOCKED':
                self._set_state(resume_state, 'obstacle cleared; resuming')
            command = self.follower.command(self.pose, target)
            if command.reached:
                self._stop_motion_and_blade()
                return 'reached'
            if command.distance < best_distance - 0.02:
                best_distance = command.distance
                last_progress = time.monotonic()
            elif time.monotonic() - last_progress > timeout:
                self.state_message = 'path segment made no progress'
                self._stop_actuators()
                return 'no_progress'
            velocity = Twist()
            velocity.linear.x = command.linear
            velocity.angular.z = command.angular
            self.velocity_pub.publish(velocity)
            self.blade_requested = bool(blade_on)
            self.blade_pub.publish(Bool(data=self.blade_requested))
            self._publish_feedback(goal_handle)
            time.sleep(0.05)
        return 'failed'

    def _follow_target_nav2(
        self,
        target,
        blade_on,
        goal_handle,
        allow_low_battery=False,
    ):
        server_timeout = float(
            self.get_parameter('nav2_server_timeout_sec').value
        )
        if not self.nav2_client.wait_for_server(timeout_sec=server_timeout):
            self.state_message = 'Nav2 FollowPath server unavailable'
            return 'failed'
        point = PointStamped()
        point.header.frame_id = str(self.get_parameter('frame_id').value)
        point.point.x = target.x
        point.point.y = target.y
        self.goal_pub.publish(point)

        while rclpy.ok():
            path = self._plan_nav2_path(target, server_timeout)
            if path is None:
                return 'no_progress'
            follow_goal = FollowPath.Goal()
            follow_goal.path = path
            follow_goal.controller_id = 'FollowPath'
            follow_goal.goal_checker_id = 'general_goal_checker'
            send_future = self.nav2_client.send_goal_async(follow_goal)
            if not self._wait_future(send_future, server_timeout):
                self.state_message = 'Nav2 goal request timeout'
                return 'failed'
            nav_handle = send_future.result()
            if nav_handle is None or not nav_handle.accepted:
                self.state_message = 'Nav2 path goal rejected'
                return 'failed'
            self.nav2_goal_handle = nav_handle
            result_future = nav_handle.get_result_async()
            outcome = self._monitor_nav2_goal(
                nav_handle,
                result_future,
                blade_on,
                goal_handle,
                allow_low_battery,
            )
            self.nav2_goal_handle = None
            if outcome == 'resume':
                continue
            return outcome
        return 'failed'

    def _monitor_nav2_goal(
        self,
        nav_handle,
        result_future,
        blade_on,
        mission_goal_handle,
        allow_low_battery,
    ):
        started = time.monotonic()
        timeout = float(
            self.get_parameter('navigation_goal_timeout_sec').value
        )
        obstacle_timeout = float(
            self.get_parameter('obstacle_wait_timeout_sec').value
        )
        previous_navigation_state = ''
        while rclpy.ok() and not result_future.done():
            if mission_goal_handle.is_cancel_requested:
                self._cancel_nav2_goal(nav_handle)
                self._stop_actuators()
                return 'canceled'
            if self.skip_requested:
                self.skip_requested = False
                self._cancel_nav2_goal(nav_handle)
                self._stop_motion_and_blade()
                return 'skipped'
            if self.replan_requested:
                self.replan_requested = False
                self._cancel_nav2_goal(nav_handle)
                self._stop_motion_and_blade()
                return 'no_progress'
            if self.paused:
                self._cancel_nav2_goal(nav_handle)
                self._set_state('PAUSED', 'mission paused')
                self._stop_motion_and_blade()
                while self.paused and rclpy.ok():
                    if mission_goal_handle.is_cancel_requested:
                        return 'canceled'
                    self._publish_feedback(mission_goal_handle)
                    time.sleep(0.05)
                return 'resume'
            if self.safety.latched:
                self._cancel_nav2_goal(nav_handle)
                self.state_message = (
                    f'safety latched: {self.safety.stop_reason}'
                )
                self._stop_actuators()
                return 'failed'
            critical = float(self.get_parameter('critical_battery').value)
            if self.battery <= critical:
                self._cancel_nav2_goal(nav_handle)
                self.state_message = 'critical battery reached'
                self._stop_actuators()
                return 'failed'
            threshold = float(self.get_parameter('return_battery').value)
            if allow_low_battery and self.battery <= threshold:
                self._cancel_nav2_goal(nav_handle)
                self._stop_motion_and_blade()
                return 'low_battery'

            navigation_state = self.navigation.observe_proximity(
                self.proximity.state
            )
            if navigation_state != previous_navigation_state:
                self._set_state(
                    navigation_state,
                    self.navigation.message,
                )
                previous_navigation_state = navigation_state
            blocked_for = (
                time.monotonic() - self.navigation.blocked_since
                if self.navigation.blocked_since is not None else 0.0
            )
            if blocked_for > obstacle_timeout:
                self._cancel_nav2_goal(nav_handle)
                self.state_message = 'dynamic obstacle blocked path'
                self._stop_motion_and_blade()
                return 'no_progress'
            if time.monotonic() - started > timeout:
                self._cancel_nav2_goal(nav_handle)
                self.state_message = 'Nav2 path execution timeout'
                self._stop_motion_and_blade()
                return 'no_progress'

            allow_blade = bool(
                blade_on and navigation_state not in {'BLOCKED', 'RECOVERING'}
            )
            self.blade_requested = allow_blade
            self.blade_pub.publish(Bool(data=allow_blade))
            self._publish_navigation_status()
            self._publish_feedback(mission_goal_handle)
            time.sleep(0.05)

        if not result_future.done():
            return 'failed'
        wrapped_result = result_future.result()
        if wrapped_result.status == GoalStatus.STATUS_SUCCEEDED:
            self.navigation.observe_proximity('CLEAR')
            self._stop_motion_and_blade()
            return 'reached'
        if wrapped_result.status == GoalStatus.STATUS_CANCELED:
            self.state_message = 'Nav2 path canceled'
            return 'canceled'
        self.state_message = 'Nav2 controller could not complete path'
        self._stop_motion_and_blade()
        return 'no_progress'

    def _plan_nav2_path(self, target, timeout):
        if not self.nav2_planner_client.wait_for_server(
            timeout_sec=timeout
        ):
            self.state_message = 'Nav2 planner server unavailable'
            return None
        frame_id = str(self.get_parameter('frame_id').value)
        stamp = self.get_clock().now().to_msg()
        current = PoseStamped()
        current.header.frame_id = frame_id
        current.header.stamp = stamp
        current.pose.position.x = self.pose.x
        current.pose.position.y = self.pose.y
        current.pose.orientation.z = math.sin(self.pose.yaw / 2.0)
        current.pose.orientation.w = math.cos(self.pose.yaw / 2.0)
        destination = PoseStamped()
        destination.header.frame_id = frame_id
        destination.header.stamp = stamp
        destination.pose.position.x = target.x
        destination.pose.position.y = target.y
        destination.pose.orientation.z = math.sin(target.yaw / 2.0)
        destination.pose.orientation.w = math.cos(target.yaw / 2.0)
        goal = ComputePathToPose.Goal()
        goal.start = current
        goal.goal = destination
        goal.planner_id = 'GridBased'
        goal.use_start = True
        send_future = self.nav2_planner_client.send_goal_async(goal)
        if not self._wait_future(send_future, timeout):
            self.state_message = 'Nav2 planner goal request timeout'
            return None
        plan_handle = send_future.result()
        if plan_handle is None or not plan_handle.accepted:
            self.state_message = 'Nav2 planner goal rejected'
            return None
        result_future = plan_handle.get_result_async()
        if not self._wait_future(result_future, timeout):
            plan_handle.cancel_goal_async()
            self.state_message = 'Nav2 path planning timeout'
            return None
        wrapped_result = result_future.result()
        if (
            wrapped_result is None
            or wrapped_result.status != GoalStatus.STATUS_SUCCEEDED
            or not wrapped_result.result.path.poses
        ):
            self.state_message = 'Nav2 planner could not find a path'
            return None
        return wrapped_result.result.path

    @staticmethod
    def _wait_future(future, timeout):
        deadline = time.monotonic() + timeout
        while not future.done() and time.monotonic() < deadline:
            time.sleep(0.02)
        return future.done()

    def _cancel_nav2_goal(self, goal_handle):
        future = goal_handle.cancel_goal_async()
        self._wait_future(future, 1.0)

    def _clear_nav2_costmaps(self):
        request = ClearEntireCostmap.Request()
        for client in (
            self.local_costmap_clear,
            self.global_costmap_clear,
        ):
            if client.service_is_ready():
                client.call_async(request)

    def _recharge_cycle(self, goal_handle, resume_point):
        self.return_count += 1
        self._set_state('RETURNING_TO_DOCK', 'low battery return')
        if not self._follow_safe_route(
            (self.pose.x, self.pose.y),
            self._dock_point(),
            goal_handle,
            'RETURNING_TO_DOCK',
        ):
            return False
        self._set_state('CHARGING', 'charging at dock')
        self._stop_motion_and_blade()
        self.charging_pub.publish(Bool(data=True))
        deadline = time.monotonic() + float(
            self.get_parameter('charging_timeout_sec').value
        )
        resume_battery = float(
            self.get_parameter('resume_battery').value
        )
        while self.battery < resume_battery:
            if goal_handle.is_cancel_requested:
                self.state_message = 'mission canceled while charging'
                self._stop_actuators()
                return False
            if time.monotonic() > deadline:
                self.state_message = 'charging timeout'
                self._stop_actuators()
                return False
            self._publish_feedback(goal_handle)
            time.sleep(0.1)
        self.charging_pub.publish(Bool(data=False))
        self._set_state('RESUMING', 'returning to interrupted position')
        return self._follow_safe_route(
            self._dock_point(),
            resume_point,
            goal_handle,
            'RESUMING',
        )

    def _follow_safe_route(
        self, start, goal, goal_handle, state, allow_cancel=True
    ):
        bounds = self._inner_bounds()
        start = self._clamp_to_bounds(start, bounds)
        goal = self._clamp_to_bounds(goal, bounds)
        try:
            path = plan_grid_path(
                start,
                goal,
                bounds,
                exclusions=self._exclusions(),
                clearance=float(
                    self.get_parameter('exclusion_clearance').value
                ),
                resolution=float(
                    self.get_parameter('transition_resolution').value
                ),
            )
        except ValueError as error:
            self.state_message = str(error)
            return False
        self._set_state(state, self.state_message)
        for target in path[1:]:
            outcome = self._follow_target_with_retries(
                target,
                False,
                goal_handle,
                allow_low_battery=False,
            )
            if outcome != 'reached':
                if outcome == 'canceled' and allow_cancel:
                    self.state_message = 'mission canceled'
                return False
        return True

    @staticmethod
    def _clamp_to_bounds(point, bounds):
        return (
            max(bounds[0], min(bounds[2], point[0])),
            max(bounds[1], min(bounds[3], point[1])),
        )

    def _publish_plan(self, legs):
        message = Path()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = str(self.get_parameter('frame_id').value)
        for leg in legs:
            pose = PoseStamped()
            pose.header = message.header
            pose.pose.position.x = leg.target.x
            pose.pose.position.y = leg.target.y
            pose.pose.orientation.z = math.sin(leg.target.yaw / 2.0)
            pose.pose.orientation.w = math.cos(leg.target.yaw / 2.0)
            message.poses.append(pose)
        self.plan_pub.publish(message)

    def publish_status(self):
        message = MissionStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.task_id = self.task_id
        message.lawn_id = self.lawn_id
        message.state = self.state
        message.message = self.state_message
        message.current_segment = self.current_segment
        message.total_segments = self.total_segments
        message.coverage_ratio = float(self.coverage.coverage_ratio)
        message.battery_percentage = self.battery
        message.pause_count = self.pause_count
        message.return_count = self.return_count
        message.navigation_backend = self.navigation_backend
        message.navigation_state = self.navigation.state
        message.replan_count = self.navigation.replan_count
        message.recovery_count = self.navigation.recovery_count
        message.obstacle_stop_count = self.navigation.obstacle_stop_count
        message.blocked_duration = (
            self.navigation.current_blocked_duration()
        )
        message.skipped_segment_count = (
            self.navigation.skipped_segment_count
        )
        message.blade_requested = self.blade_requested
        self.status_pub.publish(message)
        self._publish_navigation_status()

    def _publish_navigation_status(self):
        message = NavigationStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.backend = self.navigation_backend
        message.state = self.navigation.state
        message.message = self.navigation.message
        message.replan_count = self.navigation.replan_count
        message.recovery_count = self.navigation.recovery_count
        message.obstacle_stop_count = self.navigation.obstacle_stop_count
        message.blocked_duration = (
            self.navigation.current_blocked_duration()
        )
        message.dynamic_obstacle_count = len(self.dynamic_obstacles)
        message.active_obstacle_id = self._nearest_obstacle_id()
        self.navigation_pub.publish(message)

    def _nearest_obstacle_id(self):
        if self.pose is None or not self.dynamic_obstacles:
            return ''
        nearest = min(
            self.dynamic_obstacles,
            key=lambda obstacle: math.hypot(
                float(obstacle.x) - self.pose.x,
                float(obstacle.y) - self.pose.y,
            ) - float(obstacle.radius),
        )
        return nearest.obstacle_id

    def _publish_feedback(self, goal_handle):
        now = time.monotonic()
        if now - self.last_feedback_monotonic < 0.2:
            return
        self.last_feedback_monotonic = now
        self.publish_status()
        feedback = ExecuteMowingMission.Feedback()
        feedback.state = self.state
        feedback.coverage_ratio = float(self.coverage.coverage_ratio)
        feedback.battery_percentage = self.battery
        feedback.current_segment = self.current_segment
        feedback.total_segments = self.total_segments
        feedback.pause_count = self.pause_count
        feedback.return_count = self.return_count
        feedback.replan_count = self.navigation.replan_count
        feedback.recovery_count = self.navigation.recovery_count
        feedback.obstacle_stop_count = self.navigation.obstacle_stop_count
        feedback.skipped_segment_count = (
            self.navigation.skipped_segment_count
        )
        feedback.blocked_duration = (
            self.navigation.current_blocked_duration()
        )
        goal_handle.publish_feedback(feedback)

    def _set_state(self, state, message):
        self.state = state
        self.state_message = message
        self.publish_status()

    def _finish(self, goal_handle, state, message):
        self._stop_actuators()
        self.navigation.close()
        self._set_state(state, message)
        if state == 'COMPLETED':
            goal_handle.succeed()
        elif state == 'CANCELED':
            goal_handle.canceled()
        else:
            goal_handle.abort()
        duration = max(0.0, time.monotonic() - self.started_monotonic)
        report_dir = str(self.get_parameter('report_directory').value)
        result = ExecuteMowingMission.Result()
        result.success = state == 'COMPLETED'
        result.final_state = state
        result.final_coverage_ratio = float(self.coverage.coverage_ratio)
        result.duration_sec = duration
        result.traveled_distance = self.traveled_distance
        result.return_count = self.return_count
        result.replan_count = self.navigation.replan_count
        result.recovery_count = self.navigation.recovery_count
        result.obstacle_stop_count = self.navigation.obstacle_stop_count
        result.skipped_segment_count = (
            self.navigation.skipped_segment_count
        )
        result.blocked_duration = self.navigation.blocked_duration
        result.json_report_path = os.path.join(
            report_dir, f'{self.task_id}.json'
        )
        result.markdown_report_path = os.path.join(
            report_dir, f'{self.task_id}.md'
        )
        result.message = message
        with self.lock:
            self.active = False
        return result

    def _stop_motion_and_blade(self):
        self.velocity_pub.publish(Twist())
        self.blade_requested = False
        self.blade_pub.publish(Bool(data=False))

    def _stop_actuators(self):
        self._stop_motion_and_blade()
        self.charging_pub.publish(Bool(data=False))

    def _inner_bounds(self):
        margin = float(self.get_parameter('safety_margin').value)
        return (
            float(self.get_parameter('min_x').value) + margin,
            float(self.get_parameter('min_y').value) + margin,
            float(self.get_parameter('max_x').value) - margin,
            float(self.get_parameter('max_y').value) - margin,
        )

    def _dock_point(self):
        return (
            float(self.get_parameter('dock_x').value),
            float(self.get_parameter('dock_y').value),
        )

    def _exclusions(self):
        xs = tuple(float(value) for value in self.get_parameter(
            'exclusion_xs'
        ).value)
        ys = tuple(float(value) for value in self.get_parameter(
            'exclusion_ys'
        ).value)
        radii = tuple(float(value) for value in self.get_parameter(
            'exclusion_radii'
        ).value)
        if not xs or len(xs) != len(ys) or len(xs) != len(radii):
            raise ValueError(
                'exclusion_xs, exclusion_ys and exclusion_radii must have '
                'the same non-zero length'
            )
        exclusions = tuple(
            CircleExclusion(x, y, radius)
            for x, y, radius in zip(xs, ys, radii)
        )
        clearance = float(
            self.get_parameter('exclusion_clearance').value
        )
        for index, first in enumerate(exclusions):
            for second in exclusions[index + 1:]:
                if math.hypot(first.x - second.x, first.y - second.y) <= (
                    first.radius + second.radius + 2.0 * clearance
                ):
                    raise ValueError(
                        'inflated exclusion zones must not overlap'
                    )
        return exclusions


def main(args=None):
    rclpy.init(args=args)
    node = MowerMission()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            try:
                node._stop_actuators()
            except Exception:
                pass
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
