"""Generate JSON, JUnit XML, and Markdown from deterministic scenario results."""

import json
from pathlib import Path
import xml.etree.ElementTree as ET


def write_reports(result, output_directory):
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    stem = result["scenario"]
    json_path = output / f"{stem}.json"
    junit_path = output / f"{stem}.junit.xml"
    markdown_path = output / f"{stem}.md"
    json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    suite = ET.Element(
        "testsuite", name="quadruped_0_3_0", tests="1",
        failures="0" if result["passed"] else "1",
    )
    case = ET.SubElement(
        suite, "testcase", classname="quadruped.scenario", name=stem,
    )
    if not result["passed"]:
        failure = ET.SubElement(case, "failure", message="; ".join(result["failures"]))
        failure.text = json.dumps(result, ensure_ascii=False)
    ET.ElementTree(suite).write(junit_path, encoding="utf-8", xml_declaration=True)
    status = "PASS" if result["passed"] else "FAIL"
    failures = "无" if not result["failures"] else "；".join(result["failures"])
    metric_lines = [f"- {key}: `{value}`" for key, value in result["metrics"].items()]
    markdown_path.write_text(
        "\n".join([
            f"# 四足机器人 0.8.0 场景报告：{stem}", "",
            f"- 关联用例：`{result['source_case_id']}`",
            f"- 结果：**{status}**",
            f"- 失败原因：{failures}", "", "## 指标", "", *metric_lines, "",
        ]),
        encoding="utf-8",
    )
    return json_path, junit_path, markdown_path


def write_summary(results, output_directory):
    output = Path(output_directory)
    passed = sum(result["passed"] for result in results)
    summary = {
        "schema_version": 1,
        "software_version": "0.8.0",
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "scenarios": [
            {"name": r["scenario"], "source_case_id": r["source_case_id"], "passed": r["passed"]}
            for r in results
        ],
    }
    (output / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    rows = [
        f"| {item['name']} | {item['source_case_id']} | {'PASS' if item['passed'] else 'FAIL'} |"
        for item in summary["scenarios"]
    ]
    (output / "summary.md").write_text(
        "\n".join([
            "# 四足机器人 0.8.0 自动场景汇总", "",
            f"- 总数：{summary['total']}", f"- 通过：{summary['passed']}",
            f"- 失败：{summary['failed']}", "",
            "| 场景 | 关联用例 | 结果 |", "| --- | --- | --- |", *rows, "",
        ]),
        encoding="utf-8",
    )
    return summary
