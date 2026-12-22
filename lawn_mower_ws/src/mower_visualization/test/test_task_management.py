import pytest

from mower_visualization.task_management import (
    MowingMissionRequest,
    is_active_state,
    state_label,
)


def test_default_mission_request_is_valid():
    MowingMissionRequest().validate()


@pytest.mark.parametrize(
    'mission_request',
    [
        MowingMissionRequest(lawn_id=''),
        MowingMissionRequest(target_coverage_ratio=0.0),
        MowingMissionRequest(target_coverage_ratio=1.1),
        MowingMissionRequest(cutting_width=0.0),
        MowingMissionRequest(overlap_ratio=1.0),
        MowingMissionRequest(sweep_angle=0.5),
    ],
)
def test_invalid_mission_request_is_rejected(mission_request):
    with pytest.raises(ValueError):
        mission_request.validate()


def test_task_state_helpers_cover_active_and_terminal_states():
    assert state_label('MOWING') == '割草中'
    assert state_label('REPLANNING') == '重新规划中'
    assert state_label('custom_state') == 'CUSTOM_STATE'
    assert is_active_state('PAUSED')
    assert is_active_state('BLOCKED')
    assert not is_active_state('COMPLETED')
