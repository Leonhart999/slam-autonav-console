"""ROS integration test with a synthetic room/robot; never use the real robot domain.

source /opt/ros/humble/setup.bash
ROS_DOMAIN_ID=177 python3 scripts/navigation/test_navigation_integration.py
"""
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import psutil

import rclpy
from geometry_msgs.msg import PointStamped, PoseStamped, PoseWithCovarianceStamped, Twist
from nav_msgs.msg import Odometry, Path as NavPath
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
from rclpy.duration import Duration
from std_msgs.msg import Bool
from visualization_msgs.msg import MarkerArray, Marker
from rclpy.qos import QoSProfile, DurabilityPolicy

from common import check_target, get_map
from geometry import contains, validate_polygon

ROOT = Path(__file__).resolve().parents[2]
if os.environ.get('ROS_DOMAIN_ID') != '177':
    raise SystemExit('This test requires isolated ROS_DOMAIN_ID=177; do not connect robot hardware to it.')
# Avoid sharing Fast DDS SHM state with unrelated desktop sessions.
transport_file = tempfile.NamedTemporaryFile('w', suffix='.xml', delete=False)
transport_file.write('''<?xml version="1.0" encoding="UTF-8"?>
<profiles xmlns="http://www.eprosima.com">
  <transport_descriptors><transport_descriptor>
    <transport_id>fishos_test_udp</transport_id><type>UDPv4</type>
  </transport_descriptor></transport_descriptors>
  <participant profile_name="fishos_test" is_default_profile="true"><rtps>
    <userTransports><transport_id>fishos_test_udp</transport_id></userTransports>
    <useBuiltinTransports>false</useBuiltinTransports>
  </rtps></participant>
</profiles>''')
transport_file.close()
os.environ['FASTRTPS_DEFAULT_PROFILES_FILE'] = transport_file.name
rclpy.init()
node = rclpy.create_node('fishos_synthetic_robot')
odom_pub = node.create_publisher(Odometry, '/odom', qos_profile_sensor_data)
scan_pub = node.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
initial_pub = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 1)
point_pub = node.create_publisher(PointStamped, '/clicked_point', 10)
goal_pub = node.create_publisher(PoseStamped, '/fishos/region_goal', 1)
seen = {}
node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', lambda m: seen.update(pose=m), 1)
node.create_subscription(Twist, '/cmd_vel', lambda m: seen.update(velocity=m), 10)
node.create_subscription(Bool, '/fishos/navigation_enabled', lambda m: seen.update(enabled=m.data), 1)
node.create_subscription(NavPath, '/plan', lambda m: seen.update(path=m), 1)
node.create_subscription(MarkerArray, '/fishos/regions', lambda m: seen.update(markers=m),
                         QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
position = [0.0, 0.0, 0.0]
last_tick = time.monotonic()
scan_enabled = True


def tick():
    global last_tick
    now = time.monotonic()
    dt, last_tick = min(now-last_tick, 0.1), now
    command = seen.get('velocity', Twist())
    position[2] += command.angular.z*dt
    position[0] += command.linear.x*math.cos(position[2])*dt
    position[1] += command.linear.x*math.sin(position[2])*dt
    stamp = node.get_clock().now().to_msg()
    odom = Odometry()
    odom.header.stamp, odom.header.frame_id, odom.child_frame_id = stamp, 'odom', 'base_footprint'
    odom.pose.pose.position.x, odom.pose.pose.position.y = position[:2]
    odom.pose.pose.orientation.z = math.sin(position[2]/2)
    odom.pose.pose.orientation.w = math.cos(position[2]/2)
    odom.twist.twist = command
    odom_pub.publish(odom)
    if scan_enabled:
        scan = LaserScan()
        scan.header.stamp, scan.header.frame_id = stamp, 'laser_frame'
        scan.angle_min, scan.angle_max, scan.angle_increment = -math.pi, math.pi, math.pi/180
        scan.range_min, scan.range_max, scan.scan_time = 0.1, 8.0, 0.05
        for i in range(361):
            a = -math.pi+i*math.pi/180+position[2]
            c, s = math.cos(a), math.sin(a)
            distances = []
            if abs(c) > 1e-9:
                distances.append(((1.95 if c > 0 else -1.95)-position[0])/c)
            if abs(s) > 1e-9:
                distances.append(((2.95 if s > 0 else -0.95)-position[1])/s)
            scan.ranges.append(min(distances))
        scan_pub.publish(scan)
    rclpy.spin_once(node, timeout_sec=0.02)
    time.sleep(0.025)


def wait(condition, seconds=25):
    deadline = time.monotonic()+seconds
    while time.monotonic() < deadline:
        tick()
        if condition():
            return
    raise AssertionError('Timed out; inspect /tmp/fishos-navigation-*.log')


children = []
logs = []


def start(command, log=None):
    output = subprocess.PIPE
    if log:
        output = open('/tmp/fishos-navigation-'+log+'.log', 'w')
        logs.append(output)
    process = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT,
                               text=True, start_new_session=True)
    children.append(process)
    return process


def result(process, expected=0, seconds=30):
    try:
        wait(lambda: process.poll() is not None, seconds)
    except AssertionError:
        os.killpg(process.pid,signal.SIGINT)
        print(process.communicate(timeout=10)[0],flush=True)
        raise
    output = process.communicate()[0]
    print(output.strip(), flush=True)
    assert process.returncode == expected, (process.returncode, output)
    return output


try:
    # Polygon rejection covers concavity, bow ties, repeated and collinear vertices.
    validate_polygon([[0,0],[2,0],[2,2],[1,1],[0,2]])
    assert contains([[0,0],[2,0],[2,2],[1,1],[0,2]], 1, 0.5)
    for invalid in ([[0,0],[1,1],[0,1],[1,0]], [[0,0],[1,0],[2,0]], [[0,0],[1,0],[0,1],[0,0]]):
        try:
            validate_polygon(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid polygon accepted')
    with tempfile.TemporaryDirectory(prefix='fishos-nav-test-') as temp:
        directory = Path(temp)
        pixels = bytearray(0 if x in (0,79) or y in (0,79) else 254 for y in range(80) for x in range(80))
        (directory/'room.pgm').write_bytes(b'P5\n80 80\n255\n'+pixels)
        (directory/'room.yaml').write_text('image: room.pgm\nresolution: 0.05\norigin: [-2.0, -1.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\nmode: trinary\n')
        start(['bash',str(ROOT/'scripts/start-localization.sh'),str(directory/'room.yaml'),'rviz:=false'], 'localization')
        wait(lambda: initial_pub.get_subscription_count() > 0)
        for _ in range(60): tick()
        pose = PoseWithCovarianceStamped()
        pose.header.frame_id, pose.header.stamp = 'map', node.get_clock().now().to_msg()
        pose.pose.pose.orientation.w = 1.0
        pose.pose.covariance[0] = pose.pose.covariance[7] = 0.02
        pose.pose.covariance[35] = 0.02
        initial_pub.publish(pose)
        wait(lambda: 'pose' in seen)
        start(['bash',str(ROOT/'scripts/start-navigation.sh'),'rviz:=false'], 'stack')
        wait(lambda: 'enabled' in seen)
        database = directory/'regions.json'
        def cli(*args):
            return start(['bash',str(ROOT/'scripts/regions.sh'),'--file',str(database),*args])
        draw = cli('draw','工作区','--vertices','4')
        wait(lambda: point_pub.get_subscription_count() > 0)
        for _ in range(15): tick()
        for x,y in [(0.2,-0.4),(1.3,-0.4),(1.3,0.5),(0.2,0.5)]:
            msg = PointStamped()
            msg.header.frame_id = 'map'
            msg.point.x, msg.point.y = float(x), float(y)
            point_pub.publish(msg)
            for _ in range(10): tick()
        result(draw)
        def target(x, y, expected=0, heading=0.0):
            process = cli('target','工作区')
            wait(lambda: goal_pub.get_subscription_count() > 0)
            for _ in range(15): tick()
            msg = PoseStamped()
            msg.header.frame_id = 'map'
            msg.pose.position.x, msg.pose.position.y = float(x),float(y)
            msg.pose.orientation.z = math.sin(heading/2)
            msg.pose.orientation.w = math.cos(heading/2)
            goal_pub.publish(msg)
            result(process,expected)
            # Allow discovery to remove the exited subscriber before the next capture.
            for _ in range(15): tick()
        target(-0.5,0,expected=1)
        target(1.90,0,expected=1)
        target(0.5,0,heading=0.4)
        result(cli('list'))
        show = cli('show')
        wait(lambda: 'markers' in seen and any(m.type == Marker.ARROW for m in seen['markers'].markers))
        outline = next(m for m in seen['markers'].markers if m.type == Marker.LINE_STRIP)
        assert len(outline.points) == 5 and outline.points[0] == outline.points[-1]
        nav = cli('go','工作区','--timeout','45')
        result(nav,seconds=55)
        assert math.hypot(position[0]-0.5,position[1]) < 0.22,position
        assert abs(position[2]-0.4) < 0.3, position
        assert len(seen['path'].poses) > 0
        wait(lambda: not seen['enabled'] and abs(seen['velocity'].linear.x) < 1e-6)
        print('PASS: draw, target validation, planning and actual simulated arrival',flush=True)
        target(1.1,0)
        nav = cli('go','工作区')
        wait(lambda: seen.get('enabled') and seen.get('velocity',Twist()).linear.x > 0)
        result(cli('cancel'))
        result(nav,expected=1)
        for _ in range(15): tick()
        wait(lambda: not seen['enabled'] and seen['velocity'].linear.x == 0)
        print('PASS: explicit cancel stops output',flush=True)
        nav = cli('go','工作区')
        wait(lambda: seen.get('enabled') and seen.get('velocity',Twist()).linear.x > 0)
        nav.kill()
        result(nav,expected=-9)
        wait(lambda: not seen['enabled'] and seen['velocity'].linear.x == 0)
        print('PASS: killed navigation client loses heartbeat and stops output',flush=True)
        nav = cli('go','工作区')
        wait(lambda: seen.get('enabled') and seen.get('velocity',Twist()).linear.x > 0)
        scan_enabled = False
        result(nav,expected=1)
        wait(lambda: not seen['enabled'] and seen['velocity'].linear.x == 0)
        scan_enabled = True
        for _ in range(20): tick()
        assert not seen['enabled'], 'A recovered scan must not resume motion automatically'
        print('PASS: scan loss latches zero velocity, no automatic restart',flush=True)
        data = json.loads(database.read_text())
        data['map_sha256'] = 'wrong'
        database.write_text(json.dumps(data))
        result(cli('go','工作区'),expected=1)
        print('PASS: wrong-map navigation rejected',flush=True)
finally:
    for process in reversed(children):
        if process.poll() is None:
            descendants = psutil.Process(process.pid).children(recursive=True)
            os.killpg(process.pid,signal.SIGINT)
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid,signal.SIGTERM)
                process.wait(timeout=5)
            for child in descendants:
                if child.is_running():
                    child.kill()
    for stream in logs:
        stream.close()
    node.destroy_node()
    rclpy.shutdown()
    Path(transport_file.name).unlink(missing_ok=True)
print('ALL PASS',flush=True)
