"""Run each documented profile in a fresh, isolated Gazebo process group."""

import os
import signal
import subprocess
import time
from pathlib import Path

root = Path(__file__).resolve().parent
os.environ['ROS_DOMAIN_ID'] = '182'
os.environ['GAZEBO_MASTER_URI'] = 'http://127.0.0.1:11482'
cases = [('flat_trot', 'TROT', '0.30', 60), ('standby', 'STAND', '0.0', 120),
         ('high_load_trot', 'TROT', '0.30', 60), ('slope_walk', 'WALK', '0.08', 60),
         ('cold_battery', 'WALK', '0.20', 60), ('aged_battery', 'WALK', '0.20', 60)]

for profile, gait, speed, duration in cases:
    label = profile + '-retry' if profile == 'flat_trot' else profile
    print(f'Starting fresh profile: {profile}', flush=True)
    with (root / f'gazebo-{label}.log').open('w') as log:
        process = subprocess.Popen(
            ['ros2', 'launch', 'quadruped_power', 'endurance.launch.py', f'profile:={profile}',
             'gui:=false', 'rviz:=false'], stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            args = ['python3', str(root / 'observe_mission.py'), '--profile', label,
                    '--gait', gait, '--speed', speed, '--seconds', str(duration), '--startup-reset']
            if profile == 'slope_walk':
                args += ['--terrain', 'slope_up']
            subprocess.run(args, timeout=duration + 130, check=False)
        except Exception as exc:
            print(f'{profile}: {exc}', flush=True)
        finally:
            try:
                os.killpg(process.pid, signal.SIGINT)
                process.wait(timeout=15)
            except ProcessLookupError:
                pass
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=10)
    time.sleep(1)
