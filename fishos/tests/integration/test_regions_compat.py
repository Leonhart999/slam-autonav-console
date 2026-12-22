"""Compare the offline reader against real Nav2, in localhost ROS domain 187."""
import math
import os
from pathlib import Path
import signal
import subprocess
import tempfile

if os.environ.get('ROS_DOMAIN_ID') != '187' or os.environ.get('ROS_LOCALHOST_ONLY') != '1':
    raise SystemExit('Requires ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1')

import rclpy
from lifecycle_msgs.srv import ChangeState
from nav_msgs.srv import GetMap

from fanmao_navigation.map_store import Snapshot, save_snapshot
from fanmao_navigation.region_store import load_document, load_map, save_document

from fanmao_navigation.regions import read_database, require_map
from fanmao_navigation.common import check_target, map_signature


def main():
    rclpy.init()
    node = rclpy.create_node('fanmao_region_compatibility')
    try:
        with tempfile.TemporaryDirectory(prefix='fanmao-compat-') as root:
            cells = bytes([255 if i == 0 else 100 if i == 1 else 0 for i in range(1600)])
            saved = save_snapshot(root, 'room', Snapshot(40, 40, .05, 10., 20., math.pi/2, cells))
            document = load_document(saved['path'])
            saved = save_document({**document, 'regions': [dict(name='工作区', polygon=[[8.5, 20.5], [9.5, 20.5], [9.5, 21.5], [8.5, 21.5]], target=dict(x=9., y=21., yaw=math.pi))]})
            with open(Path(root)/'map-server.log', 'w+') as log:
                child = subprocess.Popen(['ros2', 'run', 'nav2_map_server', 'map_server', '--ros-args', '-p',
                                          'yaml_filename:='+document['path']], stdout=log, stderr=log, start_new_session=True)
                try:
                    configure = node.create_client(ChangeState, '/map_server/change_state')
                    assert configure.wait_for_service(timeout_sec=15)
                    request = ChangeState.Request()
                    request.transition.id = 1
                    future = configure.call_async(request)
                    rclpy.spin_until_future_complete(node, future, timeout_sec=15)
                    assert future.done() and future.result().success
                    request.transition.id = 3
                    future = configure.call_async(request)
                    rclpy.spin_until_future_complete(node, future, timeout_sec=10)
                    assert future.done() and future.result().success
                    client = node.create_client(GetMap, '/map_server/map')
                    assert client.wait_for_service(timeout_sec=10)
                    future = client.call_async(GetMap.Request())
                    rclpy.spin_until_future_complete(node, future, timeout_sec=10)
                    assert future.done()
                    grid = future.result().map
                    offline = load_map(document['path'])[1]
                    assert grid.data == offline.data and grid.data[0] == -1 and grid.data[1] == 100, (len(grid.data), list(grid.data[:4]), list(offline.data[:4]))
                    assert map_signature(grid) == document['mapSignature']
                    data = read_database(Path(saved['regionsPath']))
                    require_map(data, grid)
                    check_target(grid, 9., 21.)
                    print('PASS: offline pixels, rotated origin, float32 fingerprint and regions.json match real Nav2 and existing region tools')
                finally:
                    os.killpg(child.pid, signal.SIGINT)
                    try: child.wait(timeout=8)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL); child.wait()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
