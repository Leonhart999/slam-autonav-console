#!/usr/bin/env python3
"""Repeat the headless unified-stack launch test and archive every result."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import time


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEST = (
    ROOT / 'install' / 'warehouse_robot_tests' / 'share'
    / 'warehouse_robot_tests' / 'launch_test'
    / 'warehouse_unified_stack_launch.py'
)


def run_once(command, timeout_sec, environment=None):
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=environment,
    )
    timed_out = False
    try:
        output, _ = process.communicate(timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.send_signal(signal.SIGINT)
        try:
            output, _ = process.communicate(timeout=15.0)
        except subprocess.TimeoutExpired:
            process.terminate()
            output, _ = process.communicate(timeout=5.0)
    return {
        'exit_code': process.returncode,
        'timed_out': timed_out,
        'duration_sec': round(time.monotonic() - started, 3),
        'output': output,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=20)
    parser.add_argument('--timeout-sec', type=float, default=120.0)
    parser.add_argument('--cooldown-sec', type=float, default=2.0)
    parser.add_argument(
        '--domain-base',
        type=int,
        default=180,
        help='first isolated ROS_DOMAIN_ID; one domain is used per iteration',
    )
    parser.add_argument(
        '--output-dir',
        default=str(ROOT / 'test_results' / 'stability' / 'repeated-launch'),
    )
    parser.add_argument('--launch-test', default=str(DEFAULT_TEST))
    args = parser.parse_args()
    if (
        args.count <= 0
        or args.timeout_sec <= 0.0
        or args.cooldown_sec < 0.0
    ):
        parser.error('count/timeout must be positive and cooldown non-negative')
    if args.domain_base < 0 or args.domain_base + args.count > 233:
        parser.error('domain-base through domain-base + count - 1 must be 0..232')
    test_path = Path(args.launch_test).resolve()
    if not test_path.is_file():
        parser.error(f'launch test does not exist: {test_path}')

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for index in range(1, args.count + 1):
        if index > 1 and args.cooldown_sec > 0.0:
            time.sleep(args.cooldown_sec)
        domain_id = args.domain_base + index - 1
        print(
            f'[{index}/{args.count}] running unified stack launch test '
            f'on ROS_DOMAIN_ID={domain_id}'
        )
        environment = dict(os.environ)
        environment['ROS_DOMAIN_ID'] = str(domain_id)
        result = run_once(
            ['launch_test', str(test_path)],
            args.timeout_sec,
            environment=environment,
        )
        log_path = output_dir / f'launch-{index:02d}.log'
        log_path.write_text(result.pop('output'), encoding='utf-8')
        result['iteration'] = index
        result['ros_domain_id'] = domain_id
        result['log_path'] = str(log_path)
        result['passed'] = result['exit_code'] == 0 and not result['timed_out']
        records.append(result)
        if not result['passed']:
            break

    report = {
        'organization': '凡猫测试学院',
        'product': '仓储移动机器人测试实训平台',
        'gate': 'repeated_unified_launch',
        'requested_count': args.count,
        'completed_count': len(records),
        'passed': len(records) == args.count and all(
            record['passed'] for record in records
        ),
        'generated_at': datetime.now().astimezone().isoformat(),
        'records': records,
    }
    report_path = output_dir / 'summary.json'
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(report_path)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
