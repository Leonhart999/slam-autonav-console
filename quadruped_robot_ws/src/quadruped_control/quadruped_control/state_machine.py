"""Fail-explicit motion state machine used by ROS and offline scenarios."""

from dataclasses import dataclass


VALID_STATES = ("IDLE", "STAND", "LIE_DOWN", "WALK", "TROT", "SAFE_STOP")
TRANSITIONS = {
    "IDLE": {"STAND", "LIE_DOWN", "SAFE_STOP"},
    "STAND": {"IDLE", "LIE_DOWN", "WALK", "TROT", "SAFE_STOP"},
    "LIE_DOWN": {"IDLE", "STAND", "SAFE_STOP"},
    "WALK": {"STAND", "TROT", "SAFE_STOP"},
    "TROT": {"STAND", "WALK", "SAFE_STOP"},
    "SAFE_STOP": set(),
}


@dataclass(frozen=True)
class TransitionResult:
    accepted: bool
    state: str
    error_code: int
    message: str


class MotionStateMachine:
    def __init__(self):
        self.state = "IDLE"

    def request(self, target):
        target = str(target).upper()
        if target not in VALID_STATES:
            return TransitionResult(False, self.state, 1, f"unknown state {target}")
        if target == self.state:
            return TransitionResult(True, self.state, 0, "idempotent command")
        if target not in TRANSITIONS[self.state]:
            return TransitionResult(
                False, self.state, 2, f"illegal transition {self.state}->{target}"
            )
        self.state = target
        return TransitionResult(True, self.state, 0, "transition accepted")

    def emergency_stop(self, reason="safety request"):
        self.state = "SAFE_STOP"
        return TransitionResult(True, self.state, 0, reason)

    def reset(self):
        if self.state != "SAFE_STOP":
            return TransitionResult(False, self.state, 3, "reset requires SAFE_STOP")
        self.state = "IDLE"
        return TransitionResult(True, self.state, 0, "safety stop reset")

    def recover(self):
        if self.state != "SAFE_STOP":
            return TransitionResult(False, self.state, 3, "recovery requires SAFE_STOP")
        self.state = "STAND"
        return TransitionResult(True, self.state, 0, "control recovered to STAND")
