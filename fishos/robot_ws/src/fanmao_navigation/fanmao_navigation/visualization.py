"""Bounded read-only navigation telemetry; never participates in motion decisions."""
from collections import deque
import math

TERMINAL = {'succeeded', 'failed', 'cancelled', 'timed_out', 'interrupted'}


def valid_point(point):
    return isinstance(point, (tuple, list)) and len(point) == 2 and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in point)


def bounded_path(points, limit=800):
    if not points or any(not valid_point(p) for p in points):
        return []
    step = max(1, math.ceil((len(points)-1)/(limit-1)))
    result = [list(p) for p in points[::step]]
    if result[-1] != list(points[-1]): result.append(list(points[-1]))
    return result


class NavigationVisualization:
    def __init__(self):
        self.reset()

    def reset(self, task_id=None):
        self.task_id = task_id
        self.trail = deque(maxlen=2000)
        self.events = deque(maxlen=40)
        self.distance = 0.
        self.last_sample = None
        self.last_seen = None
        self.broken = True
        self.last_phase = None
        self.plan_key = None
        self.plan_updates = 0
        self.plan_at = None
        self.plan_length = None
        self.local_path = []
        self.local_at = None
        self.event_id = 0
        self.truncated = False

    def event(self, kind, message, wall):
        self.event_id += 1
        self.events.append(dict(id=self.event_id, time=wall*1000, kind=kind, message=message))

    def plan(self, points, wall):
        points = bounded_path(points)
        if not points: return
        # Count geometry updates, not Nav2 recovery attempts or proven replans.
        key = tuple((round(x, 3), round(y, 3)) for x, y in points)
        self.plan_at = wall
        self.plan_length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        if self.plan_key != key:
            self.plan_key = key
            self.plan_updates += 1
            self.event('path', f'规划路径更新 · 第 {self.plan_updates} 次', wall)

    def local(self, points, wall):
        self.local_path, self.local_at = bounded_path(points, 160), wall

    def observe(self, task, pose, now, wall):
        if not task: return
        if self.task_id != task['id']: self.reset(task['id'])
        phase = (task['status'], task.get('waypointIndex'), task.get('routeCycle'),
                 task.get('recoveries', 0), task.get('message', ''))
        if phase != self.last_phase:
            self.event('phase', task.get('message') or task['status'], wall)
            self.last_phase = phase
        if task['status'] in TERMINAL: return
        if pose is None or not valid_point([pose.get('x'), pose.get('y')]):
            self.broken = True
            return
        point = [pose['x'], pose['y']]
        previous = self.last_sample
        if self.last_seen is not None and now-self.last_seen < .19: return
        dt = now-self.last_seen if self.last_seen is not None else 0.
        self.last_seen = now
        step = math.dist(point, previous[1]) if previous else 0.
        # Break at missing telemetry / localization jumps; don't invent straight lines.
        jump = previous and not self.broken and (dt > 1. or step > .10+.5*dt)
        if jump:
            self.broken = True
            self.event('gap', '定位轨迹中断或跳变，已分段显示', wall)
        if previous and not self.broken and step < .02: return
        if len(self.trail) == self.trail.maxlen: self.truncated = True
        self.trail.append(dict(x=point[0], y=point[1], breakBefore=self.broken))
        if previous and not self.broken: self.distance += step
        self.last_sample = (now, point)
        self.broken = False

    def state(self, wall, active):
        local_age = max(0., (wall-self.local_at)*1000) if self.local_at is not None else None
        local_fresh = (active and bool(self.local_path) and self.local_at is not None
                       and 0 <= (wall-self.local_at)*1000 <= 1000)
        return dict(taskId=self.task_id, trail=list(self.trail), trailTruncated=self.truncated,
                    travelled=round(self.distance, 3), planUpdates=self.plan_updates,
                    planLength=self.plan_length,
                    planAgeMs=max(0., (wall-self.plan_at)*1000) if self.plan_at is not None else None,
                    localPath=self.local_path if local_fresh else [], localFresh=bool(local_fresh),
                    localAgeMs=local_age, events=list(self.events))
