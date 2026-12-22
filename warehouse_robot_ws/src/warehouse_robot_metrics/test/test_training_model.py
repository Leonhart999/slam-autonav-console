import json
from pathlib import Path

import pytest

from warehouse_robot_metrics.training_model import (
    FAILED,
    IDLE,
    PASSED,
    RUNNING,
    TrainingSession,
    load_experiments,
)


def _write_experiment(directory, text=None):
    content = text or """
experiment_id: EXP-001
name: 定位实验
steps:
  - observe: localization
  - reset: localization
evidence: [before, after]
rubric: {operation: 100}
"""
    (directory / 'experiment.yaml').write_text(content, encoding='utf-8')


def test_loads_valid_experiment(tmp_path):
    _write_experiment(tmp_path)
    experiments = load_experiments(tmp_path)
    assert experiments['EXP-001'].name == '定位实验'
    assert len(experiments['EXP-001'].steps) == 2


def test_rejects_invalid_experiment(tmp_path):
    _write_experiment(tmp_path, 'experiment_id: EXP-001\n')
    with pytest.raises(ValueError, match='missing'):
        load_experiments(tmp_path)


def test_session_advances_and_reports_pass(tmp_path):
    _write_experiment(tmp_path)
    session = TrainingSession(load_experiments(tmp_path))
    session.start('EXP-001')
    assert session.state == RUNNING
    session.complete_step(json.dumps({'before': 'LOCALIZED'}))
    session.complete_step(json.dumps({'after': 'LOCALIZED'}))
    assert session.evaluate(
        tmp_path,
        metadata={
            'student_id': 'FM-001',
            'class_batch': '2026-08-A',
            'software_version': '0.3.0',
        },
    ) == 100.0
    assert session.state == PASSED
    assert session.progress == 1.0
    assert (tmp_path / session.result_path.split('/')[-1]).is_file()
    report = Path(session.result_path).read_text(encoding='utf-8')
    assert 'FM-001' in report
    assert '2026-08-A' in report


def test_incomplete_evidence_fails(tmp_path):
    _write_experiment(tmp_path)
    session = TrainingSession(load_experiments(tmp_path))
    session.start('EXP-001')
    session.complete_step('{}')
    assert session.evaluate(tmp_path) == 30.0
    assert session.state == FAILED


def test_incomplete_steps_cannot_pass(tmp_path):
    _write_experiment(tmp_path)
    session = TrainingSession(load_experiments(tmp_path))
    session.start('EXP-001')
    session.complete_step(json.dumps({'before': 1, 'after': 1}))
    assert session.evaluate(tmp_path) == 70.0
    assert session.state == FAILED


def test_reset_clears_session(tmp_path):
    _write_experiment(tmp_path)
    session = TrainingSession(load_experiments(tmp_path))
    session.start('EXP-001')
    session.reset()
    assert session.state == IDLE
    assert session.experiment is None


def test_rejects_bad_evidence_json(tmp_path):
    _write_experiment(tmp_path)
    session = TrainingSession(load_experiments(tmp_path))
    session.start('EXP-001')
    with pytest.raises(ValueError, match='invalid evidence JSON'):
        session.complete_step('{')
