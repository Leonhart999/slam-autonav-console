"""Loopback transport checks; no ROS, lidar hardware, or robot commands."""
import os
from pathlib import Path
import pty
import select
import socket
import subprocess
import sys
import tempfile
import time
import unittest

BRIDGE = Path(__file__).with_name('tcp_to_pty.py')


class BridgeReconnectTest(unittest.TestCase):
    def test_restart_recovers_link_left_after_abrupt_exit(self):
        with tempfile.TemporaryDirectory(prefix='fishos-lidar-test-') as folder:
            device = Path(folder) / 'laser'
            command = [sys.executable, str(BRIDGE), '--host', '127.0.0.1',
                       '--port', '0', '--device', str(device)]

            def start():
                process = subprocess.Popen(command, stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, text=True)
                deadline = time.monotonic() + 3
                while not device.exists() and time.monotonic() < deadline:
                    if process.poll() is not None:
                        self.fail(process.communicate()[0])
                    time.sleep(.01)
                if not device.exists():
                    process.kill()
                    self.fail(process.communicate()[0])
                return process

            first = start()
            first.kill()
            first.communicate(timeout=3)
            self.assertTrue(device.is_symlink())
            self.assertFalse(device.exists())
            second = start()
            second.terminate()
            output, _ = second.communicate(timeout=3)
            self.assertIn('Removed abandoned PTY link', output)
            self.assertFalse(device.is_symlink())

    def test_existing_file_live_pty_and_unrelated_link_are_preserved(self):
        with tempfile.TemporaryDirectory(prefix='fishos-lidar-test-') as folder:
            device = Path(folder) / 'laser'

            def rejected():
                result = subprocess.run([
                    sys.executable, str(BRIDGE), '--port', '0', '--device', str(device),
                ], capture_output=True, text=True, timeout=3)
                self.assertEqual(result.returncode, 2)
                self.assertIn('already exists', result.stderr)

            device.write_text('keep this file')
            rejected()
            self.assertEqual(device.read_text(), 'keep this file')
            device.unlink()
            master, slave = pty.openpty()
            try:
                target = os.ttyname(slave)
                device.symlink_to(target)
                rejected()
                self.assertEqual(os.readlink(device), target)
                device.unlink()
            finally:
                os.close(master)
                os.close(slave)
            device.symlink_to(Path(folder) / 'unrelated-missing-file')
            rejected()
            self.assertTrue(device.is_symlink())

    def test_half_open_peer_does_not_block_reconnection(self):
        with tempfile.TemporaryDirectory(prefix='fishos-lidar-test-') as folder:
            device = Path(folder) / 'laser'
            with socket.socket() as reserve:
                reserve.bind(('127.0.0.1', 0))
                port = reserve.getsockname()[1]
            process = subprocess.Popen([
                sys.executable, str(BRIDGE), '--host', '127.0.0.1', '--port', str(port),
                '--device', str(device), '--idle-timeout', '0.5',
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
            serial = None
            peers = []
            try:
                deadline = time.monotonic() + 3
                while not device.exists() and time.monotonic() < deadline:
                    if process.poll() is not None:
                        self.fail(process.communicate()[0])
                    time.sleep(.01)
                self.assertTrue(device.exists())
                serial = os.open(device, os.O_RDWR | os.O_NONBLOCK | os.O_NOCTTY)

                def connect():
                    peer = socket.create_connection(('127.0.0.1', port), timeout=2)
                    peers.append(peer)
                    return peer

                def receive_serial(expected):
                    received = b''
                    end = time.monotonic() + 2
                    while len(received) < len(expected) and time.monotonic() < end:
                        readable, _, _ = select.select([serial], [], [], .1)
                        if readable:
                            received += os.read(serial, 4096)
                    self.assertEqual(received, expected)

                first = connect()
                first.sendall(b'first-scan')
                receive_serial(b'first-scan')
                os.write(serial, b'driver-command')
                self.assertEqual(first.recv(100), b'driver-command')

                # Keep the old peer open and silent, as on an interrupted Wi-Fi session.
                second = connect()
                second.sendall(b'reconnected-scan')
                receive_serial(b'reconnected-scan')
                self.assertEqual(first.recv(100), b'')
                # Data resets the receive deadline; a healthy stream must stay connected.
                for _ in range(8):
                    time.sleep(.1)
                    second.sendall(b'live-scan')
                    receive_serial(b'live-scan')
                os.write(serial, b'reply')
                self.assertEqual(second.recv(100), b'reply')
                second.close()
                third = connect()
                third.sendall(b'normal-reconnect')
                receive_serial(b'normal-reconnect')
            finally:
                for peer in peers:
                    peer.close()
                if serial is not None:
                    os.close(serial)
                process.terminate()
                output, _ = process.communicate(timeout=3)
            self.assertIn('closing stale connection', output)
            self.assertFalse(device.is_symlink())

    def test_rejects_invalid_timeout(self):
        for timeout in ('0', '-1', 'nan', 'inf'):
            result = subprocess.run([
                sys.executable, str(BRIDGE), '--device', '/unused', '--idle-timeout', timeout,
            ], capture_output=True, text=True, timeout=3)
            self.assertEqual(result.returncode, 2)
            self.assertIn('finite positive number', result.stderr)


if __name__ == '__main__':
    unittest.main()
