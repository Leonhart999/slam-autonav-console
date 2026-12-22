"""ROS-independent mission metrics accumulator."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import math
import time


@dataclass
class MissionSummary:
    task_id: str
    lawn_id: str
    software_version: str
    final_state: str
    started_at: str
    ended_at: str
    duration_sec: float
    traveled_distance: float
    blade_work_time: float
    initial_battery: float
    final_battery: float
    energy_consumed: float
    coverage_ratio: float
    missed_ratio: float
    repeated_coverage_ratio: float
    pause_count: int
    return_count: int
    replan_count: int
    recovery_count: int
    obstacle_stop_count: int
    skipped_segment_count: int
    blocked_duration: float
    stop_reason: str

    def to_dict(self):
        return asdict(self)


class MetricsAccumulator:
    """Accumulate distance, blade time and final business metrics."""

    def __init__(self, clock=time.monotonic, wall_clock=None):
        self.clock = clock
        self.wall_clock = wall_clock or (
            lambda: datetime.now(timezone.utc)
        )
        self.reset('', '', 1.0)

    def reset(
        self,
        task_id,
        lawn_id,
        initial_battery,
        software_version='0.5.0',
    ):
        self.task_id = task_id
        self.lawn_id = lawn_id
        self.software_version = software_version
        self.initial_battery = initial_battery
        self.started = self.clock()
        self.started_at = self.wall_clock().isoformat()
        self.last_pose = None
        self.distance = 0.0
        self.blade_enabled = False
        self.blade_started = None
        self.blade_time = 0.0
        self.last_battery = initial_battery
        self.energy_consumed = 0.0

    def add_pose(self, x, y):
        if self.last_pose is not None:
            self.distance += math.hypot(
                x - self.last_pose[0], y - self.last_pose[1]
            )
        self.last_pose = (x, y)

    def set_blade(self, enabled):
        enabled = bool(enabled)
        now = self.clock()
        if enabled and not self.blade_enabled:
            self.blade_started = now
        elif (
            not enabled
            and self.blade_enabled
            and self.blade_started is not None
        ):
            self.blade_time += now - self.blade_started
            self.blade_started = None
        self.blade_enabled = enabled

    def add_battery(self, percentage):
        """Accumulate discharge while excluding simulated charge gains."""
        percentage = float(percentage)
        if self.last_battery is not None and percentage < self.last_battery:
            self.energy_consumed += self.last_battery - percentage
        self.last_battery = percentage

    def finalize(
        self,
        final_state,
        final_battery,
        coverage_ratio,
        missed_ratio,
        repeated_ratio,
        pause_count,
        return_count,
        replan_count,
        recovery_count,
        obstacle_stop_count,
        skipped_segment_count,
        blocked_duration,
        stop_reason,
    ):
        self.set_blade(False)
        self.add_battery(final_battery)
        return MissionSummary(
            task_id=self.task_id,
            lawn_id=self.lawn_id,
            software_version=self.software_version,
            final_state=final_state,
            started_at=self.started_at,
            ended_at=self.wall_clock().isoformat(),
            duration_sec=max(0.0, self.clock() - self.started),
            traveled_distance=self.distance,
            blade_work_time=self.blade_time,
            initial_battery=self.initial_battery,
            final_battery=final_battery,
            energy_consumed=self.energy_consumed,
            coverage_ratio=coverage_ratio,
            missed_ratio=missed_ratio,
            repeated_coverage_ratio=repeated_ratio,
            pause_count=pause_count,
            return_count=return_count,
            replan_count=replan_count,
            recovery_count=recovery_count,
            obstacle_stop_count=obstacle_stop_count,
            skipped_segment_count=skipped_segment_count,
            blocked_duration=blocked_duration,
            stop_reason=stop_reason,
        )
