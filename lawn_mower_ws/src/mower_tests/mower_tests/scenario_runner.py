"""Execute one YAML-defined mower scenario against a running SIL stack."""

import argparse
import math
import time

import rclpy
from mower_interfaces.action import ExecuteMowingMission
from mower_interfaces.msg import MissionStatus, VoiceEvent
from mower_interfaces.srv import (
    ControlMission,
    ManageObstacle,
    SetBattery,
    SetLocalizationFault,
    SetPerceptionFault,
)
from nav_msgs.msg import Odometry
from rclpy.action import ActionClient
from rclpy.node import Node
from std_msgs.msg import Bool
from std_srvs.srv import SetBool, Trigger

from mower_tests.result_writer import write_result
from mower_tests.scenario_model import load_scenario


class ScenarioRunner(Node):
    def __init__(self):
        super().__init__('mower_scenario_runner')
        self.voice_events = []
        self.mission_states = []
        self.latest_status = MissionStatus()
        self.pose = None
        self.contact = False
        self.contact_count = 0
        self.action_client = ActionClient(
            self,
            ExecuteMowingMission,
            '/mower/execute_mowing_mission',
        )
        self.reset_client = self.create_client(
            Trigger, '/mower/reset_simulation'
        )
        self.safety_reset_client = self.create_client(
            Trigger, '/mower/reset_safety'
        )
        self.battery_client = self.create_client(
            SetBattery, '/mower/set_battery'
        )
        self.control_client = self.create_client(
            ControlMission, '/mower/control_mission'
        )
        self.obstacle_client = self.create_client(
            SetBool, '/mower/sensors/set_obstacle'
        )
        self.dynamic_obstacle_client = self.create_client(
            ManageObstacle, '/mower/obstacles/manage'
        )
        self.rtk_client = self.create_client(
            SetBool, '/mower/sensors/set_rtk'
        )
        self.localization_client = self.create_client(
            SetLocalizationFault, '/mower/faults/set_localization'
        )
        self.perception_client = self.create_client(
            SetPerceptionFault, '/mower/faults/set_perception'
        )
        self.sensor_clients = {
            name: self.create_client(
                SetBool, f'/mower/sensors/set_{name}'
            )
            for name in ('lidar', 'ultrasonic', 'camera')
        }
        self.lifted_pub = self.create_publisher(
            Bool, '/mower/lifted', 10
        )
        self.estop_pub = self.create_publisher(
            Bool, '/emergency_stop', 10
        )
        self.bumper_pub = self.create_publisher(
            Bool, '/bumper', 10
        )
        self.tilted_pub = self.create_publisher(
            Bool, '/mower/tilted', 10
        )
        self.create_subscription(
            Bool, '/mower/contact', self._contact, 10
        )
        self.create_subscription(
            VoiceEvent, '/mower/voice/event', self._voice_event, 20
        )
        self.create_subscription(
            MissionStatus,
            '/mower/mission_status',
            self._mission_status,
            20,
        )
        self.create_subscription(Odometry, '/odom', self._odometry, 20)

    def _voice_event(self, message):
        self.voice_events.append(message.event_id)

    def _mission_status(self, message):
        self.latest_status = message
        if not self.mission_states or self.mission_states[-1] != message.state:
            self.mission_states.append(message.state)

    def _odometry(self, message):
        orientation = message.pose.pose.orientation
        self.pose = (
            float(message.pose.pose.position.x),
            float(message.pose.pose.position.y),
            2.0 * math.atan2(orientation.z, orientation.w),
        )

    def _contact(self, message):
        value = bool(message.data)
        if value and not self.contact:
            self.contact_count += 1
        self.contact = value

    def _publish_input(self, publisher, value):
        for _ in range(3):
            publisher.publish(Bool(data=value))
            rclpy.spin_once(self, timeout_sec=0.02)

    def _clear_faults(self):
        if self.localization_client.wait_for_service(timeout_sec=0.2):
            request = SetLocalizationFault.Request()
            request.mode = 'none'
            self._call(self.localization_client, request)
        if self.perception_client.wait_for_service(timeout_sec=0.2):
            request = SetPerceptionFault.Request()
            request.mode = 'none'
            self._call(self.perception_client, request)

    def run(self, scenario):
        self.voice_events.clear()
        self.mission_states.clear()
        self.contact = False
        self.contact_count = 0
        self._reset_dynamic_obstacles()
        self._call(self.reset_client, Trigger.Request())
        self._clear_faults()
        if self.obstacle_client.wait_for_service(timeout_sec=0.2):
            self._call(self.obstacle_client, SetBool.Request(data=False))
        for name in ('lidar', 'ultrasonic', 'camera'):
            client = self.sensor_clients[name]
            if client.wait_for_service(timeout_sec=0.2):
                self._call(client, SetBool.Request(data=True))
        if self.rtk_client.wait_for_service(timeout_sec=0.2):
            self._call(self.rtk_client, SetBool.Request(data=True))
        reset_response = None
        for _ in range(5):
            self._publish_input(self.lifted_pub, False)
            self._publish_input(self.estop_pub, False)
            self._publish_input(self.bumper_pub, False)
            self._publish_input(self.tilted_pub, False)
            reset_response = self._call(
                self.safety_reset_client, Trigger.Request()
            )
            if reset_response.success:
                break
        if reset_response is None or not reset_response.success:
            raise RuntimeError('unable to reset safety before scenario')
        rclpy.spin_once(self, timeout_sec=0.2)
        battery_request = SetBattery.Request()
        battery_request.percentage = scenario.initial_battery
        battery_response = self._call(self.battery_client, battery_request)
        if not battery_response.success:
            raise RuntimeError(battery_response.message)
        for _ in range(5):
            rclpy.spin_once(self, timeout_sec=0.1)
        if not self.action_client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('mowing Action server unavailable')
        goal = ExecuteMowingMission.Goal()
        goal.lawn_id = str(scenario.goal.get('lawn_id', 'simple_lawn_v1'))
        goal.target_coverage_ratio = float(
            scenario.goal.get('target_coverage_ratio', 0.98)
        )
        goal.cutting_width = float(scenario.goal.get('cutting_width', 0.42))
        goal.overlap_ratio = float(scenario.goal.get('overlap_ratio', 0.10))
        goal.sweep_angle = float(scenario.goal.get('sweep_angle', 0.0))
        goal.include_edge_pass = bool(
            scenario.goal.get('include_edge_pass', False)
        )
        goal.enable_recharge = bool(
            scenario.goal.get('enable_recharge', True)
        )
        send_future = self.action_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future, timeout_sec=5.0)
        goal_handle = send_future.result()
        if goal_handle is None or not goal_handle.accepted:
            raise RuntimeError('scenario goal was rejected')
        result_future = goal_handle.get_result_async()
        started = time.monotonic()
        next_event = 0
        while not result_future.done():
            elapsed = time.monotonic() - started
            if elapsed > scenario.timeout_sec:
                goal_handle.cancel_goal_async()
                raise RuntimeError('scenario timeout')
            while (
                next_event < len(scenario.events)
                and elapsed >= float(scenario.events[next_event]['at_sec'])
            ):
                self._apply_event(goal_handle, scenario.events[next_event])
                next_event += 1
            rclpy.spin_once(self, timeout_sec=0.1)
        response = result_future.result().result
        for _ in range(5):
            rclpy.spin_once(self, timeout_sec=0.05)
        expected = scenario.expected
        required_voice_events = list(
            expected.get('required_voice_events', [])
        )
        missing_voice_events = [
            event_id
            for event_id in required_voice_events
            if event_id not in self.voice_events
        ]
        required_states = list(expected.get('required_mission_states', []))
        missing_states = [
            state for state in required_states
            if state not in self.mission_states
        ]
        passed = (
            response.final_state == expected['final_state']
            and response.final_coverage_ratio
            >= float(expected.get('minimum_coverage_ratio', 0.0))
            and response.return_count
            >= int(expected.get('minimum_return_count', 0))
            and not missing_voice_events
            and not missing_states
            and int(self.latest_status.replan_count)
            >= int(expected.get('minimum_replan_count', 0))
            and int(self.latest_status.recovery_count)
            >= int(expected.get('minimum_recovery_count', 0))
            and int(self.latest_status.obstacle_stop_count)
            >= int(expected.get('minimum_obstacle_stop_count', 0))
            and self.contact_count
            >= int(expected.get('minimum_contact_count', 0))
            and (
                'maximum_contact_count' not in expected
                or self.contact_count
                <= int(expected['maximum_contact_count'])
            )
        )
        return {
            'scenario_id': scenario.scenario_id,
            'passed': passed,
            'final_state': response.final_state,
            'coverage_ratio': float(response.final_coverage_ratio),
            'return_count': int(response.return_count),
            'duration_sec': float(response.duration_sec),
            'traveled_distance': float(response.traveled_distance),
            'contact_count': int(self.contact_count),
            'message': response.message,
            'voice_events': list(self.voice_events),
            'missing_voice_events': missing_voice_events,
            'mission_states': list(self.mission_states),
            'missing_mission_states': missing_states,
            'replan_count': int(self.latest_status.replan_count),
            'recovery_count': int(self.latest_status.recovery_count),
            'obstacle_stop_count': int(
                self.latest_status.obstacle_stop_count
            ),
            'blocked_duration': float(
                self.latest_status.blocked_duration
            ),
        }

    def _apply_event(self, goal_handle, event):
        event_type = event['type']
        if event_type in {'pause', 'resume'}:
            request = ControlMission.Request()
            request.command = event_type
            self.control_client.call_async(request)
        elif event_type == 'cancel':
            goal_handle.cancel_goal_async()
        elif event_type == 'lifted':
            self._publish_input(
                self.lifted_pub, bool(event.get('value', True))
            )
        elif event_type == 'set_estop':
            self._publish_input(
                self.estop_pub, bool(event.get('value', True))
            )
        elif event_type == 'set_bumper':
            self._publish_input(
                self.bumper_pub, bool(event.get('value', True))
            )
        elif event_type == 'set_tilted':
            self._publish_input(
                self.tilted_pub, bool(event.get('value', True))
            )
        elif event_type == 'reset_safety':
            self._call(self.safety_reset_client, Trigger.Request())
        elif event_type == 'set_rtk':
            response = self._call(
                self.rtk_client,
                SetBool.Request(data=bool(event['value'])),
            )
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'set_localization_fault':
            request = SetLocalizationFault.Request()
            request.mode = str(event.get('mode', 'none'))
            request.drift_x = float(event.get('drift_x', 0.0))
            request.drift_y = float(event.get('drift_y', 0.0))
            request.drift_yaw = float(event.get('drift_yaw', 0.0))
            request.jump_x = float(event.get('jump_x', 0.0))
            request.jump_y = float(event.get('jump_y', 0.0))
            request.jump_yaw = float(event.get('jump_yaw', 0.0))
            response = self._call(self.localization_client, request)
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'set_perception_fault':
            request = SetPerceptionFault.Request()
            request.mode = str(event.get('mode', 'none'))
            if 'phantom_ahead' in event:
                if self.pose is None:
                    raise RuntimeError(
                        'odometry unavailable for phantom obstacle'
                    )
                distance = float(event['phantom_ahead'])
                request.phantom_x = (
                    self.pose[0] + distance * math.cos(self.pose[2])
                )
                request.phantom_y = (
                    self.pose[1] + distance * math.sin(self.pose[2])
                )
            else:
                request.phantom_x = float(event.get('phantom_x', 0.0))
                request.phantom_y = float(event.get('phantom_y', 0.0))
            request.phantom_radius = float(
                event.get('phantom_radius', 0.0)
            )
            response = self._call(self.perception_client, request)
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'set_battery':
            request = SetBattery.Request()
            request.percentage = float(event['percentage'])
            response = self._call(self.battery_client, request)
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'set_obstacle':
            response = self._call(
                self.obstacle_client,
                SetBool.Request(data=bool(event['value'])),
            )
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type in {'set_lidar', 'set_ultrasonic', 'set_camera'}:
            sensor = event_type.removeprefix('set_')
            response = self._call(
                self.sensor_clients[sensor],
                SetBool.Request(data=bool(event['value'])),
            )
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type in {
            'spawn_obstacle',
            'spawn_obstacle_ahead',
            'move_obstacle',
        }:
            request = ManageObstacle.Request()
            request.command = (
                'spawn'
                if event_type == 'spawn_obstacle_ahead'
                else event_type.removesuffix('_obstacle')
            )
            request.obstacle_id = str(event['obstacle_id'])
            if event_type == 'spawn_obstacle_ahead':
                if self.pose is None:
                    raise RuntimeError(
                        'odometry unavailable for relative obstacle'
                    )
                distance = float(event['distance'])
                request.x = self.pose[0] + distance * math.cos(self.pose[2])
                request.y = self.pose[1] + distance * math.sin(self.pose[2])
            else:
                request.x = float(event['x'])
                request.y = float(event['y'])
            request.radius = float(event['radius'])
            request.velocity_x = float(event.get('velocity_x', 0.0))
            request.velocity_y = float(event.get('velocity_y', 0.0))
            response = self._call(self.dynamic_obstacle_client, request)
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'remove_obstacle':
            request = ManageObstacle.Request()
            request.command = 'remove'
            request.obstacle_id = str(event['obstacle_id'])
            response = self._call(self.dynamic_obstacle_client, request)
            if not response.success:
                raise RuntimeError(response.message)
        elif event_type == 'reset_obstacles':
            self._reset_dynamic_obstacles()

    def _reset_dynamic_obstacles(self):
        if not self.dynamic_obstacle_client.wait_for_service(timeout_sec=0.5):
            return
        request = ManageObstacle.Request()
        request.command = 'reset'
        self._call(self.dynamic_obstacle_client, request)

    def _call(self, client, request):
        if not client.wait_for_service(timeout_sec=5.0):
            raise RuntimeError(f'service unavailable: {client.srv_name}')
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        if future.result() is None:
            raise RuntimeError(f'service call failed: {client.srv_name}')
        return future.result()


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--scenario', required=True)
    parser.add_argument('--output', default='/tmp/mower_scenario_results')
    parsed, ros_args = parser.parse_known_args(args)
    scenario = load_scenario(parsed.scenario)
    rclpy.init(args=ros_args)
    node = ScenarioRunner()
    try:
        result = node.run(scenario)
        paths = write_result(result, parsed.output)
        node.get_logger().info(f'scenario evidence: {paths[0]}')
        if not result['passed']:
            raise SystemExit(1)
    finally:
        try:
            node._publish_input(node.lifted_pub, False)
            node._publish_input(node.estop_pub, False)
            node._publish_input(node.bumper_pub, False)
            node._publish_input(node.tilted_pub, False)
            node._clear_faults()
            node._reset_dynamic_obstacles()
            for client in node.sensor_clients.values():
                if client.wait_for_service(timeout_sec=0.1):
                    node._call(client, SetBool.Request(data=True))
            if node.rtk_client.wait_for_service(timeout_sec=0.1):
                node._call(node.rtk_client, SetBool.Request(data=True))
            if node.safety_reset_client.wait_for_service(timeout_sec=0.1):
                node._call(node.safety_reset_client, Trigger.Request())
        except Exception:
            pass
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
