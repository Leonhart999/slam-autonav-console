"""Load and validate mower scenario YAML files."""

from dataclasses import dataclass
import math
from pathlib import Path

import yaml


SUPPORTED_EVENTS = {
    'pause',
    'resume',
    'cancel',
    'lifted',
    'set_battery',
    'set_obstacle',
    'set_lidar',
    'set_ultrasonic',
    'set_camera',
    'spawn_obstacle',
    'spawn_obstacle_ahead',
    'move_obstacle',
    'remove_obstacle',
    'reset_obstacles',
    'set_localization_fault',
    'set_perception_fault',
    'set_rtk',
    'set_estop',
    'set_bumper',
    'set_tilted',
    'reset_safety',
}


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    description: str
    initial_battery: float
    timeout_sec: float
    goal: dict
    events: tuple
    expected: dict


def load_scenario(path):
    data = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    if (
        not isinstance(data, dict)
        or not isinstance(data.get('scenario'), dict)
    ):
        raise ValueError('scenario YAML must contain a scenario mapping')
    item = data['scenario']
    required = {'id', 'goal', 'expected'}
    missing = required - set(item)
    if missing:
        raise ValueError(f'missing scenario fields: {sorted(missing)}')
    battery = float(item.get('initial_battery', 1.0))
    timeout = float(item.get('timeout_sec', 120.0))
    if not 0.0 <= battery <= 1.0 or timeout <= 0.0:
        raise ValueError('invalid initial battery or timeout')
    expected = dict(item['expected'])
    required_voice_events = expected.get('required_voice_events', [])
    if (
        not isinstance(required_voice_events, list)
        or not all(
            isinstance(event_id, str) and event_id.strip()
            for event_id in required_voice_events
        )
    ):
        raise ValueError('required_voice_events must be a list of strings')
    required_states = expected.get('required_mission_states', [])
    if (
        not isinstance(required_states, list)
        or not all(
            isinstance(state, str) and state.strip()
            for state in required_states
        )
    ):
        raise ValueError(
            'required_mission_states must be a list of strings'
        )
    events = tuple(item.get('events') or ())
    previous_time = -1.0
    for event in events:
        event_time = float(event.get('at_sec', -1.0))
        if event.get('type') not in SUPPORTED_EVENTS:
            raise ValueError(f'unsupported event type: {event.get("type")}')
        if event_time < previous_time or event_time < 0.0:
            raise ValueError('scenario events must be time ordered')
        if event.get('type') == 'set_battery':
            percentage = float(event.get('percentage', -1.0))
            if not 0.0 <= percentage <= 1.0:
                raise ValueError(
                    'set_battery percentage must be in [0, 1]'
                )
        if event.get('type') in {'spawn_obstacle', 'move_obstacle'}:
            required_obstacle = {
                'obstacle_id', 'x', 'y', 'radius',
            }
            missing_obstacle = required_obstacle - set(event)
            if missing_obstacle:
                raise ValueError(
                    'dynamic obstacle event missing fields: '
                    f'{sorted(missing_obstacle)}'
                )
            values = (
                float(event['x']),
                float(event['y']),
                float(event['radius']),
                float(event.get('velocity_x', 0.0)),
                float(event.get('velocity_y', 0.0)),
            )
            if values[2] <= 0.0:
                raise ValueError('dynamic obstacle radius must be positive')
        if event.get('type') == 'spawn_obstacle_ahead':
            missing_obstacle = {
                'obstacle_id', 'distance', 'radius',
            } - set(event)
            if missing_obstacle:
                raise ValueError(
                    'relative obstacle event missing fields: '
                    f'{sorted(missing_obstacle)}'
                )
            if float(event['distance']) <= 0.0:
                raise ValueError(
                    'relative obstacle distance must be positive'
                )
            if float(event['radius']) <= 0.0:
                raise ValueError('dynamic obstacle radius must be positive')
        if event.get('type') == 'remove_obstacle' and not str(
            event.get('obstacle_id', '')
        ).strip():
            raise ValueError('remove_obstacle requires obstacle_id')
        if event.get('type') in {
            'set_obstacle',
            'set_lidar',
            'set_ultrasonic',
            'set_camera',
            'set_rtk',
            'set_estop',
            'set_bumper',
            'set_tilted',
        } and not isinstance(
            event.get('value'), bool
        ):
            raise ValueError(
                f'{event.get("type")} value must be a boolean'
            )
        if event.get('type') == 'set_localization_fault':
            mode = str(event.get('mode', '')).strip().lower()
            if mode not in {'none', 'drift', 'jump'}:
                raise ValueError(
                    'set_localization_fault mode must be one of: '
                    'none, drift, jump'
                )
            for key in (
                'drift_x', 'drift_y', 'drift_yaw',
                'jump_x', 'jump_y', 'jump_yaw',
            ):
                if key in event and not math.isfinite(float(event[key])):
                    raise ValueError(
                        f'set_localization_fault {key} must be finite'
                    )
        if event.get('type') == 'set_perception_fault':
            mode = str(event.get('mode', '')).strip().lower()
            if mode not in {
                'none', 'blind_dynamic', 'blind_all', 'phantom',
            }:
                raise ValueError(
                    'set_perception_fault mode must be one of: '
                    'none, blind_dynamic, blind_all, phantom'
                )
            if mode == 'phantom':
                if 'phantom_ahead' in event:
                    if 'phantom_radius' not in event:
                        raise ValueError(
                            'phantom perception event missing fields: '
                            "['phantom_radius']"
                        )
                    distance = float(event['phantom_ahead'])
                    radius = float(event['phantom_radius'])
                    if not math.isfinite(distance) or distance <= 0.0:
                        raise ValueError(
                            'phantom_ahead distance must be positive'
                        )
                    if not math.isfinite(radius) or radius <= 0.0:
                        raise ValueError(
                            'phantom obstacle radius must be positive'
                        )
                else:
                    required_phantom = {
                        'phantom_x', 'phantom_y', 'phantom_radius',
                    }
                    missing_phantom = required_phantom - set(event)
                    if missing_phantom:
                        raise ValueError(
                            'phantom perception event missing fields: '
                            f'{sorted(missing_phantom)}'
                        )
                    values = (
                        float(event['phantom_x']),
                        float(event['phantom_y']),
                        float(event['phantom_radius']),
                    )
                    if not all(math.isfinite(value) for value in values):
                        raise ValueError(
                            'phantom obstacle values must be finite'
                        )
                    if values[2] <= 0.0:
                        raise ValueError(
                            'phantom obstacle radius must be positive'
                        )
        previous_time = event_time
    return Scenario(
        str(item['id']),
        str(item.get('description', '')),
        battery,
        timeout,
        dict(item['goal']),
        events,
        expected,
    )
