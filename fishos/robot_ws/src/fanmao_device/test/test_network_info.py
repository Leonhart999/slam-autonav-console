import json
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

from fanmao_device.network_info import agent_lan_ip, camera_status, discover_camera, lidar_peer, discover_robot, is_xrce_probe, RobotAddress


class NetworkInfoTests(unittest.TestCase):
    @patch('fanmao_device.network_info._ip_json')
    def test_agent_ip_with_proxy_and_overlapping_container_subnet(self, ip_json):
        links = [
            dict(ifname='Meta', link_type='none', flags=['LOWER_UP'],
                 linkinfo={'info_kind': 'tun'}, addr_info=[{'local': '198.18.0.1'}]),
            dict(ifname='br-container', link_type='ether', flags=['LOWER_UP'],
                 linkinfo={'info_kind': 'bridge'}, addr_info=[{'local': '192.168.1.1'}]),
            dict(ifname='eth0', link_type='ether', flags=['LOWER_UP'],
                 addr_info=[{'local': '192.168.1.24'}]),
            dict(ifname='wlo1', link_type='ether', flags=['LOWER_UP'],
                 addr_info=[{'local': '192.168.0.106'}]),
        ]
        route = ('route', 'get', '192.168.1.15', 'ipproto', 'udp', 'dport', '9')
        main = ('route', 'show', 'table', 'main', 'match', '192.168.1.15')
        replies = {
            ('-details', 'address', 'show', 'up'): links,
            route: [{'dev': 'Meta', 'prefsrc': '198.18.0.1'}],
            main: [{'dst': 'default', 'dev': 'wlo1'},
                   {'dst': '192.168.1.0/24', 'dev': 'br-container'},
                   {'dst': '192.168.1.0/24', 'dev': 'eth0', 'metric': 100}],
            (*route, 'oif', 'eth0'): [{'dev': 'eth0', 'prefsrc': '192.168.1.24'}],
            (*route, 'oif', 'wlo1'): [{'dev': 'wlo1', 'prefsrc': '192.168.0.106'}],
        }
        ip_json.side_effect = lambda *args: replies[args]

        self.assertEqual(agent_lan_ip('192.168.1.15'), '192.168.1.24')
        links.pop(2)
        self.assertEqual(agent_lan_ip('192.168.1.15'), '192.168.0.106')
        links.pop()
        self.assertEqual(agent_lan_ip('192.168.1.15'), '')

    @patch('fanmao_device.network_info._ip_json')
    def test_agent_ip_keeps_the_kernel_source_on_a_lan_route(self, ip_json):
        ip_json.side_effect = [
            [dict(ifname='wlo1', link_type='ether', flags=['LOWER_UP'],
                  addr_info=[{'local': '192.168.1.20'}, {'local': '192.168.1.21'}])],
            [{'dev': 'wlo1', 'prefsrc': '192.168.1.21'}],
        ]
        self.assertEqual(agent_lan_ip('192.168.1.15'), '192.168.1.21')

    def test_agent_address_log_reconnect_and_ambiguity(self):
        tracker = RobotAddress()
        tracker.read_agent_line('waiting for 192.168.1.15')
        self.assertEqual(tracker.result(), ('', ''))
        tracker.read_agent_line('\x1b[32msession established\x1b[0m | client_key: 0x12345678, address: 192.168.1.21:4321')
        self.assertEqual(tracker.result()[0], '192.168.1.21')
        tracker.read_agent_line('session re-established | client_key: 0x12345678, address: 192.168.1.22:4321')
        self.assertEqual(tracker.result()[0], '192.168.1.22')
        tracker.read_agent_line('session established | client_key: 0x12345679, address: 999.1.1.1:4321')
        self.assertEqual(tracker.result()[0], '192.168.1.22')
        tracker.read_agent_line('session established | client_key: 0x12345679, address: 192.168.1.23:4321')
        self.assertEqual(tracker.result()[0], '')
        self.assertIn('多个', tracker.result()[1])

    def test_xrce_probe_validation(self):
        ping = bytes.fromhex('80000000 02010800 000afffd02000000')
        self.assertTrue(is_xrce_probe(ping))
        self.assertTrue(is_xrce_probe(bytes.fromhex('0000000012345678') + ping[4:]))
        self.assertTrue(is_xrce_probe(bytes.fromhex('80000000 02000008 000afffd00000002')))
        for invalid in (b'camera', ping[:-1], ping + b'extra', b'\x81' + ping[1:],
                        ping[:8] + b'notrobot', ping[:4] + b'\x07' + ping[5:]):
            self.assertFalse(is_xrce_probe(invalid))

    def test_robot_discovery_does_not_steal_agent_port(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as agent:
            agent.bind(('127.0.0.1', 0))
            ip, message = discover_robot(threading.Event(), port=agent.getsockname()[1])
            self.assertEqual(ip, '')
            self.assertIn('占用', message)
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                sender.sendto(b'untouched', agent.getsockname())
                agent.settimeout(.5)
                self.assertEqual(agent.recv(64), b'untouched')

    def test_robot_passive_probe_and_cancellation_release_port(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as reserve:
            reserve.bind(('127.0.0.1', 0)); port = reserve.getsockname()[1]
        done = threading.Event()
        def announce():
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                while not done.wait(.01):
                    sender.sendto(bytes.fromhex('80000000 02010800 000afffd02000000'), ('127.0.0.1', port))
        thread = threading.Thread(target=announce)
        thread.start()
        try:
            self.assertEqual(discover_robot(threading.Event(), duration=.15, port=port)[0], '127.0.0.1')
        finally:
            done.set(); thread.join()
        cancelled = threading.Event(); cancelled.set()
        self.assertIn('停止', discover_robot(cancelled, port=port)[1])
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as agent:
            agent.bind(('', port))

    def test_lidar_live_connection_ambiguity_and_disconnect(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1', 0)); listener.listen()
            port = listener.getsockname()[1]
            self.assertEqual(lidar_peer(port), '')
            with socket.create_connection(('127.0.0.1', port)) as client:
                peer, _ = listener.accept()
                with peer:
                    self.assertEqual(lidar_peer(port), '127.0.0.1')
                    client.sendall(b'sensor')
                    self.assertEqual(lidar_peer(port), '127.0.0.1')
                    self.assertEqual(peer.recv(6), b'sensor')
                    with socket.socket() as second:
                        second.bind(('127.0.0.2', 0)); second.connect(('127.0.0.1', port))
                        other, _ = listener.accept()
                        with other: self.assertEqual(lidar_peer(port), '')
            self.assertEqual(lidar_peer(port), '')

    def test_unavailable_and_malformed_table(self):
        with tempfile.TemporaryDirectory() as temp:
            table = Path(temp)/'tcp'
            self.assertEqual(lidar_peer(table=table), '')
            table.write_text('header\n0: malformed remote 01\n')
            self.assertEqual(lidar_peer(table=table), '')

    @patch('fanmao_device.network_info.tcp_peers', return_value=set())
    def test_camera_announcement_verified_and_port_released(self, _):
        self.assert_camera_discovery(lambda ip: True, '127.0.0.1')
        self.assert_camera_discovery(lambda ip: False, '')

    def assert_camera_discovery(self, verify, expected):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as reserve:
            reserve.bind(('127.0.0.1', 0)); port = reserve.getsockname()[1]
        done = threading.Event()
        def announce():
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                while not done.wait(.02): sender.sendto(b'camera', ('127.0.0.1', port))
        thread = threading.Thread(target=announce)
        thread.start()
        try:
            ip, _ = discover_camera(threading.Event(), duration=.15, port=port, verify=verify)
            self.assertEqual(ip, expected)
        finally:
            done.set(); thread.join()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.bind(('', port))

    @patch('fanmao_device.network_info.tcp_peers', return_value=set())
    def test_occupied_port_does_not_steal_driver_packets(self, _):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as driver:
            driver.bind(('', 0))
            ip, message = discover_camera(threading.Event(), port=driver.getsockname()[1])
            self.assertEqual(ip, '')
            self.assertIn('占用', message)

    @patch('fanmao_device.network_info.tcp_peers', return_value={'192.168.1.20', '192.168.1.21'})
    def test_multiple_video_peers_are_not_silently_selected(self, _):
        ip, message = discover_camera(threading.Event(), verify=lambda ip: True)
        self.assertEqual(ip, '')
        self.assertIn('多台', message)

    @patch('fanmao_device.network_info.socket.socket')
    @patch('fanmao_device.network_info.tcp_peers', return_value={'192.168.1.8'})
    @patch('fanmao_device.network_info.http.client.HTTPConnection')
    def test_firmware_without_vflip_reuses_existing_driver_connection(self, factory, _, socket_factory):
        response = Mock(status=200)
        # Fields returned by the user's FishBotCamera /status endpoint.
        response.read.return_value = b'{"pixformat":4,"framesize":5,"quality":10,"hmirror":0,"led_intensity":0}'
        factory.return_value.getresponse.return_value = response
        ip, message = discover_camera(threading.Event())
        self.assertEqual(ip, '192.168.1.8')
        self.assertIn('连接', message)
        # An external driver may own UDP 8887; discovery must not touch it.
        socket_factory.assert_not_called()
        factory.return_value.request.assert_called_once_with('GET', '/status')

    @patch('fanmao_device.network_info.http.client.HTTPConnection')
    def test_status_checks_camera_without_stream_or_parameter_writes(self, factory):
        connection = factory.return_value
        response = Mock(status=200)
        connection.getresponse.return_value = response
        response.read.return_value = json.dumps(dict(framesize=5, quality=10, hmirror=0, vflip=1)).encode()
        self.assertTrue(camera_status('192.168.1.20'))
        connection.request.assert_called_once_with('GET', '/status')
        connection.close.assert_called_once()
        for invalid in (2, '0', True, None):
            response.read.return_value = json.dumps(dict(framesize=5, quality=10, hmirror=0, vflip=invalid)).encode()
            self.assertFalse(camera_status('192.168.1.20'))
        response.read.return_value = b'{"hello":"not a camera"}'
        self.assertFalse(camera_status('192.168.1.20'))
        response.status = 302
        self.assertFalse(camera_status('192.168.1.20'))


if __name__ == '__main__': unittest.main()
