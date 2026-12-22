"""ROS-independent navigation telemetry and obstacle state transitions."""

import time


class NavigationTelemetry:
    """Track navigation transitions and cumulative recovery evidence."""

    def __init__(self, backend='deterministic', clock=time.monotonic):
        if backend not in {'deterministic', 'nav2'}:
            raise ValueError(
                'navigation backend must be nav2 or deterministic'
            )
        self.backend = backend
        self.clock = clock
        self.state = 'IDLE'
        self.message = 'ready'
        self.replan_count = 0
        self.recovery_count = 0
        self.obstacle_stop_count = 0
        self.skipped_segment_count = 0
        self.blocked_duration = 0.0
        self.blocked_since = None
        self.previous_proximity = ''

    def reset(self):
        backend = self.backend
        clock = self.clock
        self.__init__(backend, clock)

    def observe_proximity(self, state, now=None):
        now = self.clock() if now is None else float(now)
        state = str(state).strip().upper()
        if state in {'STOP', 'STALE'}:
            if state == 'STOP' and self.previous_proximity != 'STOP':
                self.obstacle_stop_count += 1
            if self.blocked_since is None:
                self.blocked_since = now
            self.state = 'BLOCKED'
            self.message = (
                'sensor data stale'
                if state == 'STALE'
                else 'obstacle inside stop distance'
            )
        elif state == 'SLOW':
            self._finish_block(now)
            self.state = 'AVOIDING'
            self.message = 'local obstacle avoidance active'
        elif state == 'CLEAR':
            self._finish_block(now)
            self.state = 'NAVIGATING'
            self.message = 'path execution active'
        self.previous_proximity = state
        return self.state

    def record_replan(self, now=None):
        now = self.clock() if now is None else float(now)
        self._finish_block(now)
        self.replan_count += 1
        self.state = 'REPLANNING'
        self.message = 'clearing costmaps and resubmitting path'

    def record_recovery(self):
        self.recovery_count += 1
        self.state = 'RECOVERING'
        self.message = 'navigation recovery active'

    def record_skip(self):
        self.skipped_segment_count += 1
        self.message = 'current coverage segment skipped by operator'

    def close(self, now=None):
        now = self.clock() if now is None else float(now)
        self._finish_block(now)

    def current_blocked_duration(self, now=None):
        now = self.clock() if now is None else float(now)
        active = (
            max(0.0, now - self.blocked_since)
            if self.blocked_since is not None else 0.0
        )
        return self.blocked_duration + active

    def _finish_block(self, now):
        if self.blocked_since is not None:
            self.blocked_duration += max(0.0, now - self.blocked_since)
            self.blocked_since = None
