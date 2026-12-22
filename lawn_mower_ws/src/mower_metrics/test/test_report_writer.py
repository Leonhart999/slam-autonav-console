import json

from mower_metrics.accumulator import MissionSummary
from mower_metrics.report_writer import write_reports


def test_report_writer_creates_json_and_markdown(tmp_path):
    summary = MissionSummary(
        'task-1', 'lawn', '0.5.0', 'COMPLETED',
        '2026-08-18T00:00:00+00:00', '2026-08-18T00:00:10+00:00',
        10.0, 5.0, 7.0, 1.0, 0.8, 0.2,
        0.98, 0.02, 0.05, 0, 1, 2, 1, 3, 0, 4.5, '',
    )

    json_path, markdown_path = write_reports(summary, tmp_path)

    assert json.loads(open(json_path, encoding='utf-8').read())[
        'final_state'
    ] == 'COMPLETED'
    assert '智能割草机任务报告' in open(
        markdown_path, encoding='utf-8'
    ).read()
    assert '软件版本：`0.5.0`' in open(
        markdown_path, encoding='utf-8'
    ).read()
