from pathlib import Path

import pytest

from mower_tests.scenario_model import load_scenario


SCENARIOS = Path(__file__).parents[3] / 'scenarios'


@pytest.mark.parametrize('path', sorted(SCENARIOS.rglob('*.yaml')))
def test_release_scenarios_are_valid(path):
    scenario = load_scenario(path)

    assert scenario.scenario_id
    assert scenario.timeout_sec > 0.0
    assert 'final_state' in scenario.expected


def test_set_battery_event_is_validated(tmp_path):
    path = tmp_path / 'invalid_battery.yaml'
    path.write_text(
        'scenario:\n'
        '  id: invalid\n'
        '  goal: {}\n'
        '  events:\n'
        '    - {at_sec: 1.0, type: set_battery, percentage: 1.5}\n'
        '  expected: {final_state: ABORTED}\n',
        encoding='utf-8',
    )

    with pytest.raises(ValueError, match='percentage'):
        load_scenario(path)


def test_set_obstacle_event_requires_boolean(tmp_path):
    path = tmp_path / 'valid_obstacle.yaml'
    path.write_text(
        'scenario:\n'
        '  id: obstacle\n'
        '  goal: {}\n'
        '  events:\n'
        '    - {at_sec: 1.0, type: set_obstacle, value: true}\n'
        '  expected: {final_state: COMPLETED}\n',
        encoding='utf-8',
    )

    scenario = load_scenario(path)

    assert scenario.events[0]['value'] is True


def test_required_voice_events_must_be_a_list(tmp_path):
    path = tmp_path / 'invalid_voice.yaml'
    path.write_text(
        'scenario:\n'
        '  id: invalid_voice\n'
        '  goal: {}\n'
        '  expected:\n'
        '    final_state: COMPLETED\n'
        '    required_voice_events: obstacle_stop\n',
        encoding='utf-8',
    )

    with pytest.raises(ValueError, match='list of strings'):
        load_scenario(path)


def test_dynamic_obstacle_requires_geometry(tmp_path):
    path = tmp_path / 'invalid_dynamic_obstacle.yaml'
    path.write_text(
        'scenario:\n'
        '  id: invalid_dynamic_obstacle\n'
        '  goal: {}\n'
        '  events:\n'
        '    - {at_sec: 1.0, type: spawn_obstacle, obstacle_id: box}\n'
        '  expected: {final_state: COMPLETED}\n',
        encoding='utf-8',
    )

    with pytest.raises(ValueError, match='missing fields'):
        load_scenario(path)


def test_dynamic_obstacle_radius_must_be_positive(tmp_path):
    path = tmp_path / 'invalid_dynamic_radius.yaml'
    path.write_text(
        'scenario:\n'
        '  id: invalid_dynamic_radius\n'
        '  goal: {}\n'
        '  events:\n'
        '    - {at_sec: 1.0, type: spawn_obstacle, obstacle_id: box, '
        'x: 0.0, y: 0.0, radius: 0.0}\n'
        '  expected: {final_state: COMPLETED}\n',
        encoding='utf-8',
    )

    with pytest.raises(ValueError, match='radius'):
        load_scenario(path)


def _write(tmp_path, events):
    path = tmp_path / 'scenario.yaml'
    lines = [
        'scenario:',
        '  id: custom',
        '  goal: {}',
        '  events:',
    ]
    lines += [f'    {line}' for line in events]
    lines += ['  expected: {final_state: COMPLETED}']
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return path


def test_localization_fault_event_is_validated(tmp_path):
    path = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_localization_fault, mode: drift, '
        'drift_x: 0.0, drift_y: 0.1, drift_yaw: 0.0}',
    ])
    scenario = load_scenario(path)
    assert scenario.events[0]['type'] == 'set_localization_fault'
    assert scenario.events[0]['mode'] == 'drift'

    invalid = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_localization_fault, mode: spin}',
    ])
    with pytest.raises(ValueError, match='mode'):
        load_scenario(invalid)


def test_perception_fault_event_is_validated(tmp_path):
    path = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_perception_fault, mode: phantom, '
        'phantom_x: 1.0, phantom_y: 2.0, phantom_radius: 0.2}',
    ])
    scenario = load_scenario(path)
    assert scenario.events[0]['mode'] == 'phantom'

    invalid = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_perception_fault, mode: phantom, '
        'phantom_x: 1.0, phantom_y: 2.0}',
    ])
    with pytest.raises(ValueError, match='phantom'):
        load_scenario(invalid)

    invalid = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_perception_fault, mode: phantom, '
        'phantom_x: 1.0, phantom_y: 2.0, phantom_radius: 0.0}',
    ])
    with pytest.raises(ValueError, match='radius'):
        load_scenario(invalid)


def test_safety_input_events_require_boolean(tmp_path):
    invalid = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_estop, value: 1}',
    ])
    with pytest.raises(ValueError, match='boolean'):
        load_scenario(invalid)

    path = _write(tmp_path, [
        '- {at_sec: 1.0, type: set_estop, value: true}',
        '- {at_sec: 2.0, type: set_bumper, value: false}',
        '- {at_sec: 3.0, type: set_tilted, value: true}',
        '- {at_sec: 4.0, type: set_rtk, value: false}',
        '- {at_sec: 5.0, type: reset_safety}',
    ])
    scenario = load_scenario(path)
    assert [event['type'] for event in scenario.events] == [
        'set_estop', 'set_bumper', 'set_tilted', 'set_rtk', 'reset_safety',
    ]
