"""Pure joint, gait, and state-estimate safety rules."""

from dataclasses import dataclass
import math

from quadruped_control.posture import JOINT_NAMES


READY = 0
WARNING_MODE = 1
SAFE_STOP = 2
JOINT_LIMITS = {
    name: (
        (-0.75, 0.75) if name.endswith("hip_abduction")
        else (-1.20, 1.20) if name.endswith("hip_flexion")
        else (-2.60, 0.0)
    )
    for name in JOINT_NAMES
}


def validate_joint_command(names, positions):
    if len(names) != len(positions):
        return False, "joint name and position lengths differ"
    if len(names) != len(JOINT_LIMITS) or set(names) != set(JOINT_LIMITS):
        return False, "command must contain the complete 12-joint set"
    if len(set(names)) != len(names):
        return False, "duplicate joint name"
    for name, value in zip(names, positions):
        if not math.isfinite(value):
            return False, f"{name} command is not finite"
        lower, upper = JOINT_LIMITS[name]
        if value < lower or value > upper:
            return False, f"{name} command outside [{lower}, {upper}]"
    return True, "joint command valid"


def validate_gait_command(linear_x, linear_y, angular_z, active):
    values = (linear_x, linear_y, angular_z)
    if not all(math.isfinite(value) for value in values):
        return False, "gait velocity must be finite"
    if abs(linear_x) > 0.5 or abs(linear_y) > 0.2 or abs(angular_z) > 1.0:
        return False, "gait velocity exceeds 0.8.0 safety bounds"
    if not active and any(abs(value) > 1e-9 for value in values):
        return False, "inactive gait command must have zero velocity"
    return True, "gait command valid"


@dataclass(frozen=True)
class SafetyDecision:
    mode: int
    mode_name: str
    command_enabled: bool
    stop_latched: bool
    reason: str


class SafetySupervisor:
    def __init__(self):
        self.estimation_state = 4
        self.stop_latched = False
        self.rejected_command_count = 0
        self.reason = "waiting for valid estimation state"

    def update_estimation(self, state, reason=""):
        self.estimation_state = int(state)
        if self.estimation_state in {2, 3, 4}:
            self.stop_latched = True
            self.reason = reason or "unsafe or stale estimation state"
        elif self.estimation_state == 1 and not self.stop_latched:
            self.reason = reason or "reduced stability margin"
        elif not self.stop_latched:
            self.reason = reason or "commands enabled"
        return self.decision()

    def reject(self, reason):
        self.rejected_command_count += 1
        self.stop_latched = True
        self.reason = reason
        return self.decision()

    def reset(self):
        if self.estimation_state != 0:
            return False, "reset requires STABLE estimation"
        self.stop_latched = False
        self.reason = "explicit safety reset accepted"
        return True, self.reason

    def decision(self):
        if self.stop_latched:
            return SafetyDecision(SAFE_STOP, "SAFE_STOP", False, True, self.reason)
        if self.estimation_state == 1:
            return SafetyDecision(WARNING_MODE, "WARNING", True, False, self.reason)
        if self.estimation_state == 0:
            return SafetyDecision(READY, "READY", True, False, self.reason)
        return SafetyDecision(SAFE_STOP, "SAFE_STOP", False, True, self.reason)
