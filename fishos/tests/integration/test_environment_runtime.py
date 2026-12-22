import os
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from runtime_env import isolated_runtime_environment


class EnvironmentTests(TestCase):
    def test_bridge_state_and_uploads_do_not_inherit_user_configuration(self):
        inherited = {
            'FANMAO_DATA_DIR': '/production/data',
            'FANMAO_TASKS_FILE': '/production/tasks.json',
            'FANMAO_INCIDENTS_FILE': '/production/incidents.json',
            'FANMAO_MAPS_DIR': '/production/maps',
            'FANMAO_CAMERA_SOCKET': '/production/camera.sock',
            'FANMAO_UPLOAD_CONFIG': '/production/upload.json',
            'FANMAO_UPLOAD_TOKEN': 'test-only-token',
            'FANMAO_ROS_OWNER': '1:1',
            'FISHBOT_CAMERA_IP': '192.0.2.1',
            'FISHBOT_ROBOT_IP': '192.0.2.2',
        }
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, inherited):
            env = isolated_runtime_environment(directory)
            for key in ('FANMAO_DATA_DIR', 'FANMAO_TASKS_FILE', 'FANMAO_INCIDENTS_FILE',
                        'FANMAO_MAPS_DIR', 'FANMAO_CAMERA_SOCKET', 'ROS_LOG_DIR'):
                self.assertTrue(Path(env[key]).is_relative_to(directory), (key, env[key]))
            self.assertEqual(env['FANMAO_UPLOAD_CONFIG'], '')
            for key in ('FANMAO_UPLOAD_TOKEN', 'FANMAO_ROS_OWNER', 'FISHBOT_CAMERA_IP', 'FISHBOT_ROBOT_IP'):
                self.assertNotIn(key, env)
            self.assertNotIn('FANMAO_RUNTIME_ROOT', isolated_runtime_environment(directory, installed=True))
