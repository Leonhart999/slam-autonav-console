"""Real Cartographer, synthetic stationary robot, strictly isolated from hardware."""
import json
import math
import os
from pathlib import Path
import queue
import subprocess
import tempfile
import threading
import time

from runtime_env import isolated_runtime_environment

if os.environ.get('ROS_DOMAIN_ID') != '187' or os.environ.get('ROS_LOCALHOST_ONLY') != '1':
    raise SystemExit('Refusing to run outside localhost-only ROS domain 187.')

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
import yaml


def main():
    rclpy.init()
    node = rclpy.create_node('fanmao_mapping_test_robot')
    odom_pub = node.create_publisher(Odometry, '/odom', qos_profile_sensor_data)
    scan_pub = node.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
    velocities = []
    node.create_subscription(Twist, '/cmd_vel', lambda msg: velocities.append(msg), 10)
    inbox, replies, state, frames = queue.Queue(), {}, {}, []
    req = 0
    child = None
    competing_node = None
    sensors = True
    rotating, yaw = False, 0.0
    last_pose = time.monotonic()
    last_scan = 0
    with tempfile.TemporaryDirectory(prefix='fanmao-mapping-') as directory:
        with open(Path(directory)/'bridge.log', 'w+') as log:
            def pump():
                nonlocal state, last_scan, last_pose, yaw
                now = time.monotonic()
                if rotating and sensors: yaw += (now-last_pose)*0.15
                last_pose = now
                stamp = node.get_clock().now().to_msg()
                if sensors:
                    odom = Odometry()
                    odom.header.stamp, odom.header.frame_id, odom.child_frame_id = stamp, 'odom', 'base_footprint'
                    odom.pose.pose.orientation.w, odom.pose.pose.orientation.z = math.cos(yaw/2), math.sin(yaw/2)
                    odom.twist.twist.angular.z = 0.15 if rotating else 0.0
                    odom_pub.publish(odom)
                    if time.monotonic()-last_scan > 0.1:
                        scan = LaserScan()
                        scan.header.stamp, scan.header.frame_id = stamp, 'laser_frame'
                        scan.range_min, scan.range_max = 0.1, 8.0
                        scan.angle_min, scan.angle_max = -math.pi, math.pi-math.pi/180
                        scan.angle_increment = math.pi/180
                        scan.scan_time = 0.1
                        scan.ranges = [min(2.0/max(abs(math.cos(a)), 1e-6), 1.6/max(abs(math.sin(a)), 1e-6))
                                       for a in (yaw+scan.angle_min+i*scan.angle_increment for i in range(360))]
                        scan_pub.publish(scan)
                        last_scan = time.monotonic()
                rclpy.spin_once(node, timeout_sec=0.02)
                while not inbox.empty():
                    msg = inbox.get_nowait()
                    if msg.get('type') == 'state': state = msg['state']
                    if msg.get('type') == 'reply': replies[msg['id']] = msg
                    if msg.get('type') == 'map' and msg['map']: frames.append(msg['map'])
                time.sleep(0.02)

            def wait(condition, seconds=15):
                deadline = time.monotonic()+seconds
                while time.monotonic() < deadline:
                    pump()
                    if condition(): return
                log.seek(0)
                raise AssertionError(f'Timed out: {state}\n{log.read()[-5000:]}')

            def call(method, params=None):
                nonlocal req
                req += 1
                child.stdin.write(json.dumps(dict(id=req, method=method, params=params or {}))+'\n')
                child.stdin.flush()
                wait(lambda: req in replies)
                return replies.pop(req)

            def success(method, params=None):
                reply = call(method, params)
                assert 'error' not in reply, reply
                return reply['result']

            try:
                child = subprocess.Popen(['/usr/bin/python3', '-u', '-m', 'fanmao_device.bridge',
                                          '--workspace', '/tmp/synthetic', '--observe-services'],
                                         env={**isolated_runtime_environment(directory), 'FANMAO_MAPS_DIR': directory}, stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, stderr=log, text=True)
                def reader():
                    for line in child.stdout:
                        try: inbox.put(json.loads(line))
                        except ValueError: pass
                threading.Thread(target=reader, daemon=True).start()
                wait(lambda: state.get('bridge') == 'ready')
                success('connect')
                wait(lambda: state.get('canArm'))
                competing_node = rclpy.create_node('amcl')
                wait(lambda: 'amcl' in state['mapping']['startBlockReason'])
                assert 'error' in call('mapping.start')
                assert competing_node.get_name() == 'amcl'
                competing_node.destroy_node(); competing_node = None
                wait(lambda: not state['mapping']['startBlockReason'], 35)
                success('mapping.start')
                wait(lambda: state['mapping']['status'] == 'running', 50)
                assert frames and state['mapping']['pose'] is not None
                assert state['mapping']['mapFresh'] and state['mapping']['unsaved']
                assert node.count_publishers('/cmd_vel') == 0
                assert 'error' in call('mapping.start')
                print('PASS: conflict refusal, real Cartographer map + map-frame pose; no velocity publisher', flush=True)
                # Simulate a slow turn so multiple scans accumulate confident free
                # space and occupied walls; this changes sensor data only.
                rotating = True
                explored_until = time.monotonic()+8
                wait(lambda: time.monotonic() >= explored_until)
                rotating = False
                saved = success('mapping.save', {'name': '合成房间'})
                path = Path(saved['path'])
                metadata = yaml.safe_load(path.read_text())
                assert metadata['image'] == 'map.pgm' and metadata['resolution'] > 0
                assert path.with_suffix('.pgm').read_bytes().startswith(b'P5\n')
                pixels = path.with_suffix('.pgm').read_bytes().split(b'255\n', 1)[1]
                assert 0 in pixels and 254 in pixels and 128 in pixels, 'Export must contain walls, free space and unknown cells'
                exported = next(frame for frame in frames if frame['contentId'] == saved['contentId'])
                assert metadata['origin'][:2] == [exported['origin']['x'], exported['origin']['y']]
                print('PASS: live snapshot saved as PGM + YAML', flush=True)
                success('arm', {'sentAt': time.time()*1000})
                sensors = False
                wait(lambda: not state['armed'] and not state['scan']['fresh'])
                wait(lambda: state['mapping']['pose'] is None and not state['mapping']['mapFresh'])
                assert 'error' in call('mapping.save', {'name': 'stale'})
                assert not state['canArm']
                print('PASS: lost sensors/TF/map lock control and reject live save', flush=True)
                success('mapping.stop')
                wait(lambda: state['mapping']['status'] == 'stopped')
                assert state['mapping']['hasMap'] and not state['mapping']['mapFresh']
                assert state['connected'] and state['services'] == {'agent': 'external', 'lidar': 'external'}
                assert 'error' in call('mapping.save', {'name': '../outside'})
                assert 'error' in call('mapping.save', {'name': '合成房间'})
                success('mapping.save', {'name': '最后快照'})
                wait(lambda: not state['mapping']['unsaved'])
                print('PASS: stopped snapshot save and duplicate/name protection', flush=True)
                sensors = True
                wait(lambda: not state['mapping']['startBlockReason'], 35)
                success('mapping.start')
                wait(lambda: state['mapping']['status'] == 'running', 50)
                print('PASS: second mapping session receives fresh map + TF', flush=True)
                success('mapping.stop')
                wait(lambda: state['mapping']['status'] == 'stopped' and not state['mapping']['startBlockReason'], 35)
                assert state['mapping']['unsaved']
                assert '尚未保存' in call('mapping.start')['error']
                success('mapping.start', {'discardUnsaved': True})
                wait(lambda: state['mapping']['status'] == 'running', 50)
                success('mapping.stop')
                assert all(msg.linear.x == 0 and msg.angular.z == 0 for msg in velocities)
                print('PASS: stop preserves snapshot/external devices; collision/traversal protection; discard/restart', flush=True)
                child.stdin.close()
                wait(lambda: child.poll() is not None)
                assert child.returncode == 0
                print('ALL PASS: real SLAM on synthetic data, isolated domain 187, zero motion', flush=True)
            finally:
                if child and child.poll() is None:
                    child.terminate()
                    try: child.wait(timeout=10)
                    except subprocess.TimeoutExpired: child.kill(); child.wait()
                if competing_node: competing_node.destroy_node()
                node.destroy_node()
                if rclpy.ok(): rclpy.shutdown()


if __name__ == '__main__':
    main()
