"""Local JSON-lines bridge: stdin commands, stdout events, ROS logs on stderr.

Connecting is read-only with respect to /cmd_vel. Explicit arm creates a manual
publisher; navigation uses the owned Nav2 velocity guard. The Python loop,
not the renderer, owns the command watchdog.
"""
import argparse
from collections import deque
import json
import math
import os
from pathlib import Path
import queue
import re
import signal
import socket
import subprocess
import sys
import threading
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan
try:
    from fishbot_interfaces.srv import FishBotConfig
except ImportError:
    FishBotConfig = None

from fanmao_navigation.policy import MAX_ANGULAR, MAX_LINEAR, MIN_CLEARANCE, SENSOR_TIMEOUT, TeleopPolicy
from fanmao_navigation.mapping import Mapping
from fanmao_navigation.navigation import Navigation
from fanmao_inspection.photos import PhotoActions
from fanmao_device.network_info import agent_lan_ip, lidar_peer, discover_camera, discover_robot, RobotAddress
from fanmao_navigation.scan_filter import load_self_mask, scan_distances, scan_view
from fanmao_device.battery import BatteryMonitor
from fanmao_device.fault_store import FaultStore
from fanmao_bringup.process_recovery import service_environment

from fanmao_bringup.paths import runtime_root
ROOT = runtime_root()
CHASSIS_PARAMETER_RANGES = {
    'pid_kp': (0.0, 5.0), 'pid_ki': (0.0, 5.0), 'pid_kd': (0.0, 5.0),
    'pid_outlimit': (1.0, 100.0), 'wheel_distance': (120.0, 250.0),
    'wheel_diameter': (40.0, 100.0), 'reducate_ration': (1.0, 100.0),
    'pulse_ration': (1.0, 2048.0),
}


class Bridge(Node):
    def __init__(self, workspace, manage_services=True):
        super().__init__(f'fishos_desktop_{os.getpid()}')
        self.workspace = workspace
        self.manage_services = manage_services
        self.connected = False
        self.connected_at = 0.0
        self.policy = TeleopPolicy()
        self.publisher = None
        self.release_at = 0.0
        self.children = {}
        self.sources = {'agent': 'stopped', 'lidar': 'stopped'}
        self.logs = deque(maxlen=12)
        self.log_lock = threading.Lock()
        self.commands = queue.Queue(maxsize=128)
        self.outbox = queue.Queue(maxsize=128)
        self.shutdown_requested = threading.Event()
        self.overflow = threading.Event()
        self.sensors = {}
        self.samples = {'odom': deque(maxlen=30), 'scan': deque(maxlen=30)}
        self.pose = None
        self.nearest = None
        self.raw_nearest = None
        self.masked_points = 0
        self.scan_view = None
        self.self_mask = None
        try:
            self.self_mask = load_self_mask(ROOT/'config/lidar-self-mask.json')
        except (OSError, ValueError) as exc:
            self.log(f'摄像头自身回波过滤未启用：{exc}')
        self.create_subscription(Odometry, '/odom', self.on_odom, qos_profile_sensor_data)
        self.create_subscription(LaserScan, '/scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.02, self.tick)
        self.create_timer(0.2, self.state)
        self.config = self.read_config()
        self.local_address = ('', '')
        self.lidar_peer_ip = ''
        self.address_discovery = dict(running=False, message='', cameraIp='')
        self.robot_address = RobotAddress()
        self.robot_discovery = ('', '')
        self.robot_discovery_stop = threading.Event()
        self.robot_discovery_thread = None
        self.mapping = Mapping(self, ROOT)
        self.inspection = PhotoActions()
        if self.inspection.upload_error:
            self.log(self.inspection.upload_error)
        self.navigation = Navigation(self, ROOT)
        self.battery = BatteryMonitor(self, os.environ.get('FISHBOT_BATTERY_TOPIC', ''))
        self.config_service = self.create_client(FishBotConfig, '/fishbot_config') if FishBotConfig else None
        self.parameter_futures = {}
        self.fault_store = FaultStore()
        self.fault_timeline = deque(maxlen=30)
        self.fault_sample_at = 0.0
        self.recorded_fault_ids = {item.get('id') for item in self.fault_store.items}
        threading.Thread(target=self.write_output, daemon=True).start()
        threading.Thread(target=self.read_input, daemon=True).start()
        threading.Thread(target=self.observe_network, daemon=True).start()

    def observe_network(self):
        while not self.shutdown_requested.is_set():
            self.lidar_peer_ip = lidar_peer(port=int(os.environ.get('FISHBOT_LIDAR_PORT', '8889')))
            robot_ip, _ = self.discovered_robot()
            target = robot_ip or self.config['robotIp']
            self.local_address = target, agent_lan_ip(target)
            self.shutdown_requested.wait(2)

    def discovered_robot(self):
        robot_ip, message = self.robot_address.result()
        return (robot_ip, message) if message else self.robot_discovery

    def discover_addresses(self):
        if os.environ.get('FANMAO_FLEET_ID'):
            self.log('车队使用登记的设备身份，不进行广播发现')
            return
        if self.address_discovery['running']: return
        self.address_discovery = dict(running=True, message='正在发现设备 IP，约需 8 秒', cameraIp='')
        agent = self.children.get('agent')
        if agent is not None and agent.poll() is None:
            self.robot_discovery = ('', '正在等待底盘连接 Agent，连接后自动识别小车 IP')
        else:
            self.stop_robot_discovery()
            self.robot_address = RobotAddress()
            self.robot_discovery_stop = threading.Event()
            self.robot_discovery = ('', '正在监听底盘发现报文…')
            def find_robot():
                try:
                    self.robot_discovery = discover_robot(self.robot_discovery_stop, port=self.config['agentPort'])
                except Exception:
                    self.robot_discovery = ('', '底盘地址发现失败，请重试')
            self.robot_discovery_thread = threading.Thread(target=find_robot, daemon=True)
            self.robot_discovery_thread.start()
        robot_thread = self.robot_discovery_thread
        def discover():
            try:
                ip, message = discover_camera(self.shutdown_requested)
            except Exception:
                ip, message = '', '摄像头地址发现失败，请重试或配置 IP'
            if robot_thread is not None: robot_thread.join()
            self.address_discovery = dict(running=False, message=message, cameraIp=ip)
            self.log(message)
        threading.Thread(target=discover, daemon=True).start()

    def stop_robot_discovery(self):
        self.robot_discovery_stop.set()
        if self.robot_discovery_thread is not None:
            # recv timeout is 100 ms; release UDP before starting the real Agent.
            self.robot_discovery_thread.join(timeout=.5)
            if self.robot_discovery_thread.is_alive():
                raise RuntimeError('底盘地址发现尚未结束，请稍后连接')
            self.robot_discovery_thread = None

    def read_config(self):
        return dict(workspace=str(self.workspace), robotIp=os.environ.get('FISHBOT_ROBOT_IP', ''),
                    lidarIp=os.environ.get('FISHBOT_LIDAR_IP', '').strip(),
                    cameraIp=os.environ.get('FISHBOT_CAMERA_IP', '').strip(),
                    agentPort=int(os.environ.get('FISHBOT_AGENT_PORT', '8888')),
                    domainId=int(os.environ.get('ROS_DOMAIN_ID', '0')))

    def emit(self, value):
        # A blocked desktop pipe must never block the control/watchdog loop.
        try:
            self.outbox.put_nowait(value)
        except queue.Full:
            self.overflow.set()

    def write_output(self):
        try:
            while True:
                print(json.dumps(self.outbox.get(), allow_nan=False), flush=True)
        except (BrokenPipeError, OSError):
            self.shutdown_requested.set()

    def read_input(self):
        try:
            while True:
                line = sys.stdin.readline(8193)
                if not line or len(line) > 8192:
                    break
                try:
                    self.commands.put_nowait((json.loads(line), time.monotonic()))
                except (ValueError, queue.Full):
                    self.overflow.set()
        finally:
            self.shutdown_requested.set()

    def log(self, message):
        with self.log_lock:
            self.logs.append(dict(time=time.strftime('%H:%M:%S'), message=re.sub(r'\x1b\[[0-9;]*m', '', message)[-600:]))

    def on_odom(self, msg):
        p, q, v = msg.pose.pose.position, msg.pose.pose.orientation, msg.twist.twist
        valid = (msg.header.frame_id == 'odom' and msg.child_frame_id == 'base_footprint'
                 and all(math.isfinite(x) for x in (p.x, p.y, q.x, q.y, q.z, q.w, v.linear.x, v.angular.z))
                 and 0.5 < q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w < 1.5)
        self.record('odom', msg.header.stamp, valid)
        self.pose = dict(x=p.x, y=p.y, yaw=math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z)),
                         linear=v.linear.x, angular=v.angular.z) if valid else None

    def on_scan(self, msg):
        self.navigation.scans.append(msg)
        metadata = (msg.range_min, msg.range_max, msg.angle_min, msg.angle_increment)
        valid = (msg.header.frame_id == 'laser_frame' and all(math.isfinite(x) for x in metadata)
                 and 0 <= msg.range_min < msg.range_max and msg.angle_increment != 0)
        self.nearest, self.raw_nearest, self.masked_points = scan_distances(
            msg.ranges, msg.angle_min, msg.angle_increment, msg.range_min, msg.range_max,
            self.self_mask) if valid else (None, None, 0)
        self.record('scan', msg.header.stamp, self.nearest is not None)
        self.scan_view = scan_view(
            msg.ranges, msg.angle_min, msg.angle_increment, msg.range_min, msg.range_max,
            msg.header.stamp.sec * 1000 + msg.header.stamp.nanosec / 1e6,
            self.self_mask) if valid else None

    def record(self, name, stamp, valid):
        now = time.monotonic()
        self.sensors[name] = (now, stamp.sec+stamp.nanosec/1e9, valid)
        self.samples[name].append(now)

    def sensor_state(self, name):
        arrival, stamp, valid = self.sensors.get(name, (0, 0, False))
        age = time.monotonic()-arrival
        stamp_age = self.get_clock().now().nanoseconds/1e9-stamp
        samples = self.samples[name]
        hz = (len(samples)-1)/(samples[-1]-samples[0]) if len(samples) > 1 and samples[-1] > samples[0] and age < SENSOR_TIMEOUT else 0
        recent_valid = valid and age <= SENSOR_TIMEOUT
        stamp_valid = -0.1 <= stamp_age <= SENSOR_TIMEOUT
        state = dict(fresh=recent_valid and stamp_valid, ageMs=round(age*1000) if arrival else None,
                     hz=round(hz, 1), valid=valid)
        if recent_valid and not stamp_valid:
            state['stampSkewMs'] = round(-stamp_age*1000)
        return state

    def conflicts(self):
        return [f'{p.node_namespace.rstrip("/")}/{p.node_name}'
                for p in self.get_publishers_info_by_topic('/cmd_vel')
                if p.node_name != self.get_name() or p.node_namespace != self.get_namespace()]

    def health(self):
        if not self.connected:
            return '请先连接设备'
        if time.monotonic()-self.connected_at < 2.0:
            return '正在发现 ROS 设备'
        if self.navigation.active:
            return '定位导航模式下手动遥控已锁定；请先关闭导航环境'
        mapping_error = self.mapping.control_error()
        if mapping_error:
            return mapping_error
        conflicts = self.conflicts()
        if conflicts:
            return '其他程序正在控制底盘：' + ', '.join(conflicts)
        if not self.sensor_state('odom')['fresh']:
            return '里程计数据缺失、无效或过期'
        if not self.sensor_state('scan')['fresh']:
            return '雷达数据缺失、无效或过期'
        if self.count_subscribers('/cmd_vel') < 1:
            return '未发现底盘速度订阅者'
        if self.nearest is None or self.nearest < MIN_CLEARANCE:
            return f'雷达近点小于 {MIN_CLEARANCE:.2f} m，请检查车身周围及雷达遮挡'
        for name, child in self.children.items():
            if child.poll() is not None:
                return f'{name} 服务已退出，请断开后重新连接'
        return ''

    @staticmethod
    def port_busy(port, socktype):
        with socket.socket(socket.AF_INET, socktype) as sock:
            try:
                sock.bind(('0.0.0.0', port))
                return False
            except OSError:
                return True

    def start_service(self, name, command):
        if name == 'agent':
            self.robot_address = RobotAddress()
            self.robot_discovery = ('', '正在等待底盘连接 Agent，连接后自动识别小车 IP')
        robot_address = self.robot_address
        child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, start_new_session=True, env=service_environment(ROOT, name))
        self.children[name] = child
        if name in self.sources:
            self.sources[name] = 'owned'
        self.log(f'正在启动 {name}')

        def capture():
            for line in child.stdout:
                if name == 'agent': robot_address.read_agent_line(line)
                self.log(f'[{name}] {line.strip()}')
        threading.Thread(target=capture, daemon=True).start()
        return child

    def connect(self):
        if self.connected:
            return
        self.stop_robot_discovery()
        # Validate before starting anything so missing installations don't leave a partial session.
        agent_script = self.workspace / 'bin/start-agent.sh'
        lidar_ws = Path(os.environ.get('FISHBOT_LIDAR_WS', str(Path.home()/'fishbot_lidar_ws')))
        if self.manage_services:
            if not agent_script.is_file():
                raise ValueError(f'找不到 {agent_script}')
            if not self.count_publishers('/scan') and not (lidar_ws/'install/local_setup.bash').is_file():
                raise ValueError(f'找不到雷达工作区 {lidar_ws}')
            fleet = bool(os.environ.get('FANMAO_FLEET_ID'))
            lidar_port = int(os.environ.get('FISHBOT_LIDAR_PORT', '8889'))
            if fleet and any(self.count_publishers(topic) for topic in ('/scan', '/odom', '/cmd_vel')):
                raise ValueError('该车辆 Domain 已有设备或控制发布者，请先关闭对应外部会话')
            if fleet and (self.port_busy(self.config['agentPort'], socket.SOCK_DGRAM) or self.port_busy(lidar_port, socket.SOCK_STREAM)):
                raise ValueError('该车辆 Agent 或雷达端口已被占用，不会复用未知服务')
            if self.port_busy(self.config['agentPort'], socket.SOCK_DGRAM):
                self.sources['agent'] = 'external'
                self.log('Agent 端口已占用，复用现有服务并等待实际数据')
            else:
                command = ['ros2', 'run', 'micro_ros_agent', 'micro_ros_agent', 'udp4', '--port', str(self.config['agentPort']), '-v4'] if fleet else ['bash', str(agent_script)]
                self.start_service('agent', command)
            if self.count_publishers('/scan') or self.port_busy(lidar_port, socket.SOCK_STREAM):
                self.sources['lidar'] = 'external'
                self.log('复用已有雷达服务')
            else:
                self.start_service('lidar', ['bash', str(ROOT/'scripts/start-lidar-wifi.sh')])
        else:
            self.sources = {'agent': 'external', 'lidar': 'external'}
        self.connected, self.connected_at = True, time.monotonic()
        if self.manage_services: self.discover_addresses()
        self.log('开始接收设备数据；遥控默认锁定')

    def publish(self, linear=0.0, angular=0.0):
        if self.publisher:
            msg = Twist()
            msg.linear.x, msg.angular.z = float(linear), float(angular)
            self.publisher.publish(msg)

    def stop(self, reason='已停止遥控，请重新启用'):
        was_armed = bool(self.policy.session)
        self.policy.stop(reason)
        self.publish()
        if self.publisher:
            self.release_at = time.monotonic()+0.3
        if was_armed:
            self.log(reason)

    @staticmethod
    def terminate_processes(children):
        for sig, timeout in ((signal.SIGINT, 3), (signal.SIGTERM, 1), (signal.SIGKILL, 1)):
            for child in children:
                # ROS launch forwards SIGINT to its children. Signalling the whole
                # group here would deliver it twice and interrupt DDS cleanup.
                # Escalation still targets the owned group, including descendants.
                try:
                    if sig == signal.SIGINT and child.poll() is None:
                        child.send_signal(sig)
                    else:
                        os.killpg(child.pid, sig)
                except ProcessLookupError:
                    pass
            deadline = time.monotonic()+timeout
            for child in children:
                try:
                    child.wait(timeout=max(0.01, deadline-time.monotonic()))
                except subprocess.TimeoutExpired:
                    pass
            if all(child.poll() is not None for child in children):
                # Send TERM to any leftover descendants, without touching external services.
                for child in children:
                    try:
                        os.killpg(child.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                break

    def stop_children(self):
        self.terminate_processes(list(self.children.values()))
        self.children.clear()

    def disconnect(self):
        self.stop_robot_discovery()
        self.navigation.cancel('设备已断开', 'interrupted')
        self.stop('设备已断开，遥控已锁定')
        if self.publisher:
            for _ in range(6):
                self.publish()
                time.sleep(0.05)
            self.destroy_publisher(self.publisher)
            self.publisher = None
        self.connected = False
        self.stop_children()
        self.mapping.disconnect()
        self.navigation.disconnected()
        self.sources = {'agent': 'stopped', 'lidar': 'stopped'}
        self.log('已断开；仅关闭本客户端启动的服务')

    def dispatch(self, request, received_at):
        request_id = request.get('id')
        try:
            method, params = request.get('method'), request.get('params', {})
            result = None
            if method == 'connect':
                self.connect()
            elif method == 'disconnect':
                self.disconnect()
            elif method == 'devices.discover':
                self.discover_addresses()
            elif method == 'diagnostics.get-incident':
                result = self.fault_store.get(params.get('id'))
            elif method in ('chassis-config.read', 'chassis-config.write'):
                self.request_chassis_parameter(request_id, method, params)
                return
            elif method == 'arm':
                if time.monotonic()-received_at > 0.5 or abs(time.time()*1000-params.get('sentAt', 0)) > 500:
                    raise ValueError('启用请求已过期，请重试')
                error = self.health()
                if error:
                    raise ValueError(error)
                if not self.publisher:
                    self.publisher = self.create_publisher(Twist, '/cmd_vel', 1)
                result = self.policy.arm(time.monotonic(), '')
                self.publish()
                self.log('遥控已启用，等待按住方向键')
            elif method == 'drive':
                old_session = self.policy.session
                try:
                    self.policy.command(params, time.monotonic(), received_at, time.time())
                finally:
                    if old_session and not self.policy.session:
                        self.stop(self.policy.reason)
            elif method == 'stop':
                self.stop()
            elif method == 'mapping.start':
                self.mapping.start(params.get('discardUnsaved', False))
            elif method == 'mapping.stop':
                self.mapping.stop(request_id)
                return
            elif method == 'mapping.save':
                self.mapping.save(params.get('name'), request_id)
                return
            elif method == 'navigation.start':
                self.navigation.start(params)
            elif method == 'navigation.auto-localize':
                self.navigation.auto_localize()
            elif method == 'navigation.initial-pose':
                self.navigation.initial_pose(params.get('pose'))
            elif method == 'navigation.confirm':
                self.navigation.confirm()
            elif method == 'navigation.goal':
                result = self.navigation.submit(params)
            elif method == 'navigation.pause':
                self.navigation.pause_route()
            elif method == 'navigation.resume':
                self.navigation.resume_route()
            elif method == 'navigation.route-action':
                self.navigation.route_action(params.get('action'))
            elif method == 'navigation.cancel':
                self.navigation.cancel()
            elif method == 'navigation.stop':
                self.navigation.stop()
            elif method == 'navigation.heartbeat':
                if abs(time.time()*1000-params.get('sentAt', 0)) < 600 and time.monotonic()-received_at < .6:
                    self.navigation.desktop_at = time.monotonic()
            elif method == 'shutdown':
                self.shutdown_requested.set()
            else:
                raise ValueError('未知设备操作')
            if request_id is not None:
                self.emit(dict(type='reply', id=request_id, result=result))
        except Exception as exc:
            self.log(str(exc))
            if request_id is not None:
                self.emit(dict(type='reply', id=request_id, error=str(exc)))

    def request_chassis_parameter(self, request_id, method, params):
        if request_id is None:
            raise ValueError('参数服务请求缺少请求编号')
        if self.config_service is None:
            raise ValueError('缺少 fishbot_interfaces 服务类型支持；请运行 tools/build-interfaces.sh 并重启客户端')
        if not self.config_service.service_is_ready():
            raise ValueError('底盘 /fishbot_config 服务未就绪；请确认底盘固件已更新并连接 Agent')
        key = params.get('key')
        if key not in CHASSIS_PARAMETER_RANGES:
            raise ValueError('该底盘参数不在客户端白名单中')
        if not self.connected or self.navigation.active or self.mapping.active or self.mapping.child:
            raise ValueError('请连接设备，并先关闭导航、建图后再读取或修改底盘参数')
        odom = self.sensor_state('odom')
        if not odom['fresh'] or not self.pose:
            raise ValueError('需要新鲜的底盘里程计才能读取或修改参数')
        if self.policy.session or abs(self.pose['linear']) >= 0.01 or abs(self.pose['angular']) >= 0.03:
            raise ValueError('请先停止遥控并确认小车完全静止')
        operation = 0 if method == 'chassis-config.read' else 1
        value = ''
        if operation:
            try:
                numeric = float(params.get('value'))
            except (TypeError, ValueError):
                raise ValueError('参数必须是有效数字')
            low, high = CHASSIS_PARAMETER_RANGES[key]
            if not math.isfinite(numeric) or not low <= numeric <= high:
                raise ValueError(f'参数范围为 {low:g}～{high:g}')
            if key in ('pid_outlimit', 'wheel_diameter', 'pulse_ration') and not numeric.is_integer():
                raise ValueError('此参数必须使用整数')
            value = format(numeric, '.8g')
        req = FishBotConfig.Request()
        req.operation, req.key, req.value = operation, key, value
        future = self.config_service.call_async(req)
        expected = float(value) if operation else None
        self.parameter_futures[request_id] = (future, time.monotonic() + 5.0, expected)

    def poll_chassis_parameter_requests(self):
        now = time.monotonic()
        for request_id, (future, deadline, expected) in list(self.parameter_futures.items()):
            if not future.done() and now < deadline:
                continue
            del self.parameter_futures[request_id]
            try:
                if not future.done():
                    self.config_service.remove_pending_request(future)
                    raise TimeoutError('底盘参数服务响应超时；未确认写入结果，请重新读取后再操作')
                response = future.result()
                if response.success and expected is not None:
                    try:
                        actual = float(response.value)
                    except (TypeError, ValueError):
                        actual = math.nan
                    if not math.isfinite(actual) or abs(actual-expected) > max(1e-5, abs(expected)*1e-5):
                        raise ValueError(f'底盘回读值 {response.value!r} 与写入值不符；请勿连续重试，先重新读取参数')
                result = dict(success=bool(response.success), key=response.key,
                              value=response.value, restartRequired=bool(response.restart_required),
                              message=response.message)
                self.emit(dict(type='reply', id=request_id, result=result))
            except Exception as exc:
                self.emit(dict(type='reply', id=request_id, error=str(exc)))

    def tick(self):
        if self.overflow.is_set():
            self.stop('通信队列异常，遥控已锁定')
            self.navigation.cancel('通信队列异常，导航已请求停止', 'failed')
            self.overflow.clear()
        for _ in range(16):
            try:
                request, received_at = self.commands.get_nowait()
            except queue.Empty:
                break
            if isinstance(request, dict):
                self.dispatch(request, received_at)
        self.poll_chassis_parameter_requests()
        now = time.monotonic()
        self.mapping.poll()
        self.navigation.poll()
        was_armed = bool(self.policy.session)
        velocity = self.policy.tick(now, self.health() if was_armed else '')
        if was_armed and not self.policy.session:
            self.stop(self.policy.reason)
        if self.publisher:
            self.publish(*velocity)
            if not self.policy.session and now >= self.release_at:
                self.destroy_publisher(self.publisher)
                self.publisher = None

    def state(self):
        error = self.health()
        peer = self.lidar_peer_ip
        discovery = self.address_discovery
        robot_ip, robot_message = self.discovered_robot()
        target = robot_ip or self.config['robotIp']
        local_target, local_ip = self.local_address
        config = {**self.config, 'lidarIp': peer or self.config['lidarIp'],
                  'robotIp': target,
                  'localIp': local_ip if local_target == target else '',
                  'robotIpSource': 'discovery' if robot_ip else 'config' if self.config['robotIp'] else 'unknown',
                  'robotDiscoveryMessage': robot_message,
                  'lidarIpSource': 'connection' if peer else 'config' if self.config['lidarIp'] else 'unknown',
                  'cameraIp': discovery['cameraIp'] or self.config['cameraIp'],
                  'cameraIpSource': 'discovery' if discovery['cameraIp'] else 'config' if self.config['cameraIp'] else 'unknown',
                  'discovering': discovery['running'], 'discoveryMessage': discovery['message']}
        odom, scan = self.sensor_state('odom'), self.sensor_state('scan')
        with self.log_lock:
            logs = list(self.logs)
        navigation = self.navigation.state()
        now = time.monotonic()
        if self.connected and now-self.fault_sample_at >= 1.0:
            self.fault_sample_at = now
            battery = self.battery.state()
            task = navigation.get('task') or {}
            self.fault_timeline.append(dict(
                time=int(time.time()*1000), pose=self.pose if odom['fresh'] else None,
                odom=odom, scan=scan, nearest=self.nearest if scan['fresh'] else None,
                linear=self.policy.linear, angular=self.policy.angular,
                batteryVoltage=battery.get('voltage') if battery.get('status') == 'live' else None,
                navigationStatus=navigation.get('status'), taskStatus=task.get('status'),
                taskMessage=task.get('message', ''), recoveries=task.get('recoveries', 0),
                distance=task.get('distance')))
        task = navigation.get('task') or {}
        if task.get('status') in ('failed', 'timed_out', 'interrupted') and task.get('id') not in self.recorded_fault_ids:
            scan_view = self.scan_view or {}
            points = scan_view.get('points') or []
            stride = max(1, (len(points)+359)//360)
            path = navigation.get('path') or []
            path_stride = max(1, (len(path)+499)//500)
            incident = dict(
                id=task['id'], time=int(task.get('endedAt') or time.time()*1000),
                task={key: task.get(key) for key in ('name', 'status', 'message', 'mapPath', 'target',
                                                      'startedAt', 'endedAt', 'elapsed', 'distance', 'recoveries')},
                snapshot=dict(capturedAt=int(time.time()*1000), pose=self.pose if odom['fresh'] else None,
                              odom=odom, scan=scan,
                              nearest=self.nearest if scan['fresh'] else None,
                              rawNearest=self.raw_nearest if scan['fresh'] else None,
                              battery=self.battery.state(),
                              command=dict(linear=self.policy.linear, angular=self.policy.angular),
                              scanPoints=points[::stride], path=path[::path_stride], logs=logs[-12:]),
                timeline=list(self.fault_timeline))
            try:
                self.fault_store.add(incident)
                self.recorded_fault_ids.add(task['id'])
            except (TypeError, ValueError) as exc:
                self.log(f'故障快照未保存：{exc}')
        self.emit(dict(type='state', state=dict(
            bridge='ready', connected=self.connected, config=config,
            odom=odom, scan=scan, pose=self.pose if odom['fresh'] else None,
            battery=self.battery.state(),
            nearest=self.nearest if scan['fresh'] else None,
            scanView=self.scan_view if self.connected else None,
            scanFilter=dict(enabled=self.self_mask is not None,
                            ignoredPoints=self.masked_points if scan['fresh'] else 0,
                            rawNearest=self.raw_nearest if scan['fresh'] else None),
            armed=bool(self.policy.session), canArm=not error,
            blockReason=error, stopReason=self.policy.reason,
            command=dict(linear=self.policy.linear, angular=self.policy.angular),
            services={name: ('failed' if name in self.children and self.children[name].poll() is not None else source)
                      for name, source in self.sources.items()},
            limits=dict(linear=MAX_LINEAR, angular=MAX_ANGULAR, clearance=MIN_CLEARANCE), logs=logs,
            mapping=self.mapping.state(),
            navigation=navigation, incidents=self.fault_store.summaries(),
            incidentError=self.fault_store.error,
        )))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--observe-services', action='store_true', help='Attach to existing services only')
    args = parser.parse_args()
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = Bridge(args.workspace, manage_services=not args.observe_services)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: node.shutdown_requested.set())
    try:
        while rclpy.ok() and not node.shutdown_requested.is_set():
            rclpy.spin_once(node, timeout_sec=0.02)
    finally:
        node.disconnect()
        node.mapping.close()
        node.navigation.close()
        node.inspection.close()
        node.fault_store.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
