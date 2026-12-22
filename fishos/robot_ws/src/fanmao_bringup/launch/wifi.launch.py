"""Native TCP bridge and the MiniV1-compatible driver."""
from pathlib import Path
import os
from fanmao_bringup.paths import runtime_root
from launch import LaunchDescription
from launch.actions import ExecuteProcess, RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit, OnProcessIO
from launch.events import Shutdown
from launch_ros.actions import Node


def generate_launch_description():
    root = runtime_root()
    device = os.environ.get('FANMAO_LIDAR_DEVICE', str(Path.home() / '.cache/fishos/tty_laser'))
    Path(device).parent.mkdir(parents=True, exist_ok=True)
    bridge = ExecuteProcess(cmd=[
        '/usr/bin/python3', str(root / 'scripts/lidar/tcp_to_pty.py'),
        '--port', os.environ.get('FISHBOT_LIDAR_PORT', '8889'), '--device', device,
        '--peer-ip', os.environ.get('FANMAO_FLEET_LIDAR_IP', ''),
    ], output='screen')
    driver = Node(package='ydlidar', executable='ydlidar_node',
                  name='ydlidar_node', output='screen',
                  parameters=[str(root / 'config/lidar-miniv1.yaml'), {'port': device}])
    driver_started = False
    partial_line = b''

    def start_driver_when_connected(event):
        nonlocal driver_started, partial_line
        if driver_started:
            return None
        # The bridge emits "Connected" only after accepting the expected peer.
        # ROS process I/O events can split a single line across multiple chunks.
        *lines, partial_line = (partial_line + event.text).split(b'\n')
        if any(line.startswith(b'Connected: ') for line in lines):
            driver_started = True
            return [driver]
        return None

    on_connection = RegisterEventHandler(OnProcessIO(
        target_action=bridge, on_stdout=start_driver_when_connected,
    ))
    handlers = [RegisterEventHandler(OnProcessExit(
        target_action=action,
        on_exit=[EmitEvent(event=Shutdown(reason='Lidar process exited'))],
    )) for action in (bridge, driver)]
    return LaunchDescription([on_connection, *handlers, bridge])
