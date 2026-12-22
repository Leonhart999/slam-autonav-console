import json

from warehouse_robot_diagnostics.snapshot import (
    SCHEMA_VERSION,
    build_snapshot,
    redact_metadata,
    sha256_file,
    write_snapshot,
)


def test_sha256_file_is_stable(tmp_path):
    path = tmp_path / 'config.yaml'
    path.write_text('answer: 42\n', encoding='utf-8')
    assert sha256_file(path) == sha256_file(path)
    assert len(sha256_file(path)) == 64


def test_secret_metadata_is_redacted():
    result = redact_metadata({
        'serial_number': 'ABC',
        'api_token': 'secret',
        'platform': 'diff-drive',
    })
    assert result['serial_number'] == 'REDACTED'
    assert result['api_token'] == 'REDACTED'
    assert result['platform'] == 'diff-drive'


def test_snapshot_contains_traceability_fields(tmp_path):
    config = tmp_path / 'params.yaml'
    config.write_text('mode: sil\n', encoding='utf-8')
    snapshot = build_snapshot(
        '0.3.0',
        tmp_path,
        'sil',
        'test-profile',
        {'serial_number': 'ABC'},
        'WAREHOUSE_V2',
        'maphash',
        [config],
        'unit-test',
        environment={'ROS_DISTRO': 'humble', 'PASSWORD': 'not-allowed'},
    )
    assert snapshot['schema_version'] == SCHEMA_VERSION
    assert snapshot['snapshot_id'].startswith('CFG-')
    assert len(snapshot['configuration_checksum']) == 64
    assert snapshot['runtime']['environment'] == {'ROS_DISTRO': 'humble'}
    assert snapshot['hardware']['serial_number'] == 'REDACTED'
    assert snapshot['configuration_files'][0]['sha256']


def test_missing_configuration_file_is_explicit(tmp_path):
    missing = tmp_path / 'missing.yaml'
    snapshot = build_snapshot(
        'dev', tmp_path, 'sil', 'test', {}, 'map', 'hash', [missing], 'test'
    )
    assert snapshot['configuration_files'][0]['exists'] is False
    assert snapshot['configuration_files'][0]['sha256'] == ''


def test_write_snapshot_round_trip(tmp_path):
    snapshot = build_snapshot(
        'dev', tmp_path, 'sil', 'test', {}, 'map', 'hash', [], 'test'
    )
    path = write_snapshot(snapshot, tmp_path / 'out')
    assert json.loads(open(path, encoding='utf-8').read()) == snapshot
