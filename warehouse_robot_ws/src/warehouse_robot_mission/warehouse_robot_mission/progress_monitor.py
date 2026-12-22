"""ROS-independent navigation progress watchdog."""

import math


class ProgressMonitor:
    """Detect a lack of meaningful distance reduction within a time window."""

    def __init__(self, timeout_sec, minimum_progress_m):
        self.timeout_sec = float(timeout_sec)
        self.minimum_progress_m = float(minimum_progress_m)
        if self.timeout_sec <= 0.0:
            raise ValueError('progress timeout must be positive')
        if self.minimum_progress_m <= 0.0:
            raise ValueError('minimum progress must be positive')
        self.reset()

    def reset(self):
        self.best_distance = math.inf
        self.last_progress_time = None

    def update(self, distance_remaining, timestamp):
        distance = float(distance_remaining)
        now = float(timestamp)
        if not math.isfinite(distance) or distance < 0.0:
            return False
        if not math.isfinite(now):
            raise ValueError('progress timestamp must be finite')
        if self.last_progress_time is None:
            self.best_distance = distance
            self.last_progress_time = now
            return True
        if distance <= self.best_distance - self.minimum_progress_m:
            self.best_distance = distance
            self.last_progress_time = now
            return True
        return False

    def stalled(self, timestamp):
        if self.last_progress_time is None:
            return False
        return float(timestamp) - self.last_progress_time > self.timeout_sec


class MovementMonitor:
    """Detect absence of translational robot movement."""

    def __init__(self, timeout_sec, minimum_movement_m):
        self.timeout_sec = float(timeout_sec)
        self.minimum_movement_m = float(minimum_movement_m)
        if self.timeout_sec <= 0.0:
            raise ValueError('movement timeout must be positive')
        if self.minimum_movement_m <= 0.0:
            raise ValueError('minimum movement must be positive')
        self.anchor = None
        self.last_movement_time = None

    def update(self, x, y, timestamp):
        point = (float(x), float(y))
        now = float(timestamp)
        if not all(math.isfinite(value) for value in (*point, now)):
            return False
        if self.anchor is None:
            self.anchor = point
            self.last_movement_time = now
            return True
        movement = math.hypot(
            point[0] - self.anchor[0], point[1] - self.anchor[1]
        )
        if movement >= self.minimum_movement_m:
            self.anchor = point
            self.last_movement_time = now
            return True
        return False

    def stalled(self, timestamp):
        if self.last_movement_time is None:
            return False
        return float(timestamp) - self.last_movement_time > self.timeout_sec
