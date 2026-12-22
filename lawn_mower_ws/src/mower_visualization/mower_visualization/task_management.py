"""Pure task-management data used by the mower operator panel."""

from dataclasses import dataclass
import math


STATE_LABELS = {
    'IDLE': '待机',
    'PLANNING': '规划中',
    'MOWING': '割草中',
    'NAVIGATING': '自主导航中',
    'AVOIDING': '正在避障',
    'BLOCKED': '路径受阻',
    'REPLANNING': '重新规划中',
    'RECOVERING': '导航恢复中',
    'PAUSED': '已暂停',
    'RETURNING_TO_DOCK': '返回充电桩',
    'CHARGING': '充电中',
    'RESUMING': '返回断点',
    'COMPLETED': '已完成',
    'CANCELED': '已取消',
    'ABORTED': '已中止',
}

ACTIVE_STATES = {
    'PLANNING',
    'MOWING',
    'NAVIGATING',
    'AVOIDING',
    'BLOCKED',
    'REPLANNING',
    'RECOVERING',
    'PAUSED',
    'RETURNING_TO_DOCK',
    'CHARGING',
    'RESUMING',
}


@dataclass(frozen=True)
class MowingMissionRequest:
    """Validated values that map directly to ExecuteMowingMission.Goal."""

    lawn_id: str = 'simple_lawn_v1'
    target_coverage_ratio: float = 0.98
    cutting_width: float = 0.42
    overlap_ratio: float = 0.10
    sweep_angle: float = 0.0
    include_edge_pass: bool = True
    enable_recharge: bool = True

    def validate(self):
        if not self.lawn_id.strip():
            raise ValueError('草坪 ID 不能为空')
        numeric_values = (
            self.target_coverage_ratio,
            self.cutting_width,
            self.overlap_ratio,
            self.sweep_angle,
        )
        if not all(math.isfinite(value) for value in numeric_values):
            raise ValueError('任务参数必须是有限数值')
        if not 0.0 < self.target_coverage_ratio <= 1.0:
            raise ValueError('目标覆盖率必须在 0% 到 100% 之间')
        if self.cutting_width <= 0.0:
            raise ValueError('刀盘宽度必须大于 0')
        if not 0.0 <= self.overlap_ratio < 1.0:
            raise ValueError('重叠率必须在 0% 到 100% 之间')
        if abs(self.sweep_angle) > 1.0e-6:
            raise ValueError('0.2.0 当前仅支持水平往复覆盖')


MISSION_PRESETS = {
    '标准覆盖（98%）': MowingMissionRequest(),
    '快速演示（60%）': MowingMissionRequest(
        target_coverage_ratio=0.60,
        include_edge_pass=False,
    ),
    '节能覆盖（90%）': MowingMissionRequest(
        target_coverage_ratio=0.90,
        overlap_ratio=0.05,
        include_edge_pass=False,
    ),
}


def state_label(state):
    """Return a stable Chinese label while preserving unknown states."""

    normalized = str(state).strip().upper()
    return STATE_LABELS.get(normalized, normalized or '未知')


def is_active_state(state):
    return str(state).strip().upper() in ACTIVE_STATES
