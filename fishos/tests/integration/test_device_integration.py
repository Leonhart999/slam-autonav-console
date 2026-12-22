"""Synthetic ROS test only. Requires ROS_DOMAIN_ID=187 and ROS_LOCALHOST_ONLY=1."""
import json
import os
from pathlib import Path
import queue
import subprocess
import tempfile
import threading
import time

from runtime_env import isolated_runtime_environment

if os.environ.get('ROS_DOMAIN_ID') != '187' or os.environ.get('ROS_LOCALHOST_ONLY') != '1':
    raise SystemExit('Refusing to run: use ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1, never the robot domain.')

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan, BatteryState
from rclpy.qos import qos_profile_sensor_data


def main():
    rclpy.init()
    node = rclpy.create_node('fishos_desktop_test_robot')
    odom_pub = node.create_publisher(Odometry, '/odom', qos_profile_sensor_data)
    scan_pub = node.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
    velocities = []
    node.create_subscription(Twist, '/cmd_vel', lambda msg: velocities.append((time.monotonic(), msg.linear.x, msg.angular.z)), 10)
    inbox = queue.Queue()
    state, replies = {}, {}
    child = None
    log = tempfile.NamedTemporaryFile(prefix='fishos-desktop-test-', suffix='.log', mode='w+')
    storage = tempfile.TemporaryDirectory(prefix='fanmao-device-')
    lease = None
    sequence = 0
    req = 0
    last_drive = 0
    velocity = [0.0, 0.0]
    scan_enabled, odom_enabled = True, True
    nearest, stamp_offset = 1.0, 0
    battery_pub = None
    battery_enabled = True
    battery_percentage = float('nan')

    def send(method, params=None, identity=None):
        child.stdin.write(json.dumps(dict(method=method, params=params or {}, id=identity))+'\n')
        child.stdin.flush()

    def pump():
        nonlocal state, sequence, last_drive
        stamp = node.get_clock().now().to_msg()
        stamp.sec -= stamp_offset
        if battery_pub is not None and battery_enabled:
            battery = BatteryState()
            battery.header.stamp = stamp
            battery.present = True
            battery.voltage = 12.3
            battery.percentage = battery_percentage
            battery_pub.publish(battery)
        if odom_enabled:
            msg = Odometry()
            msg.header.stamp, msg.header.frame_id, msg.child_frame_id = stamp, 'odom', 'base_footprint'
            msg.pose.pose.orientation.w = 1.0
            odom_pub.publish(msg)
        if scan_enabled:
            scan = LaserScan()
            scan.header.stamp, scan.header.frame_id = stamp, 'laser_frame'
            # Synthetic sensor supports returns below the 10 cm policy threshold.
            scan.range_min, scan.range_max, scan.angle_increment = 0.05, 8.0, 0.1
            scan.ranges = [float(nearest)]*64
            scan_pub.publish(scan)
        if lease and time.monotonic()-last_drive >= 0.08:
            sequence += 1
            send('drive', dict(session=lease, sequence=sequence, linear=velocity[0], angular=velocity[1], sentAt=time.time()*1000))
            last_drive = time.monotonic()
        rclpy.spin_once(node, timeout_sec=0.02)
        while not inbox.empty():
            message = inbox.get_nowait()
            if message.get('type') == 'state': state = message['state']
            if message.get('type') == 'reply': replies[message['id']] = message
        time.sleep(0.02)

    def wait(condition, seconds=10):
        deadline = time.monotonic()+seconds
        while time.monotonic() < deadline:
            pump()
            if condition(): return
        raise AssertionError(f'Timed out. State: {state}; log: {log.name}')

    def call(method, params=None):
        nonlocal req
        req += 1
        send(method, params, req)
        wait(lambda: req in replies)
        return replies.pop(req)

    def arm():
        nonlocal lease, sequence
        velocity[:] = [0, 0]
        wait(lambda: state.get('canArm'))
        reply = call('arm', {'sentAt': time.time()*1000})
        assert 'error' not in reply, reply
        lease, sequence = reply['result'], 0
        wait(lambda: state.get('armed'))

    def moving():
        start = time.monotonic()
        velocity[:] = [0.05, 0]
        wait(lambda: any(t >= start and x > 0 for t, x, _ in velocities))

    def stopped_since(start):
        return any(t >= start and x == 0 and z == 0 for t, x, z in velocities)

    try:
        child = subprocess.Popen(['/usr/bin/python3', '-u', '-m', 'fanmao_device.bridge',
                                  '--workspace', '/tmp/fishos-desktop-synthetic', '--observe-services'],
                                 env=isolated_runtime_environment(storage.name),
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True)
        def reader():
            for line in child.stdout:
                try: inbox.put(json.loads(line))
                except ValueError: pass
        threading.Thread(target=reader, daemon=True).start()
        wait(lambda: state.get('bridge') == 'ready')
        assert 'error' not in call('connect')
        wait(lambda: state.get('canArm'))
        assert node.count_publishers('/cmd_vel') == 0, 'Connecting must not create a velocity publisher'

        assert state['battery']['status'] == 'waiting'
        battery_pub = node.create_publisher(BatteryState, '/fishbot/battery_state', qos_profile_sensor_data)
        wait(lambda: state['battery']['status'] == 'live')
        assert state['battery']['topic'] == '/fishbot/battery_state'
        assert state['battery']['percentage'] is None
        assert abs(state['battery']['voltage'] - 12.3) < .01
        battery_percentage = .65
        wait(lambda: abs((state['battery']['percentage'] or 0) - .65) < .001)
        battery_percentage = .15
        wait(lambda: abs((state['battery']['percentage'] or 0) - .15) < .001)
        assert not state['battery']['low'], 'A single low packet must not raise a warning'
        wait(lambda: state['battery']['low'], seconds=8)
        assert state['canArm'], 'Low battery warning must not change teleop policy'
        battery_percentage = .25
        wait(lambda: abs((state['battery']['percentage'] or 0) - .25) < .001)
        assert state['battery']['low'], 'Recovery must also be sustained'
        wait(lambda: not state['battery']['low'], seconds=8)
        battery_enabled = False
        wait(lambda: state['battery']['status'] == 'stale', seconds=12)
        assert state['battery']['voltage'] is None
        assert state['canArm'], 'Missing battery telemetry must not change teleop policy'
        battery_enabled = True
        wait(lambda: state['battery']['status'] == 'live')
        second_battery = node.create_publisher(BatteryState, '/other/battery_state', 1)
        wait(lambda: state['battery']['status'] == 'ambiguous')
        assert state['battery']['percentage'] is None
        node.destroy_publisher(second_battery)
        wait(lambda: state['battery']['status'] == 'live')
        print('PASS: battery discovery, voltage-only, percentage, low warning hysteresis, stale, multiple sources and recovery', flush=True)

        arm(); moving()
        start = time.monotonic(); velocity[:] = [0, 0]
        wait(lambda: stopped_since(start))
        start = time.monotonic(); velocity[:] = [-0.05, 0]
        wait(lambda: any(t >= start and x < 0 for t, x, _ in velocities))
        start = time.monotonic(); velocity[:] = [0, 0.3]
        wait(lambda: any(t >= start and z > 0 for t, _, z in velocities))
        print('PASS: forward, release, reverse, turn', flush=True)

        old_lease = lease; lease = None; start = time.monotonic()
        wait(lambda: not state.get('armed') and stopped_since(start))
        assert '心跳' in state['stopReason']
        send('drive', dict(session=old_lease, sequence=sequence+100, linear=0.05, angular=0, sentAt=time.time()*1000))
        for _ in range(12): pump()
        assert not state['armed']
        print('PASS: dead-man timeout and revoked lease', flush=True)

        arm(); moving(); scan_enabled = False; start = time.monotonic()
        wait(lambda: not state.get('armed') and stopped_since(start))
        assert '雷达' in state['stopReason']
        lease = None; scan_enabled = True
        wait(lambda: state.get('canArm'))
        assert not state['armed'], 'Recovery must not resume motion'
        print('PASS: scan loss stops and recovery stays locked', flush=True)

        arm(); moving(); odom_enabled = False; start = time.monotonic()
        wait(lambda: not state.get('armed') and stopped_since(start))
        assert '里程计' in state['stopReason']
        lease = None; odom_enabled = True
        wait(lambda: state.get('canArm'))

        nearest = 0.12
        wait(lambda: state.get('nearest') is not None and abs(state['nearest']-.12) < .001)
        assert state['canArm'], '12 cm must not trigger the 10 cm lock'
        nearest = 0.08
        wait(lambda: not state.get('canArm'))
        assert '0.10 m' in state['blockReason']
        assert 'error' in call('arm', {'sentAt': time.time()*1000})
        nearest = 1.0
        wait(lambda: state.get('canArm'))
        stamp_offset = 5
        wait(lambda: not state.get('canArm'))
        assert 'error' in call('arm', {'sentAt': time.time()*1000})
        stamp_offset = 0
        print('PASS: odometry loss, near returns, stale timestamps', flush=True)

        arm(); moving()
        competitor = node.create_publisher(Twist, '/cmd_vel', 1)
        start = time.monotonic()
        wait(lambda: not state.get('armed') and stopped_since(start))
        assert '其他程序' in state['stopReason']
        lease = None
        node.destroy_publisher(competitor)
        wait(lambda: state.get('canArm'))
        print('PASS: competing publisher locks output', flush=True)

        arm(); moving()
        lease = None; start = time.monotonic()
        child.stdin.close()
        wait(lambda: child.poll() is not None and stopped_since(start))
        assert child.returncode == 0
        print('PASS: desktop pipe close publishes zero before bridge shutdown', flush=True)
        print('ALL PASS (synthetic domain 187; no physical robot commands)', flush=True)
    finally:
        if child and child.poll() is None:
            child.terminate()
            try: child.wait(timeout=8)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()
        log.close()
        storage.cleanup()


if __name__ == '__main__':
    main()
