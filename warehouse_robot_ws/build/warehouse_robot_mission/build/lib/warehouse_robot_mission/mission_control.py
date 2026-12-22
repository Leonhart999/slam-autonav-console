"""ROS-independent mission lifecycle and operator-control state machine."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ControlDecision:
    accepted: bool
    state: str
    message: str


class MissionControl:
    """Track one mission and validate pause, resume and cancel commands."""

    IDLE = 'IDLE'
    RUNNING = 'RUNNING'
    PAUSED = 'PAUSED'
    COMPLETED = 'COMPLETED'
    CANCELED = 'CANCELED'
    FAILED = 'FAILED'

    def __init__(self):
        self.mission_id = ''
        self.state = self.IDLE
        self.cancel_requested = False
        self.retry_count = 0

    @property
    def active(self):
        return self.state in (self.RUNNING, self.PAUSED)

    def start(self, mission_id):
        mission_id = str(mission_id).strip()
        if not mission_id:
            raise ValueError('mission_id must not be empty')
        if self.active:
            return ControlDecision(False, self.state, 'mission already active')
        self.mission_id = mission_id
        self.state = self.RUNNING
        self.cancel_requested = False
        self.retry_count = 0
        return ControlDecision(True, self.state, 'mission started')

    def pause(self, mission_id):
        mismatch = self._validate_id(mission_id)
        if mismatch:
            return mismatch
        if self.state != self.RUNNING:
            return ControlDecision(False, self.state, 'mission is not running')
        self.state = self.PAUSED
        return ControlDecision(True, self.state, 'mission paused')

    def resume(self, mission_id):
        mismatch = self._validate_id(mission_id)
        if mismatch:
            return mismatch
        if self.state != self.PAUSED:
            return ControlDecision(False, self.state, 'mission is not paused')
        self.state = self.RUNNING
        return ControlDecision(True, self.state, 'mission resumed')

    def cancel(self, mission_id):
        mismatch = self._validate_id(mission_id)
        if mismatch:
            return mismatch
        if not self.active:
            return ControlDecision(False, self.state, 'mission is not active')
        self.cancel_requested = True
        return ControlDecision(True, self.state, 'mission cancellation requested')

    def add_retry(self):
        if not self.active:
            raise RuntimeError('cannot retry an inactive mission')
        self.retry_count += 1

    def complete(self):
        self.state = self.COMPLETED
        self.cancel_requested = False

    def fail(self):
        self.state = self.FAILED
        self.cancel_requested = False

    def canceled(self):
        self.state = self.CANCELED
        self.cancel_requested = False

    def _validate_id(self, mission_id):
        if not self.mission_id or str(mission_id) != self.mission_id:
            return ControlDecision(False, self.state, 'mission_id does not match')
        return None
