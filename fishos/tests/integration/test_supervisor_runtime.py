"""Isolated ROS domain: no device connect, movement, or real camera request."""
import json
import os
from pathlib import Path
import select
import subprocess
import tempfile
import time
from unittest import TestCase

from runtime_env import isolated_runtime_environment

ROOT = Path(__file__).resolve().parents[2]


class SupervisorTests(TestCase):
    def test_installed_runtime_starts_without_source_and_eof_cleans_camera(self):
        with tempfile.TemporaryDirectory(prefix='fm-runtime-') as directory:
            folder = Path(directory)
            socket = folder/'camera.sock'
            env = {**isolated_runtime_environment(folder, installed=True),
                   'ROS_DOMAIN_ID': '189', 'ROS_LOCALHOST_ONLY': '1'}
            for key in ('PYTHONPATH','AMENT_PREFIX_PATH','COLCON_PREFIX_PATH','CMAKE_PREFIX_PATH'):
                env.pop(key, None)
            # Arguments, not interpolated shell strings, carry paths safely.
            script = '''source /opt/ros/humble/setup.bash
source "$1/robot_ws/install/local_setup.bash"
/usr/bin/python3 -c 'from fanmao_bringup.paths import runtime_root; import sys; p=runtime_root(); assert "install" in p.parts, p; print(p, file=sys.stderr)'
exec /usr/bin/python3 -u -m fanmao_bringup.supervisor --workspace "$2" --observe-services
'''
            with (folder/'stderr.log').open('w+') as log:
                child = subprocess.Popen(['bash','-c',script,'bash',str(ROOT),directory],cwd=directory,
                                         env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,text=True)
                try:
                    deadline = time.monotonic()+15
                    state = None
                    while time.monotonic() < deadline and child.poll() is None:
                        if not select.select([child.stdout],[],[],.2)[0]: continue
                        line = child.stdout.readline()
                        if not line: break
                        value=json.loads(line)
                        if value.get('type')=='state':
                            state=value['state']; break
                    log.flush(); log.seek(0)
                    self.assertIsNotNone(state,log.read())
                    self.assertFalse(state['connected'])
                    self.assertTrue(socket.exists())
                    child.stdin.close()
                    self.assertEqual(child.wait(timeout=15),0)
                    self.assertFalse(socket.exists())
                finally:
                    if child.poll() is None:
                        child.terminate(); child.wait(timeout=25)
                    child.stdout.close()
