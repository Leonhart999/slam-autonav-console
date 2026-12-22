"""割草仿真后端（mower_service.py / mower_routes.py）的离线单元测试：不连接 ROS、不启动进程。"""
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import config
from robot_console.mower_routes import register_mower_routes
from robot_console.mower_service import (
    FAULT_WINDOW_PRESETS, MowerError, MowerService, ResourceSampler, latency_stats,
)
from robot_console.process_manager import ProcessManager


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.delenv('ROBOT_CONSOLE_USER_CONFIG', raising=False)
    monkeypatch.delenv('MOWER_WS', raising=False)
    (tmp_path / 'console.yaml').write_text(f"""
paths: {{data_root: {tmp_path}/data}}
mower:
  ros_domain_id: 95
  models: [generic, orion_x7]
  backends: [nav2, deterministic]
  default_model: orion_x7
  default_backend: deterministic
""")
    (tmp_path / 'stacks.yaml').write_text(
        'mower_sil: {cmd: [ros2, launch], env: {ROS_DOMAIN_ID: "1"}}\n')
    cfg = config.load(str(tmp_path / 'console.yaml'))
    scenarios = tmp_path / 'scenarios'
    (scenarios / 'abnormal').mkdir(parents=True)
    (scenarios / 'basic.yaml').write_text(
        'scenario:\n  id: basic\n  description: 基础场景\n  timeout_sec: 30\n'
        '  goal: {target_coverage_ratio: 0.1}\n  events: []\n'
        '  expected: {final_state: COMPLETED}\n', encoding='utf-8')
    (scenarios / 'abnormal' / 'drift.yaml').write_text(
        'scenario:\n  id: drift\n  description: 定位漂移\n  timeout_sec: 60\n'
        '  goal: {target_coverage_ratio: 0.1}\n'
        '  events:\n    - {at_sec: 1.0, type: set_localization_fault, mode: drift}\n'
        '  expected: {final_state: ABORTED}\n', encoding='utf-8')
    cfg['mower']['workspace'] = str(tmp_path)
    cfg['mower']['scenarios_dir'] = str(scenarios)
    node = Mock()
    node.get_logger.return_value = Mock()
    procs = ProcessManager(cfg['stacks'], cfg['server']['log_dir'], node)
    procs.start = Mock(return_value={'state': 'running', 'name': 'mower_sil'})
    procs.request_stop = Mock(return_value={'state': 'stopping', 'name': 'mower_sil'})
    service = MowerService(cfg, procs, None, Mock(info=lambda *_: None))
    yield service, procs, cfg, tmp_path
    service.shutdown()


def test_config_injects_mower_domain_and_defaults(env):
    service, _procs, cfg, _tmp = env
    assert cfg['mower']['ros_domain_id'] == 95
    assert cfg['mower']['default_model'] == 'orion_x7'
    assert cfg['mower']['default_backend'] == 'deterministic'
    assert cfg['stacks']['mower_sil']['env']['ROS_DOMAIN_ID'] == '95'
    assert service.domain_id == 95
    assert cfg['mower']['map']['min_x'] == -4.0


def test_list_scenarios_marks_abnormal(env):
    service, *_ = env
    scenarios = service.list_scenarios()
    by_id = {item['id']: item for item in scenarios}
    assert set(by_id) == {'basic', 'drift'}
    assert by_id['basic']['abnormal'] is False
    assert by_id['drift']['abnormal'] is True
    assert by_id['drift']['events'][0]['type'] == 'set_localization_fault'
    assert service.find_scenario('drift')['id'] == 'drift'
    with pytest.raises(MowerError) as err:
        service.find_scenario('missing')
    assert err.value.code == 'mower_scenario_not_found'


def test_start_simulation_validates_and_builds_launch_args(env):
    service, procs, _cfg, _tmp = env
    with pytest.raises(MowerError) as err:
        service.start_simulation({'model': 'unknown'})
    assert err.value.code == 'mower_invalid_model'
    with pytest.raises(MowerError) as err:
        service.start_simulation({'backend': 'magic'})
    assert err.value.code == 'mower_invalid_backend'
    result = service.start_simulation({'model': 'orion_x7', 'backend': 'nav2', 'voice_backend': 'wav',
                                       'sensors': False, 'rviz': True})
    assert result['model'] == 'orion_x7'
    args = procs.start.call_args.args
    name, extra = args[0], args[1]
    assert name == 'mower_sil'
    assert 'mower_model:=orion_x7' in extra
    assert 'navigation_backend:=nav2' in extra
    assert 'sensors:=false' in extra
    assert 'rviz:=true' in extra
    assert 'panel:=false' in extra
    assert 'voice_backend:=wav' in extra


def test_mission_and_fault_validation(env):
    service, *_ = env
    with pytest.raises(MowerError) as err:
        service.mission_goal({'target_coverage_ratio': 1.5})
    assert err.value.code == 'mower_invalid_field'
    goal = service.mission_goal({'target_coverage_ratio': 0.3, 'enable_recharge': False})
    assert goal['target_coverage_ratio'] == 0.3 and goal['enable_recharge'] is False
    with pytest.raises(MowerError):
        service.set_localization_fault({'mode': 'spin'})
    with pytest.raises(MowerError):
        service.set_perception_fault({'mode': 'phantom', 'phantom_x': 0.0, 'phantom_y': 0.0,
                                      'phantom_radius': 0.0})
    with pytest.raises(MowerError):
        service.set_sensor({'sensor': 'laser', 'enabled': True})
    with pytest.raises(MowerError):
        service.obstacle_manage({'command': 'spawn', 'obstacle_id': 'bad id!'})
    with pytest.raises(MowerError):
        service.voice({'action': 'sing'})
    window = service.window
    with pytest.raises(MowerError) as err:
        window.start('lidar_dropout', 0.5)
    assert err.value.code == 'mower_window_invalid_duration'
    with pytest.raises(MowerError) as err:
        window.start('unknown', 5)
    assert err.value.code == 'mower_window_invalid_preset'
    assert set(FAULT_WINDOW_PRESETS) >= {'lidar_dropout', 'localization_drift', 'perception_blind'}


def test_custom_abnormal_builds_expected_scenario(env):
    service, *_ = env
    spec = service._build_custom_abnormal({
        'name': 'my_drift', 'fault_type': 'localization_drift',
        'params': {'at_sec': 2.0, 'drift_y': 0.2},
        'expected': {'final_state': 'ABORTED', 'minimum_contact_count': 0},
    })
    scenario = spec['scenario']
    assert scenario['id'].startswith('my_drift_')
    assert scenario['events'][0]['type'] == 'set_localization_fault'
    assert scenario['events'][0]['drift_y'] == 0.2
    assert scenario['expected']['final_state'] == 'ABORTED'
    blind = service._build_custom_abnormal({
        'name': 'blind', 'fault_type': 'perception_blind_all',
        'params': {'at_sec': 0.5, 'spawn_at': 4.0, 'distance': 0.4, 'radius': 0.18},
        'expected': {'final_state': 'COMPLETED', 'minimum_coverage_ratio': 0.05,
                     'minimum_contact_count': 1, 'maximum_contact_count': 2},
    })['scenario']
    assert [event['type'] for event in blind['events']] == [
        'set_perception_fault', 'spawn_obstacle_ahead', 'remove_obstacle']
    assert blind['expected']['maximum_contact_count'] == 2
    with pytest.raises(MowerError) as err:
        service._build_custom_abnormal({'name': 'x', 'fault_type': 'meteor'})
    assert err.value.code == 'mower_abnormal_invalid'
    with pytest.raises(MowerError):
        service._build_custom_abnormal({'name': 'bad name', 'fault_type': 'estop'})


def test_latency_stats_and_resource_summary():
    assert latency_stats([]) == {'count': 0}
    stats = latency_stats([5, 1, 3, 2, 4])
    assert stats['count'] == 5 and stats['min'] == 1 and stats['max'] == 5 and stats['p50'] == 3
    sampler = ResourceSampler()
    sampler.samples = []
    assert sampler.summary() == {'samples': 0}


def test_routes_translate_errors_and_serve_routes(env):
    service, *_ = env
    app = FastAPI()
    register_mower_routes(app, service)
    client = TestClient(app)
    assert {route.path for route in app.routes} >= {
        '/api/mower/status', '/api/mower/start', '/api/mower/faults/localization',
        '/api/mower/reliability/run', '/api/mower/jobs', '/api/mower/evidence'}
    response = client.post('/api/mower/start', json={'model': 'unknown'})
    assert response.status_code == 400
    assert response.json()['detail']['code'] == 'mower_invalid_model'
    scenarios = client.get('/api/mower/scenarios')
    assert scenarios.status_code == 200
    assert {item['id'] for item in scenarios.json()['scenarios']} == {'basic', 'drift'}
    forbidden = client.get('/api/mower/evidence', params={'path': '/etc/passwd'})
    assert forbidden.status_code == 403
    assert forbidden.json()['detail']['code'] == 'mower_file_forbidden'
    # 测试任务：未运行仿真时拒绝启动
    with patch.object(service, 'stack_running', return_value=False):
        response = client.post('/api/mower/scenarios/run', json={'scenario_id': 'basic'})
        assert response.status_code == 409
        assert response.json()['detail']['code'] == 'mower_not_running'
