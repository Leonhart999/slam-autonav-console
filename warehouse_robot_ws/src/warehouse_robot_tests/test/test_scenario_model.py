from pathlib import Path

import pytest
import yaml

from warehouse_robot_tests.scenario_model import load_scenario


ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize(
    'name',
    ['baseline', 'low_battery', 'mixed_traffic', 'aisle_blocked', 'station_occupied'],
)
def test_release_scenario_is_valid(name):
    scenario = load_scenario(ROOT / 'scenarios' / f'{name}.yaml')
    assert scenario.name
    assert scenario.expected


def write(tmp_path, data):
    path = tmp_path / 'scenario.yaml'
    path.write_text(yaml.safe_dump(data), encoding='utf-8')
    return path


def minimal():
    return {'name': 'case', 'description': 'desc', 'expected': {'result': 'COMPLETED'}}


def test_missing_file_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_scenario(tmp_path / 'missing.yaml')


def test_missing_required_field_rejected(tmp_path):
    data = minimal()
    del data['expected']
    with pytest.raises(ValueError, match='expected'):
        load_scenario(write(tmp_path, data))


def test_unknown_warehouse_scenario_rejected(tmp_path):
    data = minimal()
    data['warehouse_scenario'] = 'moon'
    with pytest.raises(ValueError, match='unsupported'):
        load_scenario(write(tmp_path, data))


def test_unknown_preset_rejected(tmp_path):
    data = minimal()
    data['mission'] = {'preset': 'unknown'}
    with pytest.raises(ValueError, match='preset'):
        load_scenario(write(tmp_path, data))


def test_incomplete_explicit_mission_rejected(tmp_path):
    data = minimal()
    data['mission'] = {'pickup': {'x': 0, 'y': 0, 'theta': 0}}
    with pytest.raises(ValueError, match='missing'):
        load_scenario(write(tmp_path, data))


def test_non_numeric_pose_rejected(tmp_path):
    pose = {'x': 0, 'y': 0, 'theta': 0}
    data = minimal()
    data['mission'] = {name: dict(pose) for name in ('pickup', 'dropoff', 'charger')}
    data['mission']['pickup']['x'] = 'left'
    with pytest.raises(ValueError, match='numeric'):
        load_scenario(write(tmp_path, data))


def test_invalid_fault_rejected(tmp_path):
    data = minimal()
    data['fault'] = {'value': 0.1}
    with pytest.raises(ValueError, match='fault_type'):
        load_scenario(write(tmp_path, data))
