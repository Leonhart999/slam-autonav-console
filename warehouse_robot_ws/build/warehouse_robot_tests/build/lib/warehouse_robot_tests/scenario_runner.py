"""Run YAML scenarios through ROS services/actions and write test evidence."""

from pathlib import Path
from importlib.metadata import PackageNotFoundError, version
import threading
import time

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Pose2D
import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import Int32
from std_srvs.srv import Trigger
from warehouse_robot_interfaces.action import ExecuteMission, RunScenario
from warehouse_robot_interfaces.msg import (
    LocalizationStatus,
    MissionStatus,
    SafetyStatus,
)
from warehouse_robot_interfaces.srv import (
    ApplyFault,
    ClearFault,
    SetScenario,
)
from warehouse_robot_visualization.warehouse_layout import MISSION_PRESETS

from warehouse_robot_tests.result_writer import write_results
from warehouse_robot_tests.scenario_model import load_scenario


class ScenarioRunner(Node):
    """Action server for repeatable functional scenario execution."""

    def __init__(self):
        super().__init__('warehouse_scenario_runner')
        self.declare_parameter('scenario_timeout_sec', 360.0)
        self.declare_parameter(
            'default_result_directory', '/tmp/warehouse_robot_scenario_results'
        )
        self.callback_group = ReentrantCallbackGroup()
        self.lock = threading.Lock()
        self.running = False
        self.collision_count = 0
        self.safety_latched_seen = False
        self.mission_status = None
        self.localized = False
        self.localization_status = None
        try:
            self.software_version = version('warehouse_robot_tests')
        except PackageNotFoundError:
            self.software_version = 'development'

        self.create_subscription(
            Int32, '/simulation/collision_count', self.on_collision, 10
        )
        self.create_subscription(
            SafetyStatus, '/warehouse/safety_status', self.on_safety, 10
        )
        self.create_subscription(
            MissionStatus, '/warehouse/mission_status', self.on_mission, 10
        )
        self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self.on_localization,
            10,
        )
        self.reset_client = self.create_client(Trigger, '/simulation/reset')
        self.localization_reset_client = self.create_client(
            Trigger, '/warehouse/localization/reset'
        )
        self.scenario_client = self.create_client(
            SetScenario, '/simulation/set_scenario'
        )
        self.fault_client = self.create_client(
            ApplyFault, '/fault_injector/apply'
        )
        self.clear_fault_client = self.create_client(
            ClearFault, '/fault_injector/clear'
        )
        self.mission_client = ActionClient(
            self,
            ExecuteMission,
            '/warehouse/execute_mission',
            callback_group=self.callback_group,
        )
        self.server = ActionServer(
            self,
            RunScenario,
            '/warehouse/run_scenario',
            execute_callback=self.execute,
            goal_callback=self.accept_goal,
            cancel_callback=lambda _: CancelResponse.ACCEPT,
            callback_group=self.callback_group,
        )
        self.get_logger().info('YAML scenario runner ready')

    def on_collision(self, message):
        self.collision_count = int(message.data)

    def on_safety(self, message):
        self.safety_latched_seen = self.safety_latched_seen or message.latched

    def on_mission(self, message):
        self.mission_status = message

    def on_localization(self, message):
        self.localized = bool(message.localized)
        self.localization_status = message

    def accept_goal(self, goal_request):
        try:
            load_scenario(self._resolve_path(goal_request.scenario_file))
        except (OSError, ValueError) as error:
            self.get_logger().error(f'Scenario rejected: {error}')
            return GoalResponse.REJECT
        with self.lock:
            if self.running:
                return GoalResponse.REJECT
            self.running = True
        return GoalResponse.ACCEPT

    def execute(self, goal_handle):
        result = RunScenario.Result()
        try:
            scenario = load_scenario(
                self._resolve_path(goal_handle.request.scenario_file)
            )
            repeats = max(int(goal_handle.request.repeats), 1)
            output = (
                goal_handle.request.result_dir
                or str(self.get_parameter('default_result_directory').value)
            )
            records = []
            for iteration in range(1, repeats + 1):
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'scenario canceled'
                    return result
                feedback = RunScenario.Feedback()
                feedback.stage = 'PREPARING'
                feedback.progress = float((iteration - 1) / repeats)
                feedback.iteration = iteration
                goal_handle.publish_feedback(feedback)
                records.append(
                    self._run_once(scenario, iteration, goal_handle)
                )
            paths = write_results(scenario.name, records, output)
            result.success = all(record['passed'] for record in records)
            result.report_path = paths['report']
            result.message = (
                f"{sum(record['passed'] for record in records)}/{repeats} passed; "
                f"JUnit: {paths['junit']}; JSON: {paths['json']}"
            )
            if result.success:
                goal_handle.succeed()
            else:
                goal_handle.abort()
            return result
        except Exception as error:  # pragma: no cover - defensive ROS boundary
            self.get_logger().error(f'Scenario execution failed: {error}')
            goal_handle.abort()
            result.success = False
            result.message = str(error)
            return result
        finally:
            self._clear_fault()
            with self.lock:
                self.running = False

    def _run_once(self, scenario, iteration, run_handle):
        started = time.monotonic()
        self.collision_count = 0
        self.safety_latched_seen = False
        self.mission_status = None

        reset = self._call(self.reset_client, Trigger.Request(), 5.0)
        if reset is None or not reset.success:
            return self._record(
                iteration, started, False, 'NOT_RUN', 0,
                'simulation reset failed'
            )
        scenario_request = SetScenario.Request()
        scenario_request.scenario_name = scenario.warehouse_scenario
        switched = self._call(self.scenario_client, scenario_request, 5.0)
        if switched is None or not switched.success:
            return self._record(
                iteration, started, False, 'NOT_RUN', 0,
                'scenario switch failed'
            )
        self.localized = False
        localized = self._call(
            self.localization_reset_client, Trigger.Request(), 5.0
        )
        if localized is None or not localized.success:
            return self._record(
                iteration, started, False, 'NOT_RUN', 0,
                'localization reset failed'
            )
        localization_deadline = time.monotonic() + 15.0
        while not self.localized and time.monotonic() < localization_deadline:
            time.sleep(0.05)
        if not self.localized:
            return self._record(
                iteration, started, False, 'NOT_RUN', 103,
                'localization did not become healthy'
            )
        self._clear_fault()
        fault = scenario.data.get('fault')
        if fault:
            request = ApplyFault.Request()
            request.fault_type = str(fault['fault_type'])
            request.value = float(fault.get('value', 0.0))
            request.duration_sec = float(fault.get('duration_sec', 0.0))
            applied = self._call(self.fault_client, request, 5.0)
            if applied is None or not applied.accepted:
                return self._record(
                    iteration, started, False, 'NOT_RUN', 0,
                    'fault application failed'
                )
        time.sleep(0.75)

        feedback = RunScenario.Feedback()
        feedback.stage = 'RUNNING'
        feedback.progress = float((iteration - 0.5) / max(iteration, 1))
        feedback.iteration = iteration
        run_handle.publish_feedback(feedback)
        accepted, final_state = self._execute_mission(scenario)
        error_code = (
            int(self.mission_status.error_code) if self.mission_status else 0
        )
        passed, message = self._evaluate(
            scenario.expected, accepted, final_state
        )
        return self._record(
            iteration, started, passed, final_state, error_code, message
        )

    def _execute_mission(self, scenario):
        if not self.mission_client.wait_for_server(timeout_sec=10.0):
            return False, 'NAV2_UNAVAILABLE'
        mission = scenario.data.get('mission') or {'preset': 'cross_zone'}
        if 'preset' in mission:
            values = MISSION_PRESETS[mission['preset']]
        else:
            values = {
                name: (
                    float(mission[name]['x']),
                    float(mission[name]['y']),
                    float(mission[name]['theta']),
                )
                for name in ('pickup', 'dropoff', 'charger')
            }
        goal = ExecuteMission.Goal()
        for name in ('pickup', 'dropoff', 'charger'):
            point = values[name]
            setattr(
                goal,
                name,
                Pose2D(x=float(point[0]), y=float(point[1]), theta=float(point[2])),
            )
        send_future = self.mission_client.send_goal_async(goal)
        if not self._wait_future(send_future, 10.0):
            return False, 'GOAL_TIMEOUT'
        handle = send_future.result()
        if handle is None or not handle.accepted:
            return False, 'REJECTED'
        result_future = handle.get_result_async()
        timeout = float(self.get_parameter('scenario_timeout_sec').value)
        if not self._wait_future(result_future, timeout):
            handle.cancel_goal_async()
            return True, 'TIMEOUT'
        return True, result_future.result().result.final_state

    def _evaluate(self, expected, accepted, final_state):
        failures = []
        if expected.get('mission_goal') == 'rejected':
            if accepted:
                failures.append('mission should have been rejected')
        elif not accepted:
            failures.append('mission was unexpectedly rejected')
        if 'result' in expected and final_state != expected['result']:
            failures.append(
                f"expected result {expected['result']}, got {final_state}"
            )
        if 'planner' in expected and final_state != 'COMPLETED':
            failures.append(f'planner expectation not met: {final_state}')
        if 'collision_count' in expected and (
            self.collision_count != int(expected['collision_count'])
        ):
            failures.append(
                f"collision_count={self.collision_count}, expected "
                f"{expected['collision_count']}"
            )
        if expected.get('safety_latch') is False and self.safety_latched_seen:
            failures.append('unexpected safety latch')
        return not failures, '; '.join(failures) if failures else 'expectations met'

    def _record(
        self, iteration, started, passed, final_state, error_code, message
    ):
        return {
            'iteration': iteration,
            'passed': bool(passed),
            'final_state': str(final_state),
            'error_code': int(error_code),
            'collision_count': self.collision_count,
            'safety_latched_seen': self.safety_latched_seen,
            'duration_sec': time.monotonic() - started,
            'message': str(message),
            'software_version': self.software_version,
            'map_id': (
                self.localization_status.map_id
                if self.localization_status else 'unknown'
            ),
            'map_checksum': (
                self.localization_status.map_checksum
                if self.localization_status else 'unknown'
            ),
            'mission_id': (
                self.mission_status.mission_id
                if self.mission_status else ''
            ),
        }

    def _resolve_path(self, requested):
        candidate = Path(requested)
        if candidate.is_file():
            return candidate
        name = candidate.name
        if not name.endswith('.yaml'):
            name += '.yaml'
        share = Path(get_package_share_directory('warehouse_robot_tests'))
        return share / 'scenarios' / name

    def _call(self, client, request, timeout):
        if not client.wait_for_service(timeout_sec=timeout):
            return None
        future = client.call_async(request)
        return future.result() if self._wait_future(future, timeout) else None

    def _clear_fault(self):
        response = self._call(self.clear_fault_client, ClearFault.Request(), 2.0)
        return response is not None and response.success

    @staticmethod
    def _wait_future(future, timeout):
        deadline = time.monotonic() + timeout
        while rclpy.ok() and not future.done() and time.monotonic() < deadline:
            time.sleep(0.02)
        return future.done()

    def destroy_node(self):
        self.server.destroy()
        self.mission_client.destroy()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ScenarioRunner()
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
