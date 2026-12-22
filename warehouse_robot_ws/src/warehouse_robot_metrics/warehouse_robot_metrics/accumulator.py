"""ROS-independent mission metric accumulation."""

import math


class MissionAccumulator:
    """Accumulate distance, retries and distinct safety-stop events."""

    def __init__(self):
        self.active = False
        self.mission_id = ''
        self.started_at = 0.0
        self.distance_m = 0.0
        self.last_pose = None
        self.safety_event_count = 0
        self.last_safety_reason = None
        self.retry_count = 0
        self.scenario_name = 'unknown'
        self.map_id = 'unknown'
        self.map_checksum = 'unknown'

    def start(
        self,
        mission_id,
        timestamp,
        scenario_name,
        map_id,
        map_checksum='unknown',
    ):
        if not mission_id:
            raise ValueError('mission_id must not be empty')
        self.active = True
        self.mission_id = str(mission_id)
        self.started_at = float(timestamp)
        self.distance_m = 0.0
        self.last_pose = None
        self.safety_event_count = 0
        self.last_safety_reason = None
        self.retry_count = 0
        self.scenario_name = str(scenario_name)
        self.map_id = str(map_id)
        self.map_checksum = str(map_checksum)

    def update_pose(self, x, y):
        if not self.active:
            return
        point = (float(x), float(y))
        if self.last_pose is not None:
            step = math.hypot(
                point[0] - self.last_pose[0], point[1] - self.last_pose[1]
            )
            # Reject impossible telemetry jumps from distance KPIs.
            if step <= 2.0:
                self.distance_m += step
        self.last_pose = point

    def update_retry_count(self, retry_count):
        if self.active:
            self.retry_count = max(self.retry_count, int(retry_count))

    def update_safety(self, reason):
        if not self.active:
            return
        reason = str(reason)
        blocked = (
            reason == 'safety_latched'
            or reason.endswith('_stale')
            or reason == 'localization_unhealthy'
            or reason.endswith('_invalid_value')
            or reason.endswith('_timestamp_future')
            or reason.endswith('_timestamp_invalid')
        )
        if blocked and reason != self.last_safety_reason:
            self.safety_event_count += 1
        self.last_safety_reason = reason if blocked else None

    def finish(self, timestamp, final_state, error_code):
        if not self.active:
            raise RuntimeError('no active mission')
        result = {
            'mission_id': self.mission_id,
            'final_state': str(final_state),
            'error_code': int(error_code),
            'duration_sec': max(float(timestamp) - self.started_at, 0.0),
            'distance_m': self.distance_m,
            'safety_event_count': self.safety_event_count,
            'retry_count': self.retry_count,
            'scenario_name': self.scenario_name,
            'map_id': self.map_id,
            'map_checksum': self.map_checksum,
        }
        self.active = False
        return result
