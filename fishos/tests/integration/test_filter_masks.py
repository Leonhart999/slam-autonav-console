"""Validate generated filter percentages with the real Humble map server; no motion."""
import math
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import rclpy
from lifecycle_msgs.msg import Transition
from lifecycle_msgs.srv import ChangeState
from nav_msgs.srv import GetMap

from fanmao_navigation.map_store import Snapshot, save_snapshot
from fanmao_navigation.navigation import write_filter_masks
from fanmao_navigation.region_store import load_document, save_document


class FilterMaskTests(unittest.TestCase):
    def test_rotated_masks_keep_percentages_overlap_clear_cells_and_margin(self):
        if os.environ.get('ROS_LOCALHOST_ONLY') != '1' or os.environ.get('ROS_DOMAIN_ID', '0') == '0':
            raise RuntimeError('Requires an isolated, nonzero localhost ROS domain')
        rclpy.init()
        node = rclpy.create_node('fanmao_filter_mask_test')
        try:
            with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, HOME=folder):
                angle = .37
                c, s = math.cos(angle), math.sin(angle)
                world = lambda x, y: [-2.5+c*x-s*y, -2.5+s*x+c*y]
                polygon = lambda x, y, w, h: [world(x,y), world(x+w,y), world(x+w,y+h), world(x,y+h)]
                saved = save_snapshot(folder, 'filter-map', Snapshot(100,100,.05,-2.5,-2.5,angle,bytes(10000)))
                path = Path(saved['path'])
                doc = load_document(path)
                regions = [
                    dict(id='keep',name='禁行',kind='keepout',polygon=polygon(.5,.5,1,1),target=None),
                    dict(id='speed50',name='限速50',kind='speed',speedPercent=50,polygon=polygon(2,2,1,1),target=None),
                    dict(id='speed25',name='限速25',kind='speed',speedPercent=25,polygon=polygon(2.5,2.5,1,1),target=None),
                    dict(id='speed1',name='限速1',kind='speed',speedPercent=1,polygon=polygon(4,4,.5,.5),target=None),
                ]
                doc = save_document({**doc,'regions':regions})
                keepout, speed, revision = write_filter_masks(path, doc['mapRevision'])
                self.assertEqual(revision, doc['revision'])
                for mask, expected in (
                    (keepout, {(1,1):100, (.4,1):100, (.2,1):0, (2.25,2.25):0}),
                    (speed, {(2.25,2.25):50, (2.75,2.75):25, (3.25,3.25):25, (4.25,4.25):1, (.2,1):0}),
                ):
                    process = subprocess.Popen([
                        '/opt/ros/humble/lib/nav2_map_server/map_server', '--ros-args',
                        '-r','__node:=fanmao_filter_test_server','-p',f'yaml_filename:={mask}',
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    lifecycle = node.create_client(ChangeState,'/fanmao_filter_test_server/change_state')
                    get_map = node.create_client(GetMap,'/fanmao_filter_test_server/map')
                    try:
                        self.assertTrue(lifecycle.wait_for_service(timeout_sec=10))
                        for transition in (Transition.TRANSITION_CONFIGURE, Transition.TRANSITION_ACTIVATE):
                            future = lifecycle.call_async(ChangeState.Request(transition=Transition(id=transition)))
                            rclpy.spin_until_future_complete(node, future, timeout_sec=10)
                            self.assertTrue(future.done() and future.result().success)
                        self.assertTrue(get_map.wait_for_service(timeout_sec=5))
                        future = get_map.call_async(GetMap.Request())
                        rclpy.spin_until_future_complete(node, future, timeout_sec=5)
                        grid = future.result().map
                        self.assertEqual(len(grid.data),10000)
                        self.assertAlmostEqual(grid.info.origin.orientation.z, math.sin(angle/2))
                        for (x,y), value in expected.items():
                            index = math.floor(y/grid.info.resolution)*100+math.floor(x/grid.info.resolution)
                            self.assertEqual(grid.data[index],value,(mask,x,y))
                    finally:
                        node.destroy_client(lifecycle)
                        node.destroy_client(get_map)
                        process.terminate()
                        try: process.wait(timeout=5)
                        except subprocess.TimeoutExpired: process.kill(); process.wait()
        finally:
            node.destroy_node()
            rclpy.shutdown()


if __name__ == '__main__':
    unittest.main()
