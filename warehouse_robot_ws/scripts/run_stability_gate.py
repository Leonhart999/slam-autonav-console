#!/usr/bin/env python3
"""Run the unified SIL stack, sample node health, and archive a stability report."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import signal
import subprocess
import time


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_NODES = {
    '/warehouse_diagnostics',
    '/warehouse_hardware_status',
    '/warehouse_mission',
    '/warehouse_simulation',
    '/warehouse_transport_faults',
}


def list_nodes():
    result = subprocess.run(
        ['ros2', 'node', 'list'],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=10.0,
        check=False,
    )
    nodes = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    return result.returncode, nodes, result.stderr.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--duration-min', type=float, default=60.0)
    parser.add_argument('--interval-sec', type=float, default=10.0)
    parser.add_argument('--startup-timeout-sec', type=float, default=45.0)
    parser.add_argument(
        '--output-dir',
        default=str(ROOT / 'test_results' / 'stability' / 'sil'),
    )
    args = parser.parse_args()
    if (
        args.duration_min <= 0.0
        or args.interval_sec <= 0.0
        or args.startup_timeout_sec <= 0.0
    ):
        parser.error('duration, interval and startup timeout must be positive')

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / 'stack.log'
    log_file = log_path.open('w', encoding='utf-8')
    process = subprocess.Popen(
        [
            'ros2', 'launch', 'warehouse_robot_bringup',
            'warehouse_robot.launch.py', 'mode:=sil', 'rviz:=false',
            'panel:=false',
        ],
        cwd=ROOT,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        text=True,
    )
    startup_samples = []
    samples = []
    startup_deadline = time.monotonic() + args.startup_timeout_sec
    startup_ready = False
    try:
        while time.monotonic() < startup_deadline and process.poll() is None:
            time.sleep(min(args.interval_sec, 1.0))
            code, nodes, error = list_nodes()
            missing = sorted(REQUIRED_NODES - nodes)
            startup_samples.append({
                'node_count': len(nodes),
                'missing_nodes': missing,
                'query_exit_code': code,
                'query_error': error,
            })
            if code == 0 and not missing:
                startup_ready = True
                break

        deadline = time.monotonic() + args.duration_min * 60.0
        while (
            startup_ready
            and time.monotonic() < deadline
            and process.poll() is None
        ):
            time.sleep(min(args.interval_sec, max(deadline - time.monotonic(), 0.0)))
            code, nodes, error = list_nodes()
            missing = sorted(REQUIRED_NODES - nodes)
            samples.append({
                'elapsed_sec': round(
                    args.duration_min * 60.0 - max(deadline - time.monotonic(), 0.0),
                    3,
                ),
                'node_count': len(nodes),
                'missing_nodes': missing,
                'query_exit_code': code,
                'query_error': error,
            })
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=20.0)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=5.0)
        log_file.close()

    report = {
        'organization': '凡猫测试学院',
        'product': '仓储移动机器人测试实训平台',
        'gate': 'sil_stability',
        'requested_duration_min': args.duration_min,
        'sample_interval_sec': args.interval_sec,
        'startup_timeout_sec': args.startup_timeout_sec,
        'startup_ready': startup_ready,
        'stack_exit_code': process.returncode,
        'passed': startup_ready and bool(samples) and all(
            sample['query_exit_code'] == 0 and not sample['missing_nodes']
            for sample in samples
        ) and process.returncode == 0,
        'generated_at': datetime.now().astimezone().isoformat(),
        'stack_log': str(log_path),
        'startup_samples': startup_samples,
        'samples': samples,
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
