"""Contain test Bridge state and prevent inherited device/upload configuration."""
import os
from pathlib import Path


def isolated_runtime_environment(directory, *, installed=False):
    folder = Path(directory).resolve()
    # Keep ROS/library discovery but never inherit production addresses, queues,
    # uploader credentials/config, socket paths, or process-ownership markers.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(('FANMAO_', 'FISHBOT_'))}
    env.update(FANMAO_DATA_DIR=str(folder),
               FANMAO_TASKS_FILE=str(folder/'tasks.json'),
               FANMAO_INCIDENTS_FILE=str(folder/'incidents.json'),
               FANMAO_MAPS_DIR=str(folder/'maps'),
               FANMAO_CAMERA_SOCKET=str(folder/'camera.sock'),
               FANMAO_UPLOAD_CONFIG='',
               ROS_LOG_DIR=str(folder/'ros-logs'),
               RCUTILS_LOGGING_USE_STDOUT='0')
    if not installed:
        env['FANMAO_RUNTIME_ROOT'] = str(Path(__file__).resolve().parents[2])
    return env
