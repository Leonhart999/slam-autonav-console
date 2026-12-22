"""Write durable JSON and Markdown mission evidence."""

import json
from pathlib import Path


def write_reports(summary, output_directory):
    directory = Path(output_directory).expanduser()
    directory.mkdir(parents=True, exist_ok=True)
    json_path = directory / f'{summary.task_id}.json'
    markdown_path = directory / f'{summary.task_id}.md'
    data = summary.to_dict()
    json_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    markdown = (
        '# 智能割草机任务报告\n\n'
        f'- 任务 ID：`{summary.task_id}`\n'
        f'- 草坪 ID：`{summary.lawn_id}`\n'
        f'- 软件版本：`{summary.software_version}`\n'
        f'- 最终状态：`{summary.final_state}`\n'
        f'- 开始时间：{summary.started_at}\n'
        f'- 结束时间：{summary.ended_at}\n'
        f'- 任务耗时：{summary.duration_sec:.2f} s\n'
        f'- 行驶距离：{summary.traveled_distance:.2f} m\n'
        f'- 刀盘时间：{summary.blade_work_time:.2f} s\n'
        f'- 初始/最终电量：{summary.initial_battery:.1%} / '
        f'{summary.final_battery:.1%}\n'
        f'- 累计耗电：{summary.energy_consumed:.2%}\n'
        f'- 覆盖率：{summary.coverage_ratio:.2%}\n'
        f'- 漏割率：{summary.missed_ratio:.2%}\n'
        f'- 重复覆盖率：{summary.repeated_coverage_ratio:.2%}\n'
        f'- 暂停次数：{summary.pause_count}\n'
        f'- 返充次数：{summary.return_count}\n'
        f'- 重规划次数：{summary.replan_count}\n'
        f'- 恢复次数：{summary.recovery_count}\n'
        f'- 近障停车次数：{summary.obstacle_stop_count}\n'
        f'- 跳过路径段：{summary.skipped_segment_count}\n'
        f'- 累计阻塞时间：{summary.blocked_duration:.2f} s\n'
        f'- 结束原因：{summary.stop_reason or "无"}\n'
    )
    markdown_path.write_text(markdown, encoding='utf-8')
    return str(json_path), str(markdown_path)
