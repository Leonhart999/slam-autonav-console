import json
import xml.etree.ElementTree as ET

from warehouse_robot_tests.result_writer import write_results


def records(passed=True):
    return [{
        'iteration': 1,
        'passed': passed,
        'final_state': 'COMPLETED' if passed else 'FAILED',
        'error_code': 0 if passed else 202,
        'collision_count': 0,
        'duration_sec': 1.25,
        'message': 'ok' if passed else 'failed',
    }]


def test_writes_three_evidence_formats(tmp_path):
    paths = write_results('baseline', records(), tmp_path)
    assert set(paths) == {'json', 'junit', 'report'}
    assert all(tmp_path in __import__('pathlib').Path(path).parents for path in paths.values())


def test_json_preserves_unicode_and_records(tmp_path):
    paths = write_results('基线', records(), tmp_path)
    assert json.loads(open(paths['json'], encoding='utf-8').read())[0]['passed']


def test_junit_pass_count(tmp_path):
    paths = write_results('baseline', records(), tmp_path)
    root = ET.parse(paths['junit']).getroot()
    assert root.attrib['tests'] == '1'
    assert root.attrib['failures'] == '0'


def test_junit_failure_contains_failure_node(tmp_path):
    paths = write_results('baseline', records(False), tmp_path)
    root = ET.parse(paths['junit']).getroot()
    assert root.find('.//failure') is not None


def test_markdown_contains_brand(tmp_path):
    paths = write_results('baseline', records(), tmp_path)
    text = open(paths['report'], encoding='utf-8').read()
    assert '凡猫测试学院' in text
    assert 'PASS' in text
