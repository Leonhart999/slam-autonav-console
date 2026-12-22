"""Real AMCL/Nav2 and desktop bridge; localhost synthetic robot only."""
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
    raise SystemExit('Requires isolated localhost ROS domain 187')

import rclpy
from geometry_msgs.msg import Twist, PoseWithCovarianceStamped
from nav_msgs.msg import Odometry, OccupancyGrid, Path as NavPath
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
from fanmao_navigation.region_store import load_document, save_document
from fanmao_bringup.process_recovery import service_environment


def main():
    rclpy.init()
    node = rclpy.create_node('fanmao_navigation_test_robot')
    odom_pub = node.create_publisher(Odometry, '/odom', qos_profile_sensor_data)
    scan_pub = node.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
    seen = {'velocity': Twist(), 'moved': False, 'initials': 0, 'plans': 0}
    node.create_subscription(NavPath, '/plan', lambda msg: seen.update(plans=seen['plans']+1), 10)
    node.create_subscription(PoseWithCovarianceStamped, '/initialpose', lambda msg: seen.update(initials=seen['initials']+1), 1)
    node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', lambda msg: seen.update(amcl=msg), 1)
    node.create_subscription(OccupancyGrid, '/global_costmap/costmap', lambda msg: seen.update(costmap=msg), qos_profile_sensor_data)
    def velocity(msg):
        seen['velocity'] = msg
        seen['moved'] |= abs(msg.linear.x) > 0 or abs(msg.angular.z) > 0
    node.create_subscription(Twist, '/cmd_vel', velocity, 10)
    inbox, replies, state = queue.Queue(), {}, {}
    events, event_keys = [], set()
    position = [0., 0., 0.]
    req, last_tick, last_heartbeat = 0, time.monotonic(), 0.
    sensors, heartbeat, frozen = True, True, False
    obstacle = corridor = False
    disk = None
    child = orphan = None
    with tempfile.TemporaryDirectory(prefix='fanmao-navigation-') as temp:
        directory = Path(temp)
        pixels = bytes(0 if x in (0,79) or y in (0,79) else 254 for y in range(80) for x in range(80))
        (directory/'map.pgm').write_bytes(b'P5\n80 80\n255\n'+pixels)
        path = directory/'map.yaml'
        path.write_text('image: map.pgm\nresolution: 0.05\norigin: [-2.0, -1.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\nmode: trinary\n')
        doc = load_document(path)
        doc['regions'] = [dict(id='room', name='工作区', polygon=[[.1,-.4],[1.3,-.4],[1.3,.5],[.1,.5]], target=dict(x=.5,y=0.,yaw=0.))]
        doc = save_document(doc)
        history = directory/'history.json'
        with open(directory/'bridge.log', 'w+') as log:
            def pump():
                nonlocal state, last_tick, last_heartbeat
                now = time.monotonic()
                dt, last_tick = min(now-last_tick, .1), now
                command = seen['velocity'] if not frozen else Twist()
                position[2] += command.angular.z*dt
                position[0] += command.linear.x*math.cos(position[2])*dt
                position[1] += command.linear.x*math.sin(position[2])*dt
                if corridor and -1.0 <= position[0] <= 1.5:
                    # Full padded square, including corners during a turn.
                    half_width = .12*(abs(math.cos(position[2]))+abs(math.sin(position[2])))
                    assert abs(position[1])+half_width < .19, position
                if disk:
                    dx, dy = disk[0]-position[0], disk[1]-position[1]
                    bx = dx*math.cos(position[2])+dy*math.sin(position[2])
                    by = -dx*math.sin(position[2])+dy*math.cos(position[2])
                    assert math.hypot(max(0.,abs(bx)-.12),max(0.,abs(by)-.12)) > disk[2], position
                stamp = node.get_clock().now().to_msg()
                if sensors:
                    odom = Odometry()
                    odom.header.stamp, odom.header.frame_id, odom.child_frame_id = stamp, 'odom', 'base_footprint'
                    odom.pose.pose.position.x, odom.pose.pose.position.y = position[:2]
                    odom.pose.pose.orientation.z, odom.pose.pose.orientation.w = math.sin(position[2]/2), math.cos(position[2]/2)
                    odom.twist.twist = command
                    scan = LaserScan()
                    scan.header.stamp, scan.header.frame_id = stamp, 'laser_frame'
                    # Dense synthetic rays represent a continuous sealed wall,
                    # rather than holes between distant 1-degree samples.
                    scan.angle_min, scan.angle_max, scan.angle_increment = -math.pi, math.pi, math.pi/720
                    scan.range_min, scan.range_max, scan.scan_time = .1, 8., .05
                    for i in range(1441):
                        angle = scan.angle_min+i*scan.angle_increment+position[2]
                        c, s = math.cos(angle), math.sin(angle)
                        ds = []
                        if abs(c) > 1e-9: ds.append(((1.95 if c > 0 else -1.95)-position[0])/c)
                        if abs(s) > 1e-9: ds.append(((2.95 if s > 0 else -.95)-position[1])/s)
                        if obstacle and abs(c) > 1e-9:
                            distance = (.3-position[0])/c
                            if distance > 0 and -.95 <= position[1]+distance*s <= 2.95:
                                ds.append(distance)
                        if corridor and abs(s) > 1e-9:
                            for wall_y in (-.19, .19):
                                distance = (wall_y-position[1])/s
                                if distance > 0 and -1. <= position[0]+distance*c <= 1.5:
                                    ds.append(distance)
                        if disk:
                            dx, dy = disk[0]-position[0], disk[1]-position[1]
                            projection = dx*c+dy*s
                            # Millimetre-scale measurement noise changes costs
                            # on both sides of an otherwise stationary obstacle.
                            measured_radius = disk[2]+.003*math.sin(now*4)
                            discriminant = projection**2-(dx**2+dy**2-measured_radius**2)
                            if discriminant >= 0 and projection > math.sqrt(discriminant):
                                ds.append(projection-math.sqrt(discriminant))
                        scan.ranges.append(min(ds))
                    # Deliver scan before its odometry TF, matching Wi-Fi races.
                    scan_pub.publish(scan)
                    odom_pub.publish(odom)
                if heartbeat and now-last_heartbeat > .2 and child and child.stdin and not child.stdin.closed:
                    child.stdin.write(json.dumps(dict(method='navigation.heartbeat',params=dict(sentAt=time.time()*1000)))+'\n')
                    child.stdin.flush(); last_heartbeat = now
                rclpy.spin_once(node, timeout_sec=.02)
                while not inbox.empty():
                    msg = inbox.get_nowait()
                    if msg.get('type') == 'state':
                        state = msg['state']
                        for event in state.get('logs', []):
                            key = (event.get('time'), event.get('message'))
                            if key not in event_keys:
                                event_keys.add(key)
                                events.append(f'{key[0]} {key[1]}')
                    if msg.get('type') == 'reply': replies[msg['id']] = msg
                time.sleep(.02)

            def wait(condition, seconds=20):
                end = time.monotonic()+seconds
                while time.monotonic() < end:
                    pump()
                    if condition(): return
                log.seek(0)
                snapshot = dict(state)
                snapshot.pop('scanView', None)
                if 'navigation' in snapshot:
                    snapshot['navigation'] = {k:v for k,v in snapshot['navigation'].items() if k not in ('scanPoints','path','history')}
                # Keep startup events: the live state only retains a short log
                # tail, which otherwise hides lifecycle/map-server failures.
                event_log = '\n'.join(events)
                raise AssertionError(f'Timed out: {snapshot}\nAMCL: {seen.get("amcl")}\nBridge events:\n{event_log}\nProcess stderr:\n{log.read()[-4000:]}')

            def call(method, params=None):
                nonlocal req
                req += 1
                child.stdin.write(json.dumps(dict(id=req,method=method,params=params or {}))+'\n')
                child.stdin.flush()
                wait(lambda: req in replies)
                return replies.pop(req)

            def success(method, params=None):
                reply = call(method, params)
                assert 'error' not in reply, reply
                if method == 'navigation.goal':
                    wait(lambda: state['navigation']['task'] and state['navigation']['task']['id'] == reply['result'])
                return reply['result']

            def goal(**extra):
                return dict(path=str(path),mapRevision=doc['mapRevision'],revision=doc['revision'],timeout=45,sentAt=time.time()*1000,**extra)

            def stopped(seconds=20):
                wait(lambda: not state['navigation']['task'] or state['navigation']['task']['status'] in ('succeeded','cancelled','failed','timed_out','interrupted'), seconds)
                wait(lambda: seen['velocity'].linear.x == 0 and seen['velocity'].angular.z == 0)
                task = state['navigation']['task']
                if task and task['status'] == 'succeeded':
                    target = task['target']
                    # Goal tolerance is in the estimated map frame, not a
                    # guarantee of ground-truth accuracy from real AMCL.
                    # Independently retain a bounded physical sanity check.
                    pose = state['navigation']['pose']
                    assert math.hypot(pose['x']-target['x'],pose['y']-target['y']) < .04, (pose, target)
                    assert math.hypot(position[0]-target['x'],position[1]-target['y']) < .08, (position, target)
                    assert abs(math.atan2(math.sin(position[2]-target['yaw']),math.cos(position[2]-target['yaw']))) < .12, (position, target)
                    assert task['distance'] is not None and task['distance'] < .04, task

            def ready():
                # Published readiness is a snapshot; a scan/TF race may still
                # reject confirmation, especially just after deliberate loss.
                deadline = time.monotonic()+20
                while not state['navigation']['confirmed']:
                    wait(lambda: state['navigation']['canConfirm'])
                    reply = call('navigation.confirm')
                    if 'error' not in reply: break
                    assert reply['error'] == '等待地图坐标变换与激光叠加就绪', reply
                    assert time.monotonic() < deadline, reply
                wait(lambda: state['navigation']['canNavigate'])

            try:
                child = subprocess.Popen(['/usr/bin/python3','-u','-m', 'fanmao_device.bridge','--workspace','/tmp/synthetic','--observe-services'],
                                         env={**isolated_runtime_environment(temp),'FANMAO_TASKS_FILE':str(history),'FANMAO_MAPS_DIR':temp},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,text=True)
                def reader():
                    for line in child.stdout:
                        try: inbox.put(json.loads(line))
                        except ValueError: pass
                threading.Thread(target=reader, daemon=True).start()
                wait(lambda: state.get('bridge') == 'ready')
                success('connect')
                wait(lambda: state.get('canArm'))
                root = Path(__file__).resolve().parents[2]
                # Emulate a surviving AMCL from a crashed desktop in the test
                # domain only. No process in the physical robot domain is touched.
                orphan = subprocess.Popen(['/opt/ros/humble/lib/nav2_amcl/amcl', '--ros-args', '-r', '__node:=amcl',
                                           '--params-file', str(root/'config/fishbot-localization.yaml')],
                                          env={**service_environment(root, 'localization'), 'FANMAO_ROS_OWNER': '900000001:1'},
                                          stdout=log, stderr=log)
                wait(lambda: ('amcl', '/') in node.get_node_names_and_namespaces())
                success('navigation.start', dict(path=str(path),mapRevision=doc['mapRevision'], autoLocalize=True))
                wait(lambda: orphan.poll() is not None)
                wait(lambda: state['navigation']['status'] == 'localizing', 65)
                assert not seen['moved']
                print('PASS: abandoned AMCL automatically stopped before fresh localization; no motion', flush=True)
                wait(lambda: state['navigation']['autoStatus'] in ('searching', 'review'), 35)
                wait(lambda: 'amcl' in seen)
                assert seen['initials'] == 0, 'Automatic initialization must not invent an initial pose'
                assert not state['navigation']['confirmed'] and not state['navigation']['canNavigate']
                assert not seen['moved']
                print('PASS: automatic global localization initializes real AMCL without manual pose or velocity', flush=True)
                assert node.count_publishers('/cmd_vel') == 0
                assert 'error' in call('navigation.goal',goal(regionName='工作区'))
                assert 'error' in call('arm',dict(sentAt=time.time()*1000))
                assert 'error' in call('mapping.start')
                success('navigation.initial-pose',dict(pose=dict(x=0.,y=0.,yaw=0.)))
                wait(lambda: state['navigation']['canConfirm'])
                assert not seen['moved']
                success('navigation.confirm')
                wait(lambda: state['navigation']['canNavigate'],70)
                print('PASS: localization + map/laser overlay, explicit confirmation, teleop/SLAM interlocks; no motion before goal',flush=True)
                obstacle = True
                settle = time.monotonic()+2
                wait(lambda: time.monotonic() >= settle, 5)
                def wall_marked():
                    grid = seen.get('costmap')
                    if not grid: return False
                    col = math.floor((.3-grid.info.origin.position.x)/grid.info.resolution)
                    row = math.floor((0.-grid.info.origin.position.y)/grid.info.resolution)
                    return grid.data[row*grid.info.width+col] >= 99
                wait(wall_marked)
                success('navigation.goal',goal(regionName='工作区'))
                wait(lambda: '停车等待' in state['navigation']['task']['message'])
                assert seen['velocity'].linear.x == 0 and seen['velocity'].angular.z == 0
                stopped()
                blocked = state['navigation']['task']
                assert blocked['status'] == 'failed' and blocked['recoveries'] == 3, blocked
                assert blocked['elapsed'] >= 8 and '无法规划' in blocked['message'], blocked
                assert blocked['distance'] is None, blocked
                assert math.hypot(*position[:2]) < .01, dict(task=blocked, position=position)
                print('PASS: persistent dynamic wall waits/replans exactly 3 times, fails with reason and stays stopped', flush=True)
                ready()
                success('navigation.goal',goal(regionName='工作区'))
                assert 'error' in call('navigation.goal',goal(regionName='工作区'))
                wait(lambda: '停车等待' in state['navigation']['task']['message'])
                assert seen['velocity'].linear.x == 0 and seen['velocity'].angular.z == 0
                obstacle = False
                wait(lambda: state['navigation']['task']['status'] in ('succeeded','failed','timed_out'),55)
                assert state['navigation']['task']['status'] == 'succeeded', state['navigation']['task']
                assert state['navigation']['task']['recoveries'] >= 1
                stopped()
                assert math.hypot(position[0]-.5,position[1]) < .05, position
                assert seen['moved'] and state['navigation']['path']
                print('PASS: temporary dynamic wall removed during wait, real Nav2 replans and reaches region target',flush=True)
                corridor = True
                settle = time.monotonic()+2
                wait(lambda: time.monotonic() >= settle, 5)
                ready()
                # Traverse the passage fully, then align at its open exit.
                # Stopping inside newly added walls couples parking accuracy
                # to AMCL bias from scans contradicting the saved room map.
                params = goal(target=dict(x=1.7,y=0.,yaw=0.)); params['timeout'] = 90
                success('navigation.goal',params)
                stopped(95)
                assert state['navigation']['task']['status'] == 'succeeded', state['navigation']['task']
                assert abs(position[0]-1.7) < .05 and abs(position[1]) < .05, position
                # The narrow walls are dynamic additions to an open-room map.
                # Remove them before the separate 180-degree path-alignment
                # case so most AMCL beams do not contradict the static map.
                corridor = False
                settle = time.monotonic()+3
                wait(lambda: time.monotonic() >= settle, 5)
                ready()
                params = goal(target=dict(x=.5,y=0.,yaw=0.)); params['timeout'] = 90
                success('navigation.goal',params)
                stopped(95)
                assert state['navigation']['task']['status'] == 'succeeded', state['navigation']['task']
                settle = time.monotonic()+2
                wait(lambda: time.monotonic() >= settle, 5)
                print('PASS: measured 20 cm square traverses 38 cm passage without padded-footprint collision, then follows a path behind it in open space',flush=True)
                # Do heading changes in open space, not while introducing
                # walls across an already rotated chassis.
                for heading in (.4, 0.):
                    ready()
                    success('navigation.goal',goal(target=dict(x=.5,y=0.,yaw=heading)))
                    stopped(60)
                print('PASS: repeated arrival at the same requested XY with different heading meets tightened position and yaw checks; final error is measured',flush=True)
                ready()
                plans_before = seen['plans']
                params = goal(target=dict(x=1.55,y=0.,yaw=0.)); params['timeout'] = 90
                success('navigation.goal',params)
                wait(lambda: position[0] > .62, 35)
                # Block the already accepted straight path, while both detours
                # remain available. This must replan rather than freeze a route.
                disk = (1.05, 0., .08)
                stopped(95)
                assert state['navigation']['task']['status'] == 'succeeded', dict(task=state['navigation']['task'], position=position)
                route_plans = seen['plans']-plans_before
                assert 2 <= route_plans <= 4, dict(plans=route_plans, task=state['navigation']['task'])
                print(f'PASS: obstacle added to active route triggers replan; noisy stationary obstacle detour completes with {route_plans} plans, no continuous route switching',flush=True)
                disk = None
                settle = time.monotonic()+2
                wait(lambda: time.monotonic() >= settle, 5)
                ready()
                params = goal(target=dict(x=.5,y=0.,yaw=0.)); params['timeout'] = 90
                success('navigation.goal',params)
                stopped(95)
                assert state['navigation']['task']['status'] == 'succeeded', dict(task=state['navigation']['task'], position=position)
                print('PASS: real Nav2 detours around a persistent finite obstacle, full padded square never touches it',flush=True)
                ready()
                success('navigation.goal',goal(target=dict(x=1.1,y=0.,yaw=0.)))
                wait(lambda: state['navigation']['task']['status'] == 'running')
                success('navigation.cancel'); stopped()
                assert state['navigation']['task']['status'] == 'cancelled'
                print('PASS: temporary target and explicit cancel stop output',flush=True)
                ready()
                success('navigation.goal',goal(target=dict(x=1.1,y=0.,yaw=0.)))
                wait(lambda: state['navigation']['task']['status'] == 'running')
                heartbeat = False
                stopped()
                assert state['navigation']['task']['status'] == 'failed'
                heartbeat = True
                ready()
                success('navigation.goal',goal(target=dict(x=1.1,y=0.,yaw=0.)))
                wait(lambda: state['navigation']['task']['status'] == 'running')
                sensors = False
                stopped()
                assert state['navigation']['task']['status'] == 'failed'
                sensors = True
                wait(lambda: state['scan']['fresh'])
                assert not state['navigation']['confirmed'] and not state['navigation']['canNavigate']
                print('PASS: desktop heartbeat loss and sensor loss stop action; no auto-resume',flush=True)
                ready()
                success('navigation.goal',goal(target=dict(x=1.95,y=0.,yaw=0.)))
                stopped()
                wait(lambda: state['navigation']['task']['status'] == 'failed')
                assert any(word in state['navigation']['task']['message'] for word in ('边缘','障碍')), state['navigation']['task']
                frozen = True
                params = goal(target=dict(x=1.1,y=0.,yaw=0.)); params['timeout'] = 10
                success('navigation.goal',params)
                wait(lambda: state['navigation']['task']['status'] == 'timed_out',20)
                stopped(); frozen = False
                print('PASS: clearance rejection and task timeout lock output',flush=True)
                ready()
                original_yaml = path.read_text()
                path.write_text(original_yaml+'# changed\n')
                success('navigation.goal',goal(regionName='工作区'))
                wait(lambda: state['navigation']['task']['status'] == 'failed')
                assert '变化' in state['navigation']['task']['message']
                wait(lambda: history.exists() and len(json.loads(history.read_text())) >= 7)
                assert any(t['status'] == 'succeeded' for t in json.loads(history.read_text()))
                success('navigation.stop')
                wait(lambda: state['navigation']['status'] == 'idle',20)
                assert state['connected'] and state['services'] == {'agent':'external','lidar':'external'}
                wait(lambda: node.count_publishers('/cmd_vel') == 0)
                print('PASS: stale map rejection, persistent history and owned-session cleanup',flush=True)
                # Restart a fresh session, then close the desktop pipe while moving.
                path.write_text(original_yaml)
                wait(lambda: not state['mapping']['startBlockReason'],35)
                success('navigation.start',dict(path=str(path),mapRevision=doc['mapRevision']))
                wait(lambda: state['navigation']['status'] == 'localizing',65)
                success('navigation.initial-pose',dict(pose=dict(zip(('x','y','yaw'),position))))
                wait(lambda: state['navigation']['canConfirm'])
                success('navigation.confirm')
                wait(lambda: state['navigation']['canNavigate'],70)
                success('navigation.goal',goal(target=dict(x=1.1,y=0.,yaw=0.)))
                wait(lambda: state['navigation']['task']['status'] == 'running' and seen['velocity'].linear.x > 0)
                child.stdin.close()
                wait(lambda: child.poll() is not None)
                assert child.returncode == 0
                wait(lambda: seen['velocity'].linear.x == 0 and seen['velocity'].angular.z == 0 and node.count_publishers('/cmd_vel') == 0)
                assert json.loads(history.read_text())[0]['status'] == 'interrupted'
                print('ALL PASS: session restart and desktop pipe close while moving stop velocity; physical robot domain untouched',flush=True)
            except Exception:
                # Preserve startup/planner messages that have scrolled out of
                # the UI log before the temporary workspace is removed.
                Path('/tmp/fanmao-navigation-last-events.log').write_text('\n'.join(events))
                grid = seen.get('costmap')
                if grid:
                    Path('/tmp/fanmao-navigation-last-grid.json').write_text(json.dumps(dict(
                        resolution=grid.info.resolution, origin=[grid.info.origin.position.x, grid.info.origin.position.y],
                        width=grid.info.width, height=grid.info.height, data=list(grid.data), position=position,
                        pose=state['navigation']['pose'])))
                raise
            finally:
                if orphan and orphan.poll() is None:
                    orphan.terminate()
                    try: orphan.wait(timeout=5)
                    except subprocess.TimeoutExpired: orphan.kill(); orphan.wait()
                if child and child.poll() is None:
                    child.terminate()
                    try: child.wait(timeout=10)
                    except subprocess.TimeoutExpired: child.kill(); child.wait()
                node.destroy_node(); rclpy.shutdown()


if __name__ == '__main__': main()
