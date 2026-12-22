"""Isolated integration checks using actual AMCL and synthetic sensors.

source /opt/ros/humble/setup.bash
ROS_DOMAIN_ID=176 python3 scripts/localization/test_relocalization.py
Never attach hardware to this test domain. This does not certify convergence.
"""
import math
from collections import deque
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time

import psutil
import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped, Twist
from nav_msgs.msg import Odometry
from rclpy.qos import qos_profile_sensor_data
from rclpy.serialization import serialize_message
from sensor_msgs.msg import LaserScan


ROOT = Path(__file__).resolve().parents[2]
if os.environ.get('ROS_DOMAIN_ID') != '176':
    raise SystemExit('Requires isolated ROS_DOMAIN_ID=176 with no robot attached.')
transport = tempfile.NamedTemporaryFile('w', suffix='.xml', delete=False)
transport.write('''<?xml version="1.0" encoding="UTF-8"?>
<profiles xmlns="http://www.eprosima.com">
  <transport_descriptors><transport_descriptor>
    <transport_id>fishos_localization_test</transport_id><type>UDPv4</type>
  </transport_descriptor></transport_descriptors>
  <participant profile_name="fishos_localization_test" is_default_profile="true"><rtps>
    <userTransports><transport_id>fishos_localization_test</transport_id></userTransports>
    <useBuiltinTransports>false</useBuiltinTransports>
  </rtps></participant>
</profiles>''')
transport.close()
os.environ['FASTRTPS_DEFAULT_PROFILES_FILE'] = transport.name
rclpy.init()
node = rclpy.create_node('fishos_relocalization_test')
odom_pub = node.create_publisher(Odometry, '/odom', qos_profile_sensor_data)
scan_pub = node.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
initial_pub = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 1)
seen = {}
node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', lambda m: seen.update(pose=m), 1)
sent_scans = deque(maxlen=100)
display_scans = []


def display_received(msg):
    assert serialize_message(msg) in sent_scans, 'Display relay must preserve original scan timestamp and measurements'
    display_scans.append(msg)


node.create_subscription(LaserScan, '/fishos/scan_display', display_received, qos_profile_sensor_data)
children = []
scan_enabled = True
stale_scan = False
moving = False
position = (0.6, 0.5, 0.4)


def tick():
    stamp = node.get_clock().now().to_msg()
    odom = Odometry()
    odom.header.stamp, odom.header.frame_id, odom.child_frame_id = stamp, 'odom', 'base_footprint'
    # Odometry may start at zero anywhere in the saved map.
    odom.pose.pose.orientation.w = 1.0
    odom.twist.twist.linear.x = 0.1 if moving else 0.0
    odom_pub.publish(odom)
    if scan_enabled:
        scan = LaserScan()
        scan.header.stamp, scan.header.frame_id = stamp, 'laser_frame'
        if stale_scan:
            scan.header.stamp.sec -= 2
        scan.angle_min, scan.angle_max, scan.angle_increment = -math.pi, math.pi, math.pi/180
        scan.range_min, scan.range_max, scan.scan_time = 0.1, 8.0, 0.05
        for i in range(361):
            angle = -math.pi+i*math.pi/180+position[2]
            c, s = math.cos(angle), math.sin(angle)
            distances = []
            if abs(c) > 1e-9:
                distances.append(((1.95 if c > 0 else -1.95)-position[0])/c)
            if abs(s) > 1e-9:
                distances.append(((2.95 if s > 0 else -0.95)-position[1])/s)
            scan.ranges.append(min(distances))
        sent_scans.append(serialize_message(scan))
        scan_pub.publish(scan)
    rclpy.spin_once(node, timeout_sec=0.02)
    time.sleep(0.025)


def wait(condition, seconds=25):
    deadline = time.monotonic()+seconds
    while time.monotonic() < deadline:
        tick()
        if condition():
            return
    raise AssertionError('Timed out; inspect /tmp/fishos-relocalization-test.log')


def start(command, output=subprocess.PIPE):
    process = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT,
                               text=True, start_new_session=True)
    children.append(process)
    return process


def helper(expected, message, timeout='4'):
    process = start(['bash', str(ROOT/'scripts/relocalize.sh'), '--timeout', timeout])
    wait(lambda: process.poll() is not None)
    output = process.communicate()[0]
    print(output.strip(), flush=True)
    assert process.returncode == expected and message in output, (process.returncode, output)


def stop(process):
    if process.poll() is not None:
        return
    descendants = psutil.Process(process.pid).children(recursive=True)
    os.killpg(process.pid, signal.SIGINT)
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=5)
    for child in descendants:
        if child.is_running():
            child.kill()


try:
    with tempfile.TemporaryDirectory(prefix='fishos-relocalization-') as temp:
        directory = Path(temp)
        data = bytearray(0 if x in (0,79) or y in (0,79) else 254 for y in range(80) for x in range(80))
        (directory/'room.pgm').write_bytes(b'P5\n80 80\n255\n'+data)
        (directory/'room.yaml').write_text('image: room.pgm\nresolution: 0.05\norigin: [-2.0, -1.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\nmode: trinary\n')
        with open('/tmp/fishos-relocalization-test.log', 'w') as log:
            localization = start(['bash', str(ROOT/'scripts/start-localization.sh'),
                                  str(directory/'room.yaml'), 'rviz:=false'], log)
        wait(lambda: initial_pub.get_subscription_count() > 0)
        for _ in range(40):
            tick()
        assert 'pose' not in seen, 'AMCL should wait for initialization'
        navigation = rclpy.create_node('planner_server')
        helper(1, '退出导航和建图进程')
        navigation.destroy_node()
        control = node.create_publisher(Twist, '/cmd_vel', 1)
        helper(1, '速度发布者')
        node.destroy_publisher(control)
        for _ in range(30):
            tick()
        moving = True
        helper(1, '未就绪')
        moving = False
        scan_enabled = False
        helper(1, '未就绪')
        scan_enabled = True
        stale_scan = True
        helper(1, '未就绪')
        stale_scan = False
        assert 'pose' not in seen, 'Rejected requests must not initialize AMCL'
        assert not display_scans, 'RViz must not receive scans before map TF exists'
        helper(0, '请求成功不代表定位成功', timeout='15')
        wait(lambda: 'pose' in seen and len(display_scans) >= 5)
        assert not node.get_publishers_info_by_topic('/cmd_vel'), 'Localization must not command motion'
        print('PASS: real AMCL global initialization; navigation, control publisher, movement and missing/stale scan rejected', flush=True)
        # A user can override the global search with an approximate current pose
        # away from map origin, without resetting wheel odometry or marking floor.
        seen.clear()
        pose = PoseWithCovarianceStamped()
        pose.header.frame_id, pose.header.stamp = 'map', node.get_clock().now().to_msg()
        pose.pose.pose.position.x, pose.pose.pose.position.y = position[:2]
        pose.pose.pose.orientation.z = math.sin(position[2]/2)
        pose.pose.pose.orientation.w = math.cos(position[2]/2)
        pose.pose.covariance[0] = pose.pose.covariance[7] = 0.25
        pose.pose.covariance[35] = 0.06854
        initial_pub.publish(pose)
        wait(lambda: 'pose' in seen and seen['pose'].header.stamp.sec >= pose.header.stamp.sec)
        before = len(display_scans)
        wait(lambda: len(display_scans) >= before + 10)
        actual = seen['pose'].pose.pose
        assert math.hypot(actual.position.x-position[0], actual.position.y-position[1]) < 0.35, actual
        print('PASS: manual localization at a non-origin position with zero-based wheel odometry', flush=True)
        print('PASS: display scans wait for map TF, preserve source messages and continue after manual initialization', flush=True)
        stop(localization)
        wait(lambda: not {'amcl', 'map_server', 'odom2tf', 'robot_state_publisher'}
             .intersection(node.get_node_names()))
        seen.clear()
        auto_log = Path('/tmp/fishos-auto-localization-test.log')
        with auto_log.open('w') as log:
            localization = start(['bash', str(ROOT/'scripts/start-localization.sh'),
                                  str(directory/'room.yaml'), 'rviz:=false',
                                  'auto_localize:=true'], log)
        wait(lambda: 'pose' in seen and '请求成功不代表定位成功' in auto_log.read_text(), seconds=45)
        assert localization.poll() is None, 'Successful startup helper must leave localization running'
        assert not node.get_publishers_info_by_topic('/cmd_vel'), 'Automatic initialization must not move robot'
        assert not node.get_publishers_info_by_topic('/fishos/cmd_vel_nav')
        print('PASS: automatic startup initializes real AMCL without initialpose or velocity commands; stack stays running', flush=True)
finally:
    for process in reversed(children):
        stop(process)
    node.destroy_node()
    rclpy.shutdown()
    Path(transport.name).unlink(missing_ok=True)
print('ALL PASS', flush=True)
