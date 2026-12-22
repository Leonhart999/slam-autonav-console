"""Deterministic, recoverable test-scenario orchestration for the panel."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ScenarioAction:
    """One allow-listed sensor injection action."""

    target: str
    enabled: bool


@dataclass(frozen=True)
class ScenarioPreset:
    """A bounded fault window followed by an explicit recovery sequence."""

    scenario_id: str
    label: str
    description: str
    start_actions: tuple
    recovery_actions: tuple
    default_duration: float


SCENARIO_PRESETS = {
    'temporary_obstacle': ScenarioPreset(
        scenario_id='temporary_obstacle',
        label='临时障碍停车与恢复',
        description='注入确定性障碍，保持指定时间后自动清除。',
        start_actions=(ScenarioAction('obstacle', True),),
        recovery_actions=(ScenarioAction('obstacle', False),),
        default_duration=8.0,
    ),
    'lidar_dropout': ScenarioPreset(
        scenario_id='lidar_dropout',
        label='激光雷达短时断流',
        description='关闭激光数据，保持指定时间后自动恢复。',
        start_actions=(ScenarioAction('lidar', False),),
        recovery_actions=(ScenarioAction('lidar', True),),
        default_duration=5.0,
    ),
    'ultrasonic_dropout': ScenarioPreset(
        scenario_id='ultrasonic_dropout',
        label='超声波短时断流',
        description='关闭四路超声波，保持指定时间后自动恢复。',
        start_actions=(ScenarioAction('ultrasonic', False),),
        recovery_actions=(ScenarioAction('ultrasonic', True),),
        default_duration=5.0,
    ),
    'camera_dropout': ScenarioPreset(
        scenario_id='camera_dropout',
        label='相机短时断流',
        description='关闭相机图像，保持指定时间后自动恢复。',
        start_actions=(ScenarioAction('camera', False),),
        recovery_actions=(ScenarioAction('camera', True),),
        default_duration=5.0,
    ),
    'rtk_dropout': ScenarioPreset(
        scenario_id='rtk_dropout',
        label='RTK短时失锁',
        description='中断RTK固定解，保持指定时间后自动恢复。',
        start_actions=(ScenarioAction('rtk', False),),
        recovery_actions=(ScenarioAction('rtk', True),),
        default_duration=5.0,
    ),
    'proximity_dropout': ScenarioPreset(
        scenario_id='proximity_dropout',
        label='近障感知双断流',
        description='同时关闭激光和超声波，再按顺序自动恢复。',
        start_actions=(
            ScenarioAction('lidar', False),
            ScenarioAction('ultrasonic', False),
        ),
        recovery_actions=(
            ScenarioAction('lidar', True),
            ScenarioAction('ultrasonic', True),
        ),
        default_duration=5.0,
    ),
}


class ScenarioSequence:
    """Track one active scenario and emit each action at most once."""

    MIN_DURATION = 1.0
    MAX_DURATION = 60.0

    def __init__(self):
        self.preset = None
        self.started_at = None
        self.deadline = None
        self.last_state = 'IDLE'

    @property
    def active(self):
        return self.preset is not None

    def start(self, scenario_id, duration, now):
        if self.active:
            raise RuntimeError('已有场景正在运行')
        if scenario_id not in SCENARIO_PRESETS:
            raise ValueError(f'未知场景：{scenario_id}')
        duration = float(duration)
        if not math.isfinite(duration):
            raise ValueError('场景持续时间必须为有限数值')
        if not self.MIN_DURATION <= duration <= self.MAX_DURATION:
            raise ValueError('场景持续时间必须在1到60秒之间')
        self.preset = SCENARIO_PRESETS[scenario_id]
        self.started_at = float(now)
        self.deadline = self.started_at + duration
        self.last_state = 'RUNNING'
        return self.preset.start_actions

    def remaining(self, now):
        if not self.active:
            return 0.0
        return max(0.0, self.deadline - float(now))

    def tick(self, now):
        if not self.active or float(now) < self.deadline:
            return ()
        return self._finish('COMPLETED')

    def cancel(self):
        if not self.active:
            return ()
        return self._finish('CANCELLED')

    def _finish(self, state):
        actions = self.preset.recovery_actions
        self.preset = None
        self.started_at = None
        self.deadline = None
        self.last_state = state
        return actions
