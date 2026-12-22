"""Local IPv4 selection and passive address discovery for robot devices."""
from pathlib import Path
import http.client
import ipaddress
import json
import re
import socket
import struct
import subprocess
import threading
import time


BENCHMARK_NETWORK = ipaddress.IPv4Network('198.18.0.0/15')


def _ip_json(*args):
    try:
        result = subprocess.run(
            ['ip', '-j', '-4', *args], capture_output=True, check=True, timeout=.5,
        )
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return []


def agent_lan_ip(robot_ip):
    """Choose the local IPv4 to advertise to the board, using kernel routes."""
    try:
        robot = ipaddress.IPv4Address(robot_ip)
    except ValueError:
        return ''

    links = _ip_json('-details', 'address', 'show', 'up')
    ethernet = {
        link['ifname']: link for link in links
        if link.get('link_type') == 'ether'
        and 'LOWER_UP' in link['flags']
        and link.get('linkinfo', {}).get('info_kind') not in ('tun', 'veth', 'dummy')
    }
    # A host bridge with an active LAN port is valid. A container-only bridge
    # can overlap the robot subnet but cannot accept traffic from that LAN.
    lan = {
        name: {address['local'] for address in link.get('addr_info', [])
               if ipaddress.IPv4Address(address['local']) not in BENCHMARK_NETWORK}
        for name, link in ethernet.items()
        if link.get('linkinfo', {}).get('info_kind') != 'bridge'
        or any(port.get('master') == name for port in ethernet.values())
    }

    query = ('route', 'get', str(robot), 'ipproto', 'udp', 'dport', '9')
    routes = _ip_json(*query)
    if routes:
        route = routes[0]
        source = route.get('prefsrc', '')
        if robot.is_loopback and route.get('dev') == 'lo':
            return source
        if source in lan.get(route.get('dev'), ()):
            return source

    # Policy routing can send the lookup through a proxy TUN. Use the most
    # specific usable route in the main table, then ask for its LAN source IP.
    routes = _ip_json('route', 'show', 'table', 'main', 'match', str(robot))
    candidates = [route for route in routes
                  if lan.get(route.get('dev')) and 'linkdown' not in route.get('flags', [])]
    candidates.sort(key=lambda route: (
        -ipaddress.IPv4Network(route['dst'].replace('default', '0.0.0.0/0')).prefixlen,
        route.get('metric', 0),
    ))
    for route in candidates:
        device = route['dev']
        for result in _ip_json(*query, 'oif', device):
            source = result.get('prefsrc', '')
            if result.get('dev') == device and source in lan[device]:
                return source
    return ''


class RobotAddress:
    """Recent XRCE endpoints, never a claim that odometry is currently healthy."""
    def __init__(self):
        self.lock = threading.Lock()
        self.clients = {}

    def read_agent_line(self, line):
        line = re.sub(r'\x1b\[[0-9;]*m', '', line)
        match = re.search(r'session (?:re-)?established.*client_key: (0x[0-9a-fA-F]+), address: ([0-9.]+):([0-9]+)', line)
        if not match: return
        try:
            address = str(ipaddress.IPv4Address(match[2]))
            if not 0 < int(match[3]) < 65536: return
        except ValueError:
            return
        with self.lock:
            # Keep ambiguity rather than silently replacing a different robot.
            if len(self.clients) < 64 or match[1] in self.clients:
                self.clients[match[1]] = address

    def result(self):
        with self.lock:
            peers = set(self.clients.values())
        if len(peers) > 1: return '', '发现多个底盘通信地址，无法确定当前小车'
        if peers: return next(iter(peers)), '已从 Agent 会话识别小车 IP（最近发现）'
        return '', ''


def is_xrce_probe(data):
    """Recognize Micro-XRCE-DDS out-of-session ping / CREATE_CLIENT.

    Matches the locally installed micro-XRCE client ping.c wire format. Does
    not answer the probe, establish a session, or publish any ROS command.
    """
    if len(data) < 8 or data[0] not in (0, 0x80) or data[1] != 0: return False
    offset = 8 if data[0] == 0 else 4  # Session 0 includes the four-byte client key.
    if len(data) < offset + 4: return False
    kind, flags = data[offset:offset+2]
    order = 'little' if flags & 1 else 'big'
    size = int.from_bytes(data[offset+2:offset+4], order)
    payload = data[offset+4:]
    if len(payload) != size: return False
    if kind == 2:  # GET_INFO requesting agent activity (ping).
        return (size == 8 and payload[:4] == b'\x00\x0a\xff\xfd'
                and int.from_bytes(payload[4:], order) == 2)
    return kind == 0 and size >= 14 and payload[:6] == b'XRCE\x01\x00'


def discover_robot(stop, duration=8, port=8888):
    """Listen only while the Agent port is free. Never steal active UDP traffic."""
    peers = set()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as listener:
        try:
            listener.bind(('', port))
        except OSError:
            return '', '底盘 Agent 端口已占用；复用外部服务时无法读取其会话 IP'
        listener.settimeout(.1)
        deadline = time.monotonic() + duration
        while not stop.is_set() and time.monotonic() < deadline:
            try:
                data, sender = listener.recvfrom(2048)
            except socket.timeout:
                continue
            except OSError:
                return '', '底盘地址监听失败，请重试'
            if is_xrce_probe(data):
                peers.add(sender[0])
                if len(peers) > 1: return '', '发现多个底盘通信地址，无法确定当前小车'
    if stop.is_set(): return '', '底盘地址发现已停止'
    if peers: return next(iter(peers)), '已从底盘通信报文发现小车 IP'
    return '', '未收到底盘发现报文，请核对底盘供电、Wi-Fi 和板端 Agent 地址'


def tcp_peers(port, table=Path('/proc/net/tcp'), remote=False):
    # Read the kernel connection table; do not connect to or consume sensor data.
    # Multiple different peers are ambiguous, so do not guess an address.
    peers = set()
    try:
        for line in table.read_text().splitlines()[1:]:
            fields = line.split()
            if len(fields) < 4 or fields[3] != '01': continue  # ESTABLISHED
            if int(fields[2 if remote else 1].split(':')[1], 16) != port: continue
            address = fields[2].split(':')[0]
            peers.add(socket.inet_ntoa(struct.pack('=I', int(address, 16))))
    except (OSError, ValueError, IndexError, struct.error):
        return set()
    return peers


def lidar_peer(port=8889, table=Path('/proc/net/tcp')):
    peers = tcp_peers(port, table)
    return next(iter(peers)) if len(peers) == 1 else ''


def camera_status(ip):
    """Check the ESP32 camera status endpoint without opening a video stream."""
    address = ipaddress.IPv4Address(ip)
    if not address.is_private or address.is_loopback or address.is_unspecified or address.is_multicast:
        return False
    connection = http.client.HTTPConnection(str(address), 80, timeout=.6)
    try:
        connection.request('GET', '/status')
        response = connection.getresponse()
        if response.status != 200: return False
        data = json.loads(response.read(16385))
        # FishBotCamera firmware can omit vflip from /status even though the
        # ROS driver exposes that parameter. Its absence is not a discovery failure.
        return (isinstance(data, dict)
                and all(type(data.get(key)) is int for key in ('framesize', 'quality', 'hmirror'))
                and data['hmirror'] in (0, 1)
                and ('vflip' not in data or (type(data['vflip']) is int and data['vflip'] in (0, 1))))
    except (OSError, ValueError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def discover_camera(stop, duration=8, port=8887, verify=camera_status):
    """FishBotCamera announces to UDP 8887; never reuse/steal an occupied port.

    Protocol: fishros/fishbot_camera camera_driver.py, commit 1b3de339.
    Existing video connections are candidates only, and require status validation.
    """
    peers = set()
    for candidate in sorted(tcp_peers(81, remote=True))[:8]:
        if stop.is_set(): return '', '地址发现已停止'
        if verify(candidate): peers.add(candidate)
    if peers:
        return (next(iter(peers)), '已从摄像头连接识别地址') if len(peers) == 1 else ('', '发现多台摄像头，请配置指定 IP')
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as listener:
        try:
            listener.bind(('', port))
        except OSError:
            return '', '摄像头发现端口已占用或不可用，请在原驱动退出后重新发现，或配置 IP'
        listener.settimeout(.25)
        deadline, checked = time.monotonic()+duration, set()
        while not stop.is_set() and time.monotonic() < deadline:
            try:
                _, sender = listener.recvfrom(1024)
            except socket.timeout:
                continue
            except OSError:
                return '', '摄像头发现监听失败，请重试'
            candidate = sender[0]
            if candidate in checked or len(checked) >= 16: continue
            checked.add(candidate)
            if verify(candidate): peers.add(candidate)
    if stop.is_set(): return '', '地址发现已停止'
    if len(peers) > 1: return '', '发现多台摄像头，请配置指定 IP'
    if peers: return next(iter(peers)), '已自动发现摄像头 IP'
    return '', '未发现摄像头，请确认摄像头已联网且局域网允许广播/多播'
