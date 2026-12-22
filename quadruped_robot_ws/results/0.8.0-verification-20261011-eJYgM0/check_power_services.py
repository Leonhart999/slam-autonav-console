"""Execute the runtime profile and low SOC checks from the 0.8.0 manual."""

import json
import argparse
from pathlib import Path
import rclpy
from std_srvs.srv import Trigger
from quadruped_interfaces.srv import SetEnduranceProfile, SetState
from observe_mission import Observer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', default='power-services')
    options = parser.parse_args()
    rclpy.init(args=[])
    node = Observer()
    node.wait_for_topics(require_markers=False)
    node.spin_for(1)
    root = Path(__file__).resolve().parent
    results = []

    def call(name, service_type, values):
        client = node.create_client(service_type, name)
        if not client.wait_for_service(timeout_sec=10):
            raise RuntimeError(f'{name} unavailable')
        request = service_type.Request()
        for key, value in values.items():
            setattr(request, key, value)
        future = client.call_async(request)
        rclpy.spin_until_future_complete(node, future, timeout_sec=10)
        response = future.result()
        node.destroy_client(client)
        if response is None:
            raise RuntimeError(f'{name} timeout')
        return dict(__import__('rosidl_runtime_py.convert', fromlist=['message_to_ordereddict'])
                    .message_to_ordereddict(response))

    def profile(soc=100.0, **overrides):
        values = dict(dynamic_mode=True, capacity_wh=500.0, initial_soc_percent=soc,
                      state_of_health=1.0, ambient_temperature_c=25.0, electronics_power_w=35.0,
                      nominal_drive_power_w=165.0, drive_efficiency=0.82,
                      regeneration_efficiency=0.10, internal_resistance_ohm=0.08,
                      motion_power_scale=12.0, time_scale=20.0)
        values.update(overrides)
        return call('/quadruped/power/set_endurance_profile', SetEnduranceProfile, values)

    def record(name, response, check):
        item = dict(name=name, response=response, latest=dict(node.latest), passed=bool(check))
        results.append(item)
        print(json.dumps({'check': name, 'passed': item['passed']}, ensure_ascii=False), flush=True)

    try:
        for name, invalid in [('invalid_capacity', {'capacity_wh': -1.0}),
                              ('invalid_time_scale', {'time_scale': 0.0})]:
            response = profile(**invalid)
            record(name, response, not response['accepted'])
        for soc, state, ratio in [(18.0, 'WARNING', 0.60), (8.0, 'CRITICAL', 0.30),
                                  (4.0, 'PROTECTED', 0.0)]:
            response = profile(soc)
            node.spin_for(2)
            power = node.latest['power']
            check = (response['accepted'] and power['state_name'] == state
                     and abs(power['speed_limit_ratio'] - ratio) < 1e-6
                     and power['return_home_required'])
            if soc == 4.0:
                check = check and not power['safe_to_operate'] and node.latest['safety']['stop_latched']
            record(f'soc_{int(soc)}', response, check)
        response = profile(100.0)
        node.spin_for(2)
        record('restore_does_not_resume', response, response['accepted']
               and node.latest['safety']['stop_latched'] and node.latest['robot']['state_name'] == 'SAFE_STOP')
        reset = call('/quadruped/safety/reset', Trigger, {})
        node.spin_for(1)
        recover = call('/quadruped/control/recover', Trigger, {})
        node.spin_for(2)
        record('explicit_recovery', {'safety_reset': reset, 'control_recover': recover},
               reset['success'] and recover['success'] and node.latest['robot']['state_name'] == 'STAND'
               and not node.latest['safety']['stop_latched'])
        response = profile(100.0, time_scale=1.0)
        node.spin_for(3)
        energy = node.latest['energy']
        record('real_time_scale', response, response['accepted'] and energy['time_scale'] == 1.0
               and abs(energy['actual_runtime_minutes'] - energy['equivalent_runtime_minutes']) < 1e-8)
        response = profile(100.0)
        node.spin_for(1)
        reset = call('/quadruped/power/reset_endurance', Trigger, {})
        node.spin_for(0.5)
        record('reset_endurance', reset, reset['success'] and node.latest['energy']['equivalent_runtime_minutes'] < 0.5
               and node.latest['power']['soc_percent'] > 99.0)
    except Exception as exc:
        results.append({'name': 'exception', 'passed': False, 'error': str(exc), 'latest': dict(node.latest)})
    finally:
        with (root / f'{options.label}.json').open('w') as stream:
            json.dump(results, stream, indent=2, ensure_ascii=False)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
