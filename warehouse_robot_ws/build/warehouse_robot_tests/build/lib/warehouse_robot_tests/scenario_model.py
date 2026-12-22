"""Load and validate versioned warehouse scenario YAML files."""

from dataclasses import dataclass
from pathlib import Path

import yaml


ALLOWED_WAREHOUSE_SCENARIOS = {
    'normal_operation',
    'pedestrian_crossing',
    'forklift_crossing',
    'mixed_traffic',
    'aisle_blocked',
    'station_occupied',
}
ALLOWED_PRESETS = {'cross_zone', 'receiving_to_buffer', 'aisle_transfer'}
POSE_NAMES = ('pickup', 'dropoff', 'charger')


@dataclass(frozen=True)
class ScenarioDefinition:
    path: Path
    name: str
    description: str
    data: dict

    @property
    def warehouse_scenario(self):
        return self.data.get('warehouse_scenario', 'normal_operation')

    @property
    def expected(self):
        return self.data['expected']


def load_scenario(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    data = yaml.safe_load(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('scenario root must be a mapping')
    for required in ('name', 'description', 'expected'):
        if not data.get(required):
            raise ValueError(f'missing required scenario field: {required}')
    if not isinstance(data['expected'], dict):
        raise ValueError('expected must be a mapping')
    warehouse_scenario = data.get('warehouse_scenario', 'normal_operation')
    if warehouse_scenario not in ALLOWED_WAREHOUSE_SCENARIOS:
        raise ValueError(f'unsupported warehouse_scenario: {warehouse_scenario}')
    _validate_mission(data.get('mission'))
    _validate_fault(data.get('fault'))
    return ScenarioDefinition(
        path=path.resolve(),
        name=str(data['name']),
        description=str(data['description']),
        data=data,
    )


def _validate_mission(mission):
    if mission is None:
        return
    if not isinstance(mission, dict):
        raise ValueError('mission must be a mapping')
    if 'preset' in mission:
        if mission['preset'] not in ALLOWED_PRESETS:
            raise ValueError(f"unsupported mission preset: {mission['preset']}")
        return
    missing = [name for name in POSE_NAMES if name not in mission]
    if missing:
        raise ValueError('mission is missing: ' + ', '.join(missing))
    for name in POSE_NAMES:
        pose = mission[name]
        if not isinstance(pose, dict) or not all(
            axis in pose for axis in ('x', 'y', 'theta')
        ):
            raise ValueError(f'{name} must contain x, y and theta')
        for axis in ('x', 'y', 'theta'):
            if not isinstance(pose[axis], (int, float)):
                raise ValueError(f'{name}.{axis} must be numeric')


def _validate_fault(fault):
    if fault is None:
        return
    if not isinstance(fault, dict) or not fault.get('fault_type'):
        raise ValueError('fault must contain fault_type')
    for field in ('value', 'duration_sec'):
        if field in fault and not isinstance(fault[field], (int, float)):
            raise ValueError(f'fault.{field} must be numeric')
