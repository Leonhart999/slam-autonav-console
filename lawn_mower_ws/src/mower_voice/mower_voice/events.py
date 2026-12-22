"""ROS-independent voice event definitions and transition rules."""

from dataclasses import dataclass
import math
import time


@dataclass(frozen=True)
class VoiceEventSpec:
    """One immutable announcement submitted to the scheduler."""

    event_id: str
    category: str
    priority: int
    text: str
    dedupe_key: str
    interrupt: bool
    cooldown_sec: float
    ttl_sec: float = 30.0


EVENT_DEFINITIONS = {
    'emergency_stop': (
        'safety', 100, '检测到急停，设备已停止', True, 10.0,
    ),
    'lifted_or_tilted': (
        'safety', 95, '检测到设备姿态异常，已停止作业', True, 10.0,
    ),
    'collision_stop': (
        'safety', 95, '检测到碰撞，设备已停止', True, 10.0,
    ),
    'critical_battery': (
        'battery', 90, '电量过低，设备已安全停止', True, 30.0,
    ),
    'sensor_stale': (
        'sensor', 85, '传感器数据异常，设备已安全停车', True, 15.0,
    ),
    'obstacle_stop': (
        'obstacle', 75, '前方发现障碍物，已停止作业', True, 15.0,
    ),
    'mission_aborted': (
        'mission', 70, '割草任务异常中止，请检查设备', True, 5.0,
    ),
    'low_battery_return': (
        'battery', 65, '电量不足，正在返回充电站', False, 30.0,
    ),
    'charging_started': (
        'battery', 55, '已到达充电站，开始充电', False, 5.0,
    ),
    'navigation_replanning': (
        'navigation', 52, '路径持续受阻，正在重新规划', False, 10.0,
    ),
    'charging_complete': (
        'battery', 50, '充电完成，继续割草任务', False, 5.0,
    ),
    'obstacle_cleared': (
        'obstacle', 45, '障碍物已清除，继续作业', False, 15.0,
    ),
    'mission_started': (
        'mission', 30, '割草任务已经开始', False, 2.0,
    ),
    'mission_paused': (
        'mission', 30, '割草任务已暂停', False, 2.0,
    ),
    'mission_resumed': (
        'mission', 30, '割草任务已恢复', False, 2.0,
    ),
    'mission_completed': (
        'mission', 30, '割草任务已经完成', False, 2.0,
    ),
    'mission_canceled': (
        'mission', 30, '割草任务已取消', False, 2.0,
    ),
    'voice_test': (
        'system', 10, '语音播报功能正常', False, 2.0,
    ),
}


def make_event(event_id, dedupe_suffix=''):
    """Create a validated event from the fixed phrase allowlist."""

    category, priority, text, interrupt, cooldown = (
        EVENT_DEFINITIONS[event_id]
    )
    key = event_id
    if dedupe_suffix:
        key = f'{event_id}:{dedupe_suffix}'
    return VoiceEventSpec(
        event_id=event_id,
        category=category,
        priority=priority,
        text=text,
        dedupe_key=key,
        interrupt=interrupt,
        cooldown_sec=cooldown,
    )


class VoiceEventEngine:
    """Turn mower state transitions into a small stable event vocabulary."""

    def __init__(
        self,
        low_battery_threshold=0.20,
        critical_battery_threshold=0.05,
        recharge_reset_threshold=0.80,
        obstacle_clear_stable_sec=0.50,
    ):
        if not (
            0.0 <= critical_battery_threshold
            < low_battery_threshold
            < recharge_reset_threshold
            <= 1.0
        ):
            raise ValueError('battery thresholds must be strictly ordered')
        if obstacle_clear_stable_sec < 0.0:
            raise ValueError('obstacle clear time cannot be negative')
        self.low_threshold = float(low_battery_threshold)
        self.critical_threshold = float(critical_battery_threshold)
        self.reset_threshold = float(recharge_reset_threshold)
        self.clear_stable_sec = float(obstacle_clear_stable_sec)
        self.task_id = ''
        self.mission_state = 'IDLE'
        self.proximity_state = ''
        self.obstacle_active = False
        self.clear_since = None
        self.low_announced = False
        self.critical_announced = False
        self.charging = False
        self.safety_flags = {
            'emergency_stop': False,
            'collision_stop': False,
            'lifted_or_tilted': False,
        }

    def on_mission(self, task_id, state):
        state = str(state).strip().upper()
        task_id = str(task_id).strip()
        if task_id and task_id != self.task_id:
            self.task_id = task_id
            self.mission_state = 'IDLE'
        previous = self.mission_state
        if state == previous:
            return ()
        self.mission_state = state
        suffix = self.task_id or 'unknown'
        if state == 'MOWING':
            event_id = (
                'mission_resumed'
                if previous in {'PAUSED', 'RESUMING'}
                else 'mission_started'
            )
        else:
            event_id = {
                'PAUSED': 'mission_paused',
                'REPLANNING': 'navigation_replanning',
                'COMPLETED': 'mission_completed',
                'CANCELED': 'mission_canceled',
                'ABORTED': 'mission_aborted',
            }.get(state)
        if event_id is None:
            return ()
        return (make_event(event_id, suffix),)

    def on_proximity(self, state, now=None):
        now = time.monotonic() if now is None else float(now)
        state = str(state).strip().upper()
        previous = self.proximity_state
        self.proximity_state = state
        if state == 'STOP':
            self.clear_since = None
            if previous != 'STOP':
                self.obstacle_active = True
                return (make_event('obstacle_stop'),)
            return ()
        if state == 'STALE':
            self.clear_since = None
            if previous != 'STALE':
                return (make_event('sensor_stale'),)
            return ()
        if state == 'CLEAR' and self.obstacle_active:
            if self.clear_since is None:
                self.clear_since = now
            if now - self.clear_since >= self.clear_stable_sec:
                self.obstacle_active = False
                self.clear_since = None
                return (make_event('obstacle_cleared'),)
        elif state != 'CLEAR':
            self.clear_since = None
        return ()

    def on_safety(self, emergency_stop, bumper, lifted, tilted):
        current = {
            'emergency_stop': bool(emergency_stop),
            'collision_stop': bool(bumper),
            'lifted_or_tilted': bool(lifted) or bool(tilted),
        }
        rising = [
            make_event(event_id)
            for event_id, active in current.items()
            if active and not self.safety_flags[event_id]
        ]
        self.safety_flags = current
        if not rising:
            return ()
        return (max(rising, key=lambda event: event.priority),)

    def on_battery(self, percentage):
        percentage = float(percentage)
        if not math.isfinite(percentage) or percentage < 0.0:
            return ()
        if percentage >= self.reset_threshold:
            self.low_announced = False
            self.critical_announced = False
            return ()
        if percentage <= self.critical_threshold:
            if self.critical_announced:
                return ()
            self.critical_announced = True
            self.low_announced = True
            return (make_event('critical_battery'),)
        if percentage <= self.low_threshold and not self.low_announced:
            self.low_announced = True
            return (make_event('low_battery_return'),)
        return ()

    def on_charging(self, charging):
        charging = bool(charging)
        previous = self.charging
        self.charging = charging
        if charging and not previous:
            return (make_event('charging_started'),)
        if not charging and previous:
            return (make_event('charging_complete'),)
        return ()
