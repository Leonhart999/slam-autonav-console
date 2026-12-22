"""ROS 2 safety command gate and explicit reset service."""

import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger

from quadruped_interfaces.msg import (
    ActuatorState, CommunicationState, ControlMetrics, EstimationState,
    GaitCommand, HmiState, OperatorCommand, PerceptionState, PowerState,
    ReliabilityState, RobotState, SafetyState, SensorHealthState,
)
from .logic import SafetySupervisor, validate_gait_command, validate_joint_command


class SafetyNode(Node):
    def __init__(self):
        super().__init__("quadruped_safety_node")
        self.declare_parameter("startup_grace_seconds", 1.0)
        self.declare_parameter("transition_grace_seconds", 5.0)
        self.declare_parameter("unstable_debounce_seconds", 0.5)
        self.started_at = time.monotonic()
        self.unstable_since = None
        self.motion_state = None
        self.motion_state_changed_at = self.started_at
        self.supervisor = SafetySupervisor()
        self.joint_pub = self.create_publisher(
            JointState, "/quadruped/joint_commands/safe", 10
        )
        self.gait_pub = self.create_publisher(
            GaitCommand, "/quadruped/gait_commands/safe", 10
        )
        self.state_pub = self.create_publisher(
            SafetyState, "/quadruped/safety_state", 10
        )
        self.create_subscription(
            EstimationState, "/quadruped/estimation_state", self._estimate, 20
        )
        self.create_subscription(
            RobotState, "/quadruped/robot_state", self._robot_state, 20
        )
        self.create_subscription(
            PerceptionState, "/quadruped/perception_state", self._perception, 20
        )
        self.create_subscription(
            ControlMetrics, "/quadruped/control_metrics", self._control_metrics, 20
        )
        self.create_subscription(
            ActuatorState, "/quadruped/actuator_state", self._actuator_state, 20
        )
        self.create_subscription(
            PowerState, "/quadruped/power_state", self._power_state, 20
        )
        self.create_subscription(
            CommunicationState,
            "/quadruped/communication_state",
            self._communication_state,
            20,
        )
        self.create_subscription(HmiState, "/quadruped/hmi_state", self._hmi_state, 20)
        self.create_subscription(
            ReliabilityState,
            "/quadruped/reliability_state",
            self._reliability_state,
            20,
        )
        self.create_subscription(
            SensorHealthState,
            "/quadruped/sensor_health_state",
            self._sensor_health_state,
            20,
        )
        self.create_subscription(
            OperatorCommand,
            "/quadruped/operator_command",
            self._operator_command,
            20,
        )
        self.create_subscription(
            JointState, "/quadruped/joint_commands/raw", self._joints, 20
        )
        self.create_subscription(
            GaitCommand, "/quadruped/gait_commands/raw", self._gait, 20
        )
        self.create_service(Trigger, "/quadruped/safety/reset", self._reset)
        self.create_service(
            Trigger, "/quadruped/safety/emergency_stop", self._emergency_stop
        )
        self.create_timer(0.05, self._publish_state)

    def _estimate(self, message):
        now = time.monotonic()
        grace = float(self.get_parameter("startup_grace_seconds").value)
        if (
            message.state != EstimationState.STABLE
            and now - self.started_at < grace
        ):
            return
        transition_grace = float(self.get_parameter("transition_grace_seconds").value)
        if (
            message.state in {EstimationState.WARNING, EstimationState.UNSTABLE}
            and now - self.motion_state_changed_at < transition_grace
        ):
            return
        if message.state == EstimationState.UNSTABLE:
            self.unstable_since = self.unstable_since or now
            debounce = float(self.get_parameter("unstable_debounce_seconds").value)
            if now - self.unstable_since < debounce:
                return
        else:
            self.unstable_since = None
        self.supervisor.update_estimation(message.state, message.reason)

    def _robot_state(self, message):
        if message.state_name != self.motion_state:
            self.motion_state = message.state_name
            self.motion_state_changed_at = time.monotonic()
            self.unstable_since = None

    def _perception(self, message):
        if (
            message.state in {PerceptionState.STALE, PerceptionState.UNSAFE}
            and not self.supervisor.decision().stop_latched
        ):
            self.supervisor.reject(f"perception {message.state_name}: {message.reason}")

    def _control_metrics(self, message):
        if not message.safe_to_execute and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"control {message.state_name}: {message.reason}")

    def _actuator_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"actuator {message.state_name}: {message.reason}")

    def _power_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"power {message.state_name}: {message.reason}")

    def _communication_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"communication {message.state_name}: {message.reason}")

    def _hmi_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"HMI {message.state_name}: {message.reason}")

    def _reliability_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"reliability {message.state_name}: {message.reason}")

    def _sensor_health_state(self, message):
        if not message.safe_to_operate and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(f"sensor health {message.state_name}: {message.reason}")

    def _operator_command(self, message):
        if message.emergency_stop and not self.supervisor.decision().stop_latched:
            self.supervisor.reject(
                f"operator emergency stop from {message.source} sequence {message.sequence}"
            )

    def _joints(self, message):
        valid, reason = validate_joint_command(message.name, message.position)
        if not valid:
            self.supervisor.reject(reason)
        if valid and self.supervisor.decision().command_enabled:
            self.joint_pub.publish(message)

    def _gait(self, message):
        valid, reason = validate_gait_command(
            message.linear_x, message.linear_y, message.angular_z, message.active
        )
        if not valid:
            self.supervisor.reject(reason)
        if valid and self.supervisor.decision().command_enabled:
            self.gait_pub.publish(message)
            return
        stop = GaitCommand()
        stop.header.stamp = self.get_clock().now().to_msg()
        stop.gait_name = "NONE"
        stop.phase_name = "ALL_STANCE"
        stop.active = False
        self.gait_pub.publish(stop)

    def _reset(self, request, response):
        del request
        response.success, response.message = self.supervisor.reset()
        return response

    def _emergency_stop(self, request, response):
        del request
        decision = self.supervisor.reject("remote emergency stop requested")
        response.success = decision.stop_latched
        response.message = decision.reason
        return response

    def _publish_state(self):
        decision = self.supervisor.decision()
        message = SafetyState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.mode = decision.mode
        message.mode_name = decision.mode_name
        message.command_enabled = decision.command_enabled
        message.stop_latched = decision.stop_latched
        message.rejected_command_count = self.supervisor.rejected_command_count
        message.reason = decision.reason
        self.state_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = SafetyNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
