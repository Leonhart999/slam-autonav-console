"""Pure training-session model used by the ROS training controller."""

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path

import yaml


IDLE = 0
PREPARING = 1
RUNNING = 2
EVALUATING = 3
PASSED = 4
FAILED = 5


@dataclass(frozen=True)
class Experiment:
    """Validated course experiment definition."""

    experiment_id: str
    name: str
    objectives: tuple
    steps: tuple
    evidence: tuple
    rubric: dict


def load_experiments(directory):
    """Load all YAML experiments and reject ambiguous course definitions."""
    experiments = {}
    for path in sorted(Path(directory).glob('*.yaml')):
        data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
        required = ('experiment_id', 'name', 'steps', 'evidence', 'rubric')
        missing = [name for name in required if name not in data]
        if missing:
            raise ValueError(f'{path.name}: missing {", ".join(missing)}')
        experiment_id = str(data['experiment_id']).strip()
        if not experiment_id or experiment_id in experiments:
            raise ValueError(f'{path.name}: duplicate or empty experiment_id')
        if not isinstance(data['steps'], list) or not data['steps']:
            raise ValueError(f'{path.name}: steps must be a non-empty list')
        if not isinstance(data['evidence'], list) or not data['evidence']:
            raise ValueError(f'{path.name}: evidence must be a non-empty list')
        experiments[experiment_id] = Experiment(
            experiment_id=experiment_id,
            name=str(data['name']),
            objectives=tuple(data.get('objectives', [])),
            steps=tuple(data['steps']),
            evidence=tuple(str(item) for item in data['evidence']),
            rubric=dict(data['rubric']),
        )
    if not experiments:
        raise ValueError(f'no training experiments found in {directory}')
    return experiments


class TrainingSession:
    """Advance experiment checkpoints and compute an auditable score."""

    def __init__(self, experiments, pass_score=80.0):
        self.experiments = dict(experiments)
        self.pass_score = float(pass_score)
        self.reset()

    def reset(self):
        self.experiment = None
        self.state = IDLE
        self.step_index = 0
        self.submissions = []
        self.score = 0.0
        self.result_path = ''

    def start(self, experiment_id):
        if self.state in (RUNNING, EVALUATING):
            raise ValueError('another training experiment is active')
        if experiment_id not in self.experiments:
            raise ValueError(f'unknown experiment_id: {experiment_id}')
        self.experiment = self.experiments[experiment_id]
        self.state = RUNNING
        self.step_index = 0
        self.submissions = []
        self.score = 0.0
        self.result_path = ''

    @property
    def progress(self):
        if self.experiment is None:
            return 0.0
        return min(self.step_index / len(self.experiment.steps), 1.0)

    @property
    def current_step(self):
        if self.experiment is None:
            return ''
        if self.step_index >= len(self.experiment.steps):
            return '等待评分'
        return json.dumps(
            self.experiment.steps[self.step_index],
            ensure_ascii=False,
            sort_keys=True,
        )

    def complete_step(self, evidence_json):
        if self.state != RUNNING or self.experiment is None:
            raise ValueError('no running training experiment')
        if self.step_index >= len(self.experiment.steps):
            raise ValueError('all steps are already complete')
        try:
            evidence = json.loads(evidence_json or '{}')
        except json.JSONDecodeError as error:
            raise ValueError(f'invalid evidence JSON: {error.msg}') from error
        if not isinstance(evidence, dict):
            raise ValueError('evidence JSON must be an object')
        self.submissions.append(evidence)
        self.step_index += 1

    def evaluate(self, output_directory, metadata=None):
        if self.state != RUNNING or self.experiment is None:
            raise ValueError('no running training experiment')
        self.state = EVALUATING
        completed_ratio = self.progress
        submitted_keys = {
            str(key)
            for submission in self.submissions
            for key, value in submission.items()
            if value not in (None, '', [], {})
        }
        required = set(self.experiment.evidence)
        evidence_ratio = len(required & submitted_keys) / len(required)
        self.score = round(60.0 * completed_ratio + 40.0 * evidence_ratio, 1)
        all_steps_complete = self.step_index == len(self.experiment.steps)
        self.state = (
            PASSED
            if all_steps_complete and self.score >= self.pass_score
            else FAILED
        )
        self.result_path = self._write_result(
            output_directory,
            submitted_keys,
            metadata or {},
        )
        return self.score

    def _write_result(self, output_directory, submitted_keys, metadata):
        output = Path(output_directory)
        output.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().astimezone().strftime('%Y%m%d-%H%M%S')
        stem = f'{self.experiment.experiment_id}-{stamp}'
        record = {
            'organization': '凡猫测试学院',
            'product': '仓储移动机器人测试实训平台',
            'experiment_id': self.experiment.experiment_id,
            'experiment_name': self.experiment.name,
            'state': 'PASSED' if self.state == PASSED else 'FAILED',
            'score': self.score,
            'pass_score': self.pass_score,
            'completed_steps': self.step_index,
            'total_steps': len(self.experiment.steps),
            'required_evidence': list(self.experiment.evidence),
            'submitted_evidence': sorted(submitted_keys),
            'submissions': self.submissions,
            'metadata': metadata,
            'generated_at': datetime.now().astimezone().isoformat(),
        }
        json_path = output / f'{stem}.json'
        json_path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
        )
        lines = [
            '# 凡猫测试学院｜仓储移动机器人实训报告',
            '',
            f'- 实验：`{self.experiment.experiment_id}` {self.experiment.name}',
            f'- 学员：{metadata.get("student_id") or "未填写"}',
            f'- 班次：{metadata.get("class_batch") or "未填写"}',
            f'- 软件版本：`{metadata.get("software_version", "unknown")}`',
            f'- 结果：{record["state"]}',
            f'- 得分：{self.score:.1f} / 100（通过线 {self.pass_score:.1f}）',
            f'- 检查点：{self.step_index}/{len(self.experiment.steps)}',
            f'- 生成时间：{record["generated_at"]}',
            '',
            '| 证据项 | 状态 |',
            '|---|---|',
        ]
        for name in self.experiment.evidence:
            state = '已提交' if name in submitted_keys else '缺失'
            lines.append(f'| `{name}` | {state} |')
        report_path = output / f'{stem}.md'
        report_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return str(report_path)
