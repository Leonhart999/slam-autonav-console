#!/usr/bin/env python3
"""Loopback and launcher isolation checks; no ROS installation or real robot."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parent.parent


class FleetRuntimeTest(unittest.TestCase):
    def test_explicit_vehicle_environment_survives_legacy_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base/'tools').mkdir()
            (base/'ws/bin').mkdir(parents=True)
            (base/'ws/bin/env.sh').write_text('export FISHBOT_AGENT_PORT=8888 ROS_DOMAIN_ID=0 FISHBOT_DOMAIN_ID=0\n')
            (base/'tools/runtime-env.sh').write_text('export ROS_DOMAIN_ID=0\n')
            script = (ROOT/'tools/run-fleet-backend.sh').read_text()
            # Replace only the final executable with an environment recorder.
            script = script.replace('exec /usr/bin/python3 -u -m fanmao_bringup.supervisor --workspace "$workspace"',
                                    "exec /usr/bin/python3 -c 'import os,json; print(json.dumps(dict(os.environ)))'")
            (base/'tools/run-fleet-backend.sh').write_text(script)
            for i in range(5):
                env = {**os.environ, 'FISHBOT_DESKTOP_WS':str(base/'ws'), 'FANMAO_FLEET_ID':f'car-{i}',
                       'FANMAO_FLEET_DOMAIN':str(11+i), 'FANMAO_FLEET_AGENT_PORT':str(18000+10*i),
                       'FANMAO_FLEET_LIDAR_PORT':str(18001+10*i), 'FANMAO_FLEET_ROBOT_IP':f'192.168.1.{20+i}',
                       'FANMAO_FLEET_LIDAR_IP':f'192.168.1.{30+i}', 'FANMAO_CAMERA_SOCKET':str(base/f'car-{i}/camera.sock')}
                result = subprocess.run(['bash', str(base/'tools/run-fleet-backend.sh')], env=env, check=True, capture_output=True, text=True)
                actual = json.loads(result.stdout)
                for k, source in [('ROS_DOMAIN_ID','FANMAO_FLEET_DOMAIN'), ('FISHBOT_AGENT_PORT','FANMAO_FLEET_AGENT_PORT'),
                                  ('FISHBOT_LIDAR_PORT','FANMAO_FLEET_LIDAR_PORT'), ('FISHBOT_ROBOT_IP','FANMAO_FLEET_ROBOT_IP')]:
                    self.assertEqual(actual[k], env[source])

    def test_lidar_endpoint_rejects_other_vehicle_peer(self):
        with tempfile.TemporaryDirectory() as folder:
            with socket.socket() as reserving:
                reserving.bind(('127.0.0.1',0))
                port = reserving.getsockname()[1]
            device = Path(folder)/'lidar'
            process = subprocess.Popen([sys.executable, str(ROOT/'scripts/lidar/tcp_to_pty.py'), '--host','127.0.0.1',
                                        '--port',str(port),'--device',str(device),'--peer-ip','127.0.0.2'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                deadline = time.monotonic()+4
                while not device.exists() and time.monotonic()<deadline:
                    time.sleep(.02)
                self.assertTrue(device.exists())
                with socket.create_connection(('127.0.0.1',port),timeout=2) as wrong:
                    wrong.settimeout(2)
                    self.assertEqual(wrong.recv(1), b'')
                with socket.socket() as right:
                    right.bind(('127.0.0.2',0))
                    right.settimeout(2)
                    right.connect(('127.0.0.1',port))
                    right.sendall(b'accepted')
                time.sleep(.05)
            finally:
                process.terminate()
                output = process.communicate(timeout=4)[0]
            self.assertIn('Rejected unexpected lidar peer: 127.0.0.1',output)
            self.assertIn('Connected: 127.0.0.2',output)


if __name__ == '__main__':
    unittest.main(verbosity=2)
