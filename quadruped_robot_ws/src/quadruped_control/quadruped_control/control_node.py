"""ROS 2 state service and raw joint/gait command publisher."""

import math
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger

from quadruped_gait.trajectory import gait_targets
from quadruped_interfaces.msg import (
    GaitCommand, OperatorCommand, PowerState, RobotState, SafetyState,
)
from quadruped_interfaces.srv import SetState
from .command_limiter import MotionCommandLimiter
from .posture import POSTURES, interpolate_posture
from .state_machine import MotionStateMachine


ACTIVE_MOTION_STATES = {"WALK", "TROT"}


def motion_request_allowed(target, safety_received, command_enabled, reason=""):
    target = str(target).upper()
    if target not in ACTIVE_MOTION_STATES:
        return True, "non-motion transition allowed"
    if not safety_received:
        return False, "safety state not received"
    if not command_enabled:
        return False, f"safety gate not READY: {reason or 'commands disabled'}"
    return True, "safety gate ready"


class ControlNode(Node):
    def __init__(self):
        super().__init__("quadruped_control_node")
        self.declare_parameter("command_rate", 50.0)
        self.declare_parameter("step_frequency", 1.5)
        self.declare_parameter("initial_state", "IDLE")
        self.declare_parameter("max_linear_x", 0.5)
        self.declare_parameter("max_angular_z", 1.0)
        self.declare_parameter("max_linear_accel", 0.6)
        self.declare_parameter("max_angular_accel", 1.5)
        self.declare_parameter("posture_transition_seconds", 1.0)
        self.machine = MotionStateMachine()
        initial_state = str(self.get_parameter("initial_state").value).upper()
        if initial_state != "IDLE":
            result = self.machine.request(initial_state)
            if not result.accepted:
                raise ValueError(f"invalid initial_state: {initial_state}")
        self.limiter = MotionCommandLimiter(
            self.get_parameter("max_linear_x").value,
            self.get_parameter("max_angular_z").value,
            self.get_parameter("max_linear_accel").value,
            self.get_parameter("max_angular_accel").value,
        )
        self.power_speed_limit = 1.0
        self.safety_received = False
        self.safety_ever_ready = False
        self.safety_command_enabled = False
        self.safety_reason = "waiting for safety state"
        self.started_at = time.monotonic()
        self.posture_started_at = self.started_at
        self.last_targets = dict(POSTURES.get(self.machine.state, POSTURES["IDLE"]))
        self.posture_from = dict(self.last_targets)
        self.detail = f"0.8.0 startup self-test passed; initial_state={self.machine.state}"
        self.joint_pub = self.create_publisher(
            JointState, "/quadruped/joint_commands/raw", 10
        )
        self.gait_pub = self.create_publisher(
            GaitCommand, "/quadruped/gait_commands/raw", 10
        )
        self.state_pub = self.create_publisher(
            RobotState, "/quadruped/robot_state", 10
        )
        self.create_service(SetState, "/quadruped/control/set_state", self._set_state)
        self.create_service(Trigger, "/quadruped/control/recover", self._recover)
        self.create_subscription(
            PowerState, "/quadruped/power_state", self._power_state, 10
        )
        self.create_subscription(
            SafetyState, "/quadruped/safety_state", self._safety_state, 10
        )
        self.create_subscription(
            OperatorCommand, "/quadruped/operator_command", self._operator_command, 10
        )
        rate = float(self.get_parameter("command_rate").value)
        self.command_period = 1.0 / rate
        self.create_timer(self.command_period, self._publish)

    def _begin_posture(self):
        self.posture_from = dict(self.last_targets)
        self.posture_started_at = time.monotonic()

    def _power_state(self, message):
        self.power_speed_limit = max(0.0, min(1.0, float(message.speed_limit_ratio)))

    def _safety_state(self, message):
        self.safety_received = True
        self.safety_command_enabled = bool(message.command_enabled)
        self.safety_reason = str(message.reason)
        if self.safety_command_enabled and not bool(message.stop_latched):
            self.safety_ever_ready = True
        if (
            bool(message.stop_latched)
            and self.safety_ever_ready
            and self.machine.state != "SAFE_STOP"
        ):
            self.machine.emergency_stop(self.safety_reason or "safety stop latched")
            self.limiter.reset()
            self.detail = f"safety stop latched: {self.safety_reason}"

    def _recover(self, _request, response):
        if not self.safety_received or not self.safety_command_enabled:
            response.success = False
            response.message = (
                "safety gate not READY: " + (self.safety_reason or "commands disabled")
            )
            return response
        result = self.machine.recover()
        response.success = result.accepted
        response.message = result.message
        if result.accepted:
            self.limiter.reset()
            self._begin_posture()
            self.started_at = time.monotonic()
            self.detail = "control recovered to STAND; send a new WALK/TROT command"
        return response

    def _operator_command(self, message):
        if message.emergency_stop:
            return
        allowed, reason = motion_request_allowed(
            message.mapped_target, self.safety_received,
            self.safety_command_enabled, self.safety_reason,
        )
        if not allowed:
            self.detail = f"operator command rejected: {reason}"
            return
        if self.machine.state == "SAFE_STOP":
            self.detail = "operator command rejected: explicit control recovery required"
            return
        if message.mapped_target in ACTIVE_MOTION_STATES and not all(
            math.isfinite(float(value)) for value in (message.linear_x, message.angular_z)
        ):
            self.detail = "operator command rejected: motion values must be finite"
            return
        result = self.machine.request(message.mapped_target)
        if result.accepted:
            target = message.mapped_target
            if target in ACTIVE_MOTION_STATES:
                limited = self.limiter.set_target(message.linear_x, message.angular_z)
                suffix = " (clamped)" if limited.clamped else ""
            else:
                self.limiter.reset()
                self._begin_posture()
                suffix = ""
            self.started_at = time.monotonic()
            self.detail = (
                f"operator {message.source} sequence {message.sequence}: "
                f"{result.message}{suffix}"
            )

    def _set_state(self, request, response):
        target = request.target_state.upper()
        if self.machine.state == "SAFE_STOP":
            response.accepted = False
            response.error_code = 7
            response.message = "control recovery required: call /quadruped/control/recover"
            return response
        limited = None
        if target in ACTIVE_MOTION_STATES:
            if not all(math.isfinite(v) for v in (request.linear_x, request.angular_z)):
                response.accepted = False
                response.error_code = 4
                response.message = "motion values must be finite"
                return response
            allowed, reason = motion_request_allowed(
                target, self.safety_received,
                self.safety_command_enabled, self.safety_reason,
            )
            if not allowed:
                response.accepted = False
                response.error_code = 6
                response.message = reason
                return response
        result = self.machine.request(target)
        if result.accepted:
            if target in ACTIVE_MOTION_STATES:
                limited = self.limiter.set_target(request.linear_x, request.angular_z)
            else:
                self.limiter.reset()
                self._begin_posture()
            self.started_at = time.monotonic()
            if limited and limited.clamped:
                self.detail = (
                    f"{result.message}; command clamped to "
                    f"linear_x={limited.linear_x:.3f}, angular_z={limited.angular_z:.3f}"
                )
            else:
                self.detail = result.message
        response.accepted = result.accepted
        response.error_code = result.error_code
        response.message = self.detail if result.accepted else result.message
        return response

    def _publish(self):
        stamp = self.get_clock().now().to_msg()
        state = self.machine.state
        active = state in {"WALK", "TROT"}
        frequency = float(self.get_parameter("step_frequency").value)
        phase = ((time.monotonic() - self.started_at) * frequency) % 1.0
        if active:
            command = self.limiter.step(self.command_period)
            effective_linear_x = command.linear_x * self.power_speed_limit
            targets, contacts, phase_name = gait_targets(
                state, phase, effective_linear_x, command.angular_z
            )
        else:
            effective_linear_x = 0.0
            command = None
            if state in POSTURES:
                duration = float(self.get_parameter("posture_transition_seconds").value)
                elapsed = time.monotonic() - self.posture_started_at
                progress = 1.0 if duration <= 0.0 else min(1.0, elapsed / duration)
                targets = interpolate_posture(self.posture_from, POSTURES[state], progress)
            else:
                targets = dict(self.last_targets)
            contacts = {leg: True for leg in ("front_left", "front_right", "rear_left", "rear_right")}
            phase_name = "ALL_STANCE"
        self.last_targets = dict(targets)

        joints = JointState()
        joints.header.stamp = stamp
        joints.name = list(targets)
        joints.position = list(targets.values())
        self.joint_pub.publish(joints)

        gait = GaitCommand()
        gait.header.stamp = stamp
        gait.gait_name = state if active else "NONE"
        gait.phase_name = phase_name
        gait.linear_x = effective_linear_x if active else 0.0
        gait.linear_y = 0.0
        gait.angular_z = command.angular_z if active else 0.0
        gait.active = active
        self.gait_pub.publish(gait)

        message = RobotState()
        message.header.stamp = stamp
        message.state_name = state
        message.gait_name = gait.gait_name
        message.command_active = active
        message.linear_x = gait.linear_x
        message.angular_z = gait.angular_z
        message.error_code = 0
        message.detail = (
            self.detail
            + f"; contacts={sum(contacts.values())}; power_speed_limit={self.power_speed_limit:.2f}"
            + (
                f"; command={command.linear_x:.3f},{command.angular_z:.3f}"
                f"; target={self.limiter.target_linear_x:.3f},{self.limiter.target_angular_z:.3f}"
                if command else ""
            )
        )
        self.state_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = ControlNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
