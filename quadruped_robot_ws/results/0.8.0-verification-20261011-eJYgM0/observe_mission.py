"""Capture ROS evidence while executing the documented endurance command."""

import argparse
import json
import math
import subprocess
import time
from pathlib import Path

import rclpy
from rclpy.node import Node
from rosidl_runtime_py.convert import message_to_ordereddict
from quadruped_interfaces.msg import EnergyMetrics, PowerState, RobotState, SafetyState, EstimationState
from visualization_msgs.msg import MarkerArray


class Observer(Node):
    def __init__(self):
        super().__init__('endurance_validation_observer')
        self.latest = {}
        self.energy_samples = []
        self.power_samples = []
        for key, msg_type, topic in (
            ('energy', EnergyMetrics, '/quadruped/energy_metrics'),
            ('power', PowerState, '/quadruped/power_state'),
            ('robot', RobotState, '/quadruped/robot_state'),
            ('safety', SafetyState, '/quadruped/safety_state'),
            ('estimation', EstimationState, '/quadruped/estimation_state'),
            ('markers', MarkerArray, '/quadruped/energy_markers'),
        ):
            self.create_subscription(msg_type, topic, lambda msg, k=key: self.receive(k, msg), 10)

    def receive(self, key, msg):
        data = message_to_ordereddict(msg)
        if key == 'markers':
            data = {'count': len(msg.markers), 'text': [m.text for m in msg.markers if m.text]}
        self.latest[key] = data
        if key == 'energy':
            self.energy_samples.append(data)
        elif key == 'power':
            self.power_samples.append(data)

    def spin_for(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.1)

    def wait_for_topics(self, require_markers=True):
        required = ('energy', 'power', 'robot', 'safety')
        if require_markers:
            required += ('markers',)
        end = time.monotonic() + 50
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.1)
            if all(key in self.latest for key in required):
                return
        raise RuntimeError('required ROS topics were not all received')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', required=True)
    parser.add_argument('--gait', default='WALK')
    parser.add_argument('--speed', default='0.20')
    parser.add_argument('--seconds', type=int, default=60)
    parser.add_argument('--terrain')
    parser.add_argument('--startup-reset', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    rclpy.init(args=[])
    node = Observer()
    result = {'profile': args.profile, 'requested_seconds': args.seconds}
    try:
        node.wait_for_topics()
        node.spin_for(3)
        if args.startup_reset and node.latest['safety']['stop_latched']:
            result['startup_latch'] = dict(node.latest)
            if node.latest.get('estimation', {}).get('state_name') == 'STABLE' and node.latest['power']['safe_to_operate']:
                recovery = subprocess.run(
                    ['ros2', 'service', 'call', '/quadruped/safety/reset', 'std_srvs/srv/Trigger', '{}'],
                    capture_output=True, text=True, timeout=15,
                )
                result['startup_reset_response'] = recovery.stdout + recovery.stderr
                node.spin_for(1)
                if node.latest['robot']['state_name'] == 'SAFE_STOP':
                    recovery = subprocess.run(
                        ['ros2', 'service', 'call', '/quadruped/control/recover', 'std_srvs/srv/Trigger', '{}'],
                        capture_output=True, text=True, timeout=15,
                    )
                    result['startup_control_recovery_response'] = recovery.stdout + recovery.stderr
                    node.spin_for(1)
        if args.terrain:
            placement = subprocess.run(
                ['ros2', 'run', 'quadruped_gazebo', 'terrain_teleport.py', '--terrain', args.terrain],
                capture_output=True, text=True, timeout=20,
            )
            result['terrain_response'] = placement.stdout + placement.stderr
            result['terrain_exit_code'] = placement.returncode
            node.spin_for(2)
        reset = subprocess.run(
            ['ros2', 'service', 'call', '/quadruped/power/reset_endurance', 'std_srvs/srv/Trigger', '{}'],
            capture_output=True, text=True, timeout=15,
        )
        result['reset_response'] = reset.stdout + reset.stderr
        node.spin_for(1)
        result['before'] = dict(node.latest)
        node.energy_samples.clear()
        node.power_samples.clear()
        command = ['ros2', 'run', 'quadruped_power', 'endurance_mission', '--gait', args.gait,
                   '--speed', args.speed, '--actual-seconds', str(args.seconds)]
        result['command'] = command
        started = time.monotonic()
        with (root / f'{args.profile}-mission.log').open('w') as log:
            proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                rclpy.spin_once(node, timeout_sec=0.1)
                if time.monotonic() - started > args.seconds + 50:
                    proc.terminate()
                    proc.wait(timeout=10)
                    result['timeout'] = True
                    break
        node.spin_for(1)
        result['exit_code'] = proc.returncode
        result['wall_seconds'] = time.monotonic() - started
        result['after'] = dict(node.latest)
        energy = node.energy_samples
        power = node.power_samples
        result['samples'] = len(energy)
        result['energy_monotonic'] = all(a['consumed_energy_wh'] <= b['consumed_energy_wh'] + 1e-8
                                         for a, b in zip(energy, energy[1:]))
        result['soc_monotonic'] = all(a['soc_percent'] + 1e-8 >= b['soc_percent']
                                      for a, b in zip(power, power[1:]))
        result['power_finite'] = all(math.isfinite(m['instantaneous_power_w']) for m in energy)
        result['mission_pass'] = (proc.returncode == 0 and node.latest['robot']['state_name'] == 'STAND'
                                  and not node.latest['safety']['stop_latched'])
        with (root / f'{args.profile}-samples.json').open('w') as stream:
            json.dump({'energy': energy, 'power': power}, stream, indent=2, ensure_ascii=False)
    except Exception as exc:
        result['error'] = str(exc)
        result['latest'] = dict(node.latest)
        result['mission_pass'] = False
    finally:
        with (root / f'{args.profile}-runtime.json').open('w') as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False)
        node.destroy_node()
        rclpy.shutdown()
    print(json.dumps({k: result[k] for k in ('profile', 'mission_pass', 'exit_code', 'wall_seconds', 'error')
                      if k in result}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
