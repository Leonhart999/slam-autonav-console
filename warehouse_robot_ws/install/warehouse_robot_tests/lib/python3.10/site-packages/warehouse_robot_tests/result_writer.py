"""Write JSON, JUnit XML and branded Markdown scenario evidence."""

from datetime import datetime
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def write_results(scenario_name, records, output_directory):
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().astimezone().strftime('%Y%m%d-%H%M%S')
    stem = f'{scenario_name}-{stamp}'

    json_path = output / f'{stem}.json'
    json_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )

    suite = ET.Element(
        'testsuite',
        name=scenario_name,
        tests=str(len(records)),
        failures=str(sum(not record['passed'] for record in records)),
        timestamp=datetime.now().astimezone().isoformat(),
    )
    for record in records:
        case = ET.SubElement(
            suite,
            'testcase',
            classname='warehouse_robot.scenario',
            name=f"{scenario_name}[{record['iteration']}]",
            time=f"{record['duration_sec']:.3f}",
        )
        if not record['passed']:
            failure = ET.SubElement(case, 'failure', message=record['message'])
            failure.text = json.dumps(record, ensure_ascii=False)
    junit_path = output / f'{stem}.junit.xml'
    ET.ElementTree(suite).write(
        junit_path, encoding='utf-8', xml_declaration=True
    )

    passed = sum(record['passed'] for record in records)
    lines = [
        '# 凡猫测试学院｜仓储移动机器人场景执行报告',
        '',
        f'- 场景：`{scenario_name}`',
        f'- 软件版本：`{records[0].get("software_version", "unknown")}`',
        f'- 地图：`{records[0].get("map_id", "unknown")}`',
        f'- 地图校验和：`{records[0].get("map_checksum", "unknown")}`',
        f'- 通过：{passed}/{len(records)}',
        f'- 生成时间：{datetime.now().astimezone().isoformat()}',
        '',
        '| 轮次 | 结果 | 任务结果 | 错误码 | 碰撞 | 耗时/s | 说明 |',
        '|---:|---|---|---:|---:|---:|---|',
    ]
    for record in records:
        lines.append(
            f"| {record['iteration']} | {'PASS' if record['passed'] else 'FAIL'} | "
            f"{record['final_state']} | {record['error_code']} | "
            f"{record['collision_count']} | {record['duration_sec']:.2f} | "
            f"{record['message']} |"
        )
    report_path = output / f'{stem}.md'
    report_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return {
        'json': str(json_path),
        'junit': str(junit_path),
        'report': str(report_path),
    }
