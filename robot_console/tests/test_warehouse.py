"""仓储移动机器人仿真后端（warehouse_service.py / warehouse_routes.py）的离线单元测试：不连接 ROS、不启动进程。"""
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import config
from robot_console.process_manager import ProcessManager
from robot_console.warehouse_routes import register_warehouse_routes
from robot_console.warehouse_service import (
    BUSINESS_FAULTS,
    FAULT_WINDOW_PRESETS,
    WarehouseError,
    WarehouseService,
)


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.delenv('ROBOT_CONSOLE_USER_CONFIG', raising=False)
    monkeypatch.delenv('WAREHOUSE_WS', raising=False)
    (tmp_path / 'console.yaml').write_text(f"""
paths: {{data_root: {tmp_path}/data}}
warehouse:
  ros_domain_id: 94
  backends: [nav2, mvp]
  default_backend: nav2
  default_scenario: mixed_traffic
""", encoding='utf-8')
    (tmp_path / 'stacks.yaml').write_text(
        'warehouse_sil: {cmd: [ros2, launch], env: {ROS_DOMAIN_ID: "1"}}\n'
        'warehouse_mvp: {cmd: [ros2, launch], env: {ROS_DOMAIN_ID: "1"}}\n',
        encoding='utf-8',
    )
    cfg = config.load(str(tmp_path / 'console.yaml'))
    scenarios = tmp_path / 'scenarios'
    (scenarios / 'abnormal').mkdir(parents=True)
    (scenarios / 'normal_operation.yaml').write_text(
        'name: normal_operation\n'
        'description: 标准仓储搬运\n'
        'warehouse_scenario: normal_operation\n'
        'expected: {completed: true}\n',
        encoding='utf-8',
    )
    (scenarios / 'abnormal' / 'localization_drift.yaml').write_text(
        'name: localization_drift\n'
        'description: 定位漂移异常\n'
        'warehouse_scenario: mixed_traffic\n'
        'fault: {fault_type: localization_drift, value: 0.08, duration_sec: 10.0}\n'
        'expected: {completed: true}\n',
        encoding='utf-8',
    )
    cfg['warehouse']['workspace'] = str(tmp_path)
    cfg['warehouse']['scenarios_dir'] = str(scenarios)
    cfg['warehouse']['runs_dir'] = str(tmp_path / 'runs')
    cfg['warehouse']['reports_dir'] = str(tmp_path / 'reports')
    node = Mock()
    node.get_logger.return_value = Mock()
    procs = ProcessManager(cfg['stacks'], cfg['server']['log_dir'], node)
    procs.start = Mock(return_value={'state': 'running', 'name': 'warehouse_sil'})
    procs.request_stop = Mock(return_value={'state': 'stopping', 'name': 'warehouse_sil'})
    service = WarehouseService(cfg, procs, None, Mock(info=lambda *_: None))
    yield service, procs, cfg, tmp_path
    service.shutdown()


def test_config_injects_warehouse_domain_and_defaults(env):
    service, _procs, cfg, _tmp = env
    assert cfg['warehouse']['ros_domain_id'] == 94
    assert cfg['warehouse']['default_backend'] == 'nav2'
    assert cfg['warehouse']['default_scenario'] == 'mixed_traffic'
    assert cfg['stacks']['warehouse_sil']['env']['ROS_DOMAIN_ID'] == '94'
    assert cfg['stacks']['warehouse_mvp']['env']['ROS_DOMAIN_ID'] == '94'
    assert service.domain_id == 94


def test_status_idle_does_not_create_bridge(env):
    service, *_ = env
    snap = service.snapshot()
    assert snap['enabled'] is True
    assert snap['running'] is False
    assert snap['bridge_active'] is False
    assert snap['bridge'] is None
    assert snap['ros_domain_id'] == 94
    assert 'localization_drift' in snap['business_faults']
    assert 'obstacle_blind' in snap['business_faults']
    assert 'phantom_obstacle' in snap['business_faults']
    assert 'scan_blind_all' in snap['business_faults']
    assert set(BUSINESS_FAULTS) >= {'localization_drift', 'obstacle_blind', 'phantom_obstacle', 'scan_blind_all'}


def test_list_scenarios_includes_standard_and_abnormal(env):
    service, *_ = env
    scenarios = service.list_scenarios()
    by_id = {s['id']: s for s in scenarios}
    assert 'normal_operation' in by_id
    assert 'abnormal/localization_drift' in by_id
    assert by_id['normal_operation']['category'] == 'standard'
    assert by_id['abnormal/localization_drift']['category'] == 'abnormal'
    assert service._resolve_scenario('abnormal/localization_drift')['name'] == 'localization_drift'
    with pytest.raises(WarehouseError) as err:
        service._resolve_scenario('missing')
    assert err.value.code == 'warehouse_scenario_not_found'


def test_start_simulation_validates_and_builds_launch_args(env):
    service, procs, _cfg, _tmp = env
    with pytest.raises(WarehouseError) as err:
        service.start_simulation({'backend': 'unknown'})
    assert err.value.code == 'warehouse_invalid_field'
    with pytest.raises(WarehouseError) as err:
        service.start_simulation({'scenario': 'unknown_shift'})
    assert err.value.code == 'warehouse_invalid_field'

    res = service.start_simulation({
        'backend': 'nav2',
        'scenario': 'forklift_crossing',
        'dynamic_obstacle': True,
        'transport_faults': False,
        'rviz': False,
    })
    assert res['backend'] == 'nav2'
    assert res['scenario'] == 'forklift_crossing'
    name, extra = procs.start.call_args.args
    assert name == 'warehouse_sil'
    assert 'scenario:=forklift_crossing' in extra
    assert 'dynamic_obstacle:=true' in extra
    assert 'transport_faults:=false' in extra
    assert 'enable_training:=false' in extra
    assert 'panel:=false' in extra

    res_mvp = service.start_simulation({'backend': 'mvp', 'scenario': 'normal_operation'})
    assert res_mvp['backend'] == 'mvp'
    name2, extra2 = procs.start.call_args.args
    assert name2 == 'warehouse_mvp'
    assert 'scenario:=normal_operation' in extra2


def test_fault_and_window_validation(env):
    service, *_ = env
    with pytest.raises(WarehouseError) as err:
        service.apply_fault({'fault_type': 'unknown_fault'})
    assert err.value.code == 'warehouse_invalid_field'
    with pytest.raises(WarehouseError) as err:
        service.apply_fault({'fault_type': 'localization_drift', 'value': 0.1, 'duration_sec': 5.0})
    assert err.value.code == 'warehouse_not_running'
    with pytest.raises(WarehouseError) as err:
        service.apply_transport_fault({'target': 'invalid', 'fault_type': 'delay'})
    assert err.value.code == 'warehouse_invalid_field'
    with pytest.raises(WarehouseError) as err:
        service.set_safety_input({'input': 'invalid', 'active': True})
    assert err.value.code == 'warehouse_invalid_field'
    with pytest.raises(WarehouseError) as err:
        service.window.start('unknown_preset', 5.0)
    assert err.value.code == 'warehouse_invalid_field'
    assert set(FAULT_WINDOW_PRESETS) >= {'localization_drift', 'obstacle_blind', 'phantom_obstacle', 'scan_dropout'}


def test_warehouse_routes_mounted(env):
    service, *_ = env
    app = FastAPI()
    register_warehouse_routes(app, service)
    client = TestClient(app)

    r = client.get('/api/warehouse/status')
    assert r.status_code == 200
    body = r.json()
    assert body['ros_domain_id'] == 94
    assert body['bridge_active'] is False

    r2 = client.get('/api/warehouse/scenarios')
    assert r2.status_code == 200
    assert len(r2.json()['scenarios']) == 2

    r3 = client.get('/api/warehouse/map')
    assert r3.status_code == 200
    assert r3.json()['odom'] is None
