"""Exercise the real ROS launch and TCP bridge with a loopback lidar peer."""
import os
from pathlib import Path
import signal
import socket
import subprocess
import tempfile
import time
import unittest

from runtime_env import isolated_runtime_environment


ROOT = Path(__file__).resolve().parents[2]


class LidarRuntimeTest(unittest.TestCase):
    def test_driver_starts_only_after_the_registered_lidar_connects(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            prefix = temp / 'prefix'
            packages = prefix / 'share/ament_index/resource_index/packages'
            packages.mkdir(parents=True)
            (packages / 'ydlidar').touch()
            driver = prefix / 'lib/ydlidar/ydlidar_node'
            driver.parent.mkdir(parents=True)
            driver.write_text('#!/bin/sh\nprintf "Test lidar driver started\\n"\nexec sleep 120\n')
            driver.chmod(0o755)
            with socket.socket() as reserve:
                reserve.bind(('127.0.0.1', 0))
                port = reserve.getsockname()[1]

            env = isolated_runtime_environment(temp)
            env.update(
                AMENT_PREFIX_PATH=f"{prefix}:{env.get('AMENT_PREFIX_PATH', '')}",
                FISHBOT_LIDAR_PORT=str(port),
                FANMAO_FLEET_LIDAR_IP='127.0.0.2',
                FANMAO_LIDAR_DEVICE=str(temp / 'lidar'),
            )
            log = temp / 'launch-output.log'
            with log.open('w') as output, subprocess.Popen(
                ['ros2', 'launch', str(ROOT / 'scripts/lidar/wifi.launch.py')],
                env=env, stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
            ) as launch:
                def wait_for(message):
                    deadline = time.monotonic() + 8
                    while time.monotonic() < deadline and launch.poll() is None:
                        if message in log.read_text():
                            return
                        time.sleep(.05)
                    self.fail(log.read_text())

                try:
                    wait_for(f'Listening TCP 0.0.0.0:{port}')
                    # The previous launch started the driver after two seconds.
                    time.sleep(2.3)
                    with socket.create_connection(('127.0.0.1', port), timeout=2) as wrong:
                        self.assertEqual(wrong.recv(1), b'')
                    wait_for('Rejected unexpected lidar peer: 127.0.0.1')
                    self.assertNotIn('Test lidar driver started', log.read_text())
                    with socket.create_connection(
                        ('127.0.0.1', port), timeout=2, source_address=('127.0.0.2', 0),
                    ):
                        wait_for('Test lidar driver started')
                    self.assertIsNone(launch.poll())
                finally:
                    if launch.poll() is None:
                        launch.send_signal(signal.SIGINT)
                        try:
                            launch.wait(timeout=8)
                        except subprocess.TimeoutExpired:
                            os.killpg(launch.pid, signal.SIGKILL)
                            launch.wait()
