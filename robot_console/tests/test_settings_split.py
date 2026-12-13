"""设置服务和 HTTP 适配层的边界；只用临时配置与内存响应。"""
import io
from pathlib import Path
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

import pytest
import yaml
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import settings, settings_local, settings_network, settings_routes, settings_updates


@pytest.fixture
def cfg(tmp_path):
    shipped = tmp_path / 'defaults.yaml'
    shipped.write_text('batch: {max_runs: 10}\n', encoding='utf-8')
    return {'config_files': [str(shipped)], 'user_config_target': str(tmp_path / 'user.yaml'),
            'server': {}, 'plugins': {'market': {'proxy': 'http://market.test:8080'},
                                      'pip': {'proxy': 'http://pip.test:8080'}}}


def test_local_reload_preserves_external_keys_and_snapshot(cfg):
    service = settings_local.Settings(cfg)
    service.target.write_text('private: keep\nbatch: {max_runs: 20}\n', encoding='utf-8')
    assert service.get()['pending_restart']
    assert yaml.safe_load(service.export()['console_yaml']) == {'batch': {'max_runs': 20}}
    service.shipped.write_text('batch: {max_runs: 30}\n', encoding='utf-8')
    result = service.import_yaml('batch: {max_runs: 30}\n')
    assert result['changed'] == ['batch.max_runs']
    assert result['fields']['batch.max_runs'] == {'value': 30, 'default': 30, 'overridden': False}
    assert result['restart_required']
    assert yaml.safe_load(service.target.read_bytes()) == {'private': 'keep'}
    assert service.running['batch.max_runs'] == 10


def test_legacy_render_hook_runs_before_commit_and_rejects_drift(cfg):
    service = settings.Settings(cfg)
    service.target.write_text('private: keep\n', encoding='utf-8')
    with mock.patch.object(settings, 'render', return_value='private: lost\n') as renderer:
        service.apply({'batch.max_runs': 25}, [])
    renderer.assert_called_once_with('private: keep\n', {'batch.max_runs': 25})
    assert yaml.safe_load(service.target.read_bytes()) == {'private': 'keep', 'batch': {'max_runs': 25}}
    backup, = service.target.parent.glob('user.yaml.bak_*')
    assert backup.read_bytes() == b'private: keep\n'


def test_update_cache_serializes_refresh_and_throttles_failures():
    clock = mock.Mock(return_value=100)
    fetch = mock.Mock(side_effect=[TimeoutError(), io.BytesIO(b'{"tag_name":"v1.2.3"}')])
    check = settings_updates.UpdateCheck('http://proxy.test', fetch=fetch, clock=clock)
    first = check.get(force=False)
    assert first['error'] == 'network'
    clock.return_value = 129.99
    assert check.get(force=True) == first
    clock.return_value = 130
    ready = threading.Barrier(4, timeout=5)

    def refresh():
        ready.wait()
        return check.get(force=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(refresh) for _ in range(4)]
        for job in jobs:
            assert job.result()['latest'] == '1.2.3'
    assert fetch.call_count == 2


def test_probes_validate_all_targets_before_work_and_keep_separate_proxies(cfg):
    proxy = settings_network.configured_proxy(cfg)
    probe = mock.Mock(side_effect=lambda target, url, proxy: dict(
        target=target, url=url, ok=True, ms=1, status=200, error=None))
    with pytest.raises(HTTPException) as error:
        settings_network.check_network(cfg, {'market_index_urls': ['https://a.test', 'bad']}, proxy, probe=probe)
    assert error.value.detail['params']['key'] == 'market_index_urls'
    probe.assert_not_called()
    body = {'market_index_urls': ['https://a.test', 'https://b.test']}
    result = settings_network.check_network(cfg, body, proxy, probe=probe)
    assert result['results'][0]['url'] == 'https://a.test'
    probe.assert_has_calls([
        mock.call('market', 'https://a.test', 'http://market.test:8080'),
        mock.call('market', 'https://b.test', 'http://market.test:8080'),
        mock.call('pip', settings.PYPI, 'http://pip.test:8080'),
        mock.call('github', settings.GITHUB, 'http://market.test:8080'),
    ], any_order=True)


def test_http_validation_does_not_call_services():
    app = FastAPI()
    service, updates, network = mock.Mock(), mock.Mock(), mock.Mock()
    settings_routes.attach_settings_routes(app, service, updates, storage_info=mock.Mock(),
                                           about_info=mock.Mock(), check_network=network)
    with TestClient(app) as client:
        invalid = client.get('/api/settings/update?force=invalid')
        assert invalid.status_code == 422
        assert invalid.json()['detail'] == {'code': 'setting_invalid', 'params': {'key': 'force', 'reason': 'type'}}
        missing = client.post('/api/settings/import', headers={'content-type': 'application/json'})
        assert missing.status_code == 422
        assert missing.json()['detail'] == {'code': 'settings_import_invalid', 'params': {'reason': 'type'}}
        assert client.post('/api/settings/network_test', content='{}',
                           headers={'content-type': 'text/plain'}).status_code == 415
    assert not service.mock_calls and not updates.mock_calls and not network.mock_calls
