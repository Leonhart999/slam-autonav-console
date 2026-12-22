"""Write scenario results as JSON, Markdown and JUnit."""

import json
from pathlib import Path
import xml.etree.ElementTree as ET


def write_result(result, output_directory):
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    stem = result['scenario_id']
    json_path = output / f'{stem}.json'
    markdown_path = output / f'{stem}.md'
    junit_path = output / f'{stem}.xml'
    json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    markdown_path.write_text(
        '# 割草机场景结果\n\n'
        f'- 场景：`{stem}`\n'
        f'- 结果：`{"PASS" if result["passed"] else "FAIL"}`\n'
        f'- 最终状态：`{result["final_state"]}`\n'
        f'- 覆盖率：{result["coverage_ratio"]:.2%}\n'
        f'- 返充次数：{result["return_count"]}\n'
        f'- 耗时：{result["duration_sec"]:.2f} s\n'
        f'- 障碍物接触次数：{result.get("contact_count", 0)}\n'
        f'- 行驶距离：{result.get("traveled_distance", 0.0):.2f} m\n'
        f'- 语音事件：{", ".join(result.get("voice_events", [])) or "无"}\n'
        f'- 缺失语音事件：'
        f'{", ".join(result.get("missing_voice_events", [])) or "无"}\n'
        f'- 任务状态轨迹：'
        f'{" → ".join(result.get("mission_states", [])) or "无"}\n'
        f'- 重规划/恢复/停车：{result.get("replan_count", 0)} / '
        f'{result.get("recovery_count", 0)} / '
        f'{result.get("obstacle_stop_count", 0)}\n'
        f'- 阻塞时长：{result.get("blocked_duration", 0.0):.2f} s\n'
        f'- 消息：{result["message"]}\n',
        encoding='utf-8',
    )
    suite = ET.Element('testsuite', name=stem, tests='1')
    case = ET.SubElement(
        suite, 'testcase', name=stem, time=f'{result["duration_sec"]:.3f}'
    )
    if not result['passed']:
        failure = ET.SubElement(case, 'failure', message=result['message'])
        failure.text = json.dumps(result, ensure_ascii=False)
    ET.ElementTree(suite).write(
        junit_path, encoding='utf-8', xml_declaration=True
    )
    return str(json_path), str(markdown_path), str(junit_path)
