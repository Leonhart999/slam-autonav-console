"""Evaluation caches must match the trajectories the worker was started with."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.evaluation import EvalError, Evaluation


def test_evaluation_does_not_cache_result_when_input_changes(tmp_path):
    d = tmp_path / 'run'
    d.mkdir()
    est, gt = d / 'est.tum', d / 'gt.tum'
    est.write_text('old input', encoding='utf-8')
    gt.write_text('ground truth', encoding='utf-8')
    service = Evaluation({'mapping': {'runs_dir': str(tmp_path)}}, None)

    def write_result(job, *_):
        Path(job['out']).write_text(json.dumps({
            'params': job['params'], 'source_signature': job['source_signature'], 'ape': {'rmse': 1},
        }), encoding='utf-8')

    def change_during_worker(job, *args):
        est.write_text('new input after worker started', encoding='utf-8')
        write_result(job, *args)

    with patch.object(service, '_worker', side_effect=change_during_worker):
        with pytest.raises(EvalError) as error:
            service._run_evo(d, gt, 'eval.json', 'eval_error.json')
    assert error.value.status == 409
    assert service._cached(d) is None

    with patch.object(service, '_worker', side_effect=write_result):
        service._run_evo(d, gt, 'eval.json', 'eval_error.json')
    assert service._cached(d)['ape']['rmse'] == 1
