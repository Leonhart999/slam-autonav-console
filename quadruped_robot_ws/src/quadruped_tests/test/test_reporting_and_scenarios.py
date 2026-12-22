from pathlib import Path

import yaml

from quadruped_tests.reporting import write_reports
from quadruped_tests.scenario_runner import evaluate


SCENARIOS = Path(__file__).resolve().parents[3] / "scenarios"


def test_all_127_source_linked_scenarios_pass():
    paths = sorted(SCENARIOS.glob("*.yaml"))
    assert len(paths) == 127
    results = [evaluate(yaml.safe_load(path.read_text(encoding="utf-8"))) for path in paths]
    assert all(result["source_case_id"] for result in results)
    assert all(result["passed"] for result in results)


def test_reporting_writes_three_formats(tmp_path):
    scenario = yaml.safe_load((SCENARIOS / "startup_self_test.yaml").read_text(encoding="utf-8"))
    result = evaluate(scenario)
    paths = write_reports(result, tmp_path)
    assert all(path.exists() for path in paths)
    assert "TC-BOOT-001" in paths[2].read_text(encoding="utf-8")
