"""ROS-independent safety arbitration logic."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyDecision:
    """The velocity and reason selected by the safety controller."""

    linear: float
    angular: float
    reason: str
    latched: bool


class SafetyController:
    """Limit commands and force zero velocity for stale or unsafe inputs."""

    def __init__(self, max_linear, max_angular, command_timeout):
        if max_linear <= 0.0 or max_angular <= 0.0:
            raise ValueError('velocity limits must be greater than zero')
        if command_timeout <= 0.0:
            raise ValueError('command timeout must be greater than zero')
        self.max_linear = float(max_linear)
        self.max_angular = float(max_angular)
        self.command_timeout = float(command_timeout)
        self.command_linear = 0.0
        self.command_angular = 0.0
        self.command_time = None
        self.emergency_stop = False
        self.bumper_pressed = False
        self.latched_stop = False
        self.external_stop_reason = None

    def set_command(self, linear, angular, timestamp):
        self.command_linear = self._clamp(
            float(linear), -self.max_linear, self.max_linear
        )
        self.command_angular = self._clamp(
            float(angular), -self.max_angular, self.max_angular
        )
        self.command_time = float(timestamp)

    def set_emergency_stop(self, active):
        self.emergency_stop = bool(active)
        self.latched_stop = self.latched_stop or self.emergency_stop

    def set_bumper(self, active):
        self.bumper_pressed = bool(active)
        self.latched_stop = self.latched_stop or self.bumper_pressed

    def set_external_stop(self, reason=None):
        """Apply a non-latching stop, normally from a freshness gate."""
        self.external_stop_reason = str(reason) if reason else None

    def reset(self):
        if self.emergency_stop or self.bumper_pressed:
            return False
        if self.external_stop_reason:
            return False
        self.latched_stop = False
        return True

    def decide(self, timestamp):
        if self.latched_stop:
            return SafetyDecision(0.0, 0.0, 'safety_latched', True)
        if self.external_stop_reason:
            return SafetyDecision(
                0.0, 0.0, self.external_stop_reason, False
            )
        if self.command_time is None:
            return SafetyDecision(0.0, 0.0, 'no_command', False)
        age = float(timestamp) - self.command_time
        if age < 0.0 or age > self.command_timeout:
            return SafetyDecision(0.0, 0.0, 'command_timeout', False)
        return SafetyDecision(
            self.command_linear,
            self.command_angular,
            'command_allowed',
            False,
        )

    @staticmethod
    def _clamp(value, lower, upper):
        return min(max(value, lower), upper)
