import array
import json
import math
import tempfile
import unittest
from pathlib import Path
import yaml
import rosbag2_py
from rclpy.serialization import serialize_message
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import OccupancyGrid, Odometry, Path as NavPath
from geometry_msgs.msg import PoseWithCovarianceStamped, PoseStamped
from fanmao_device.bag_reader import read_bag, metadata_info


class BagReaderTests(unittest.TestCase):
    def make_bag(self, path):
        writer = rosbag2_py.SequentialWriter()
        writer.open(rosbag2_py.StorageOptions(uri=str(path), storage_id='sqlite3'),
                    rosbag2_py.ConverterOptions('', ''))
        specs = [('/map', 'nav_msgs/msg/OccupancyGrid'), ('/scan','sensor_msgs/msg/LaserScan'),
                 ('/amcl_pose','geometry_msgs/msg/PoseWithCovarianceStamped'),
                 ('/odom','nav_msgs/msg/Odometry'), ('/plan','nav_msgs/msg/Path')]
        for name, kind in specs:
            writer.create_topic(rosbag2_py.TopicMetadata(name=name,type=kind,serialization_format='cdr'))
        stamp=1_700_000_000_000_000_000
        grid=OccupancyGrid();grid.info.width=3;grid.info.height=2;grid.info.resolution=.05
        grid.info.origin.orientation.w=1.;grid.data=array.array('b',[0,0,100,-1,0,100])
        writer.write('/map',serialize_message(grid),stamp)
        plan=NavPath();pose=PoseStamped();pose.pose.position.x=1.;plan.poses=[pose]
        writer.write('/plan',serialize_message(plan),stamp+10_000_000)
        for i in range(20):
            tick=stamp+int((i+.1)*100_000_000)
            odom=Odometry();odom.twist.twist.linear.x=.05
            writer.write('/odom',serialize_message(odom),tick)
            amcl=PoseWithCovarianceStamped();amcl.pose.pose.position.x=i*.01;amcl.pose.pose.orientation.w=1.
            writer.write('/amcl_pose',serialize_message(amcl),tick)
            scan=LaserScan();scan.range_min=.1;scan.range_max=10.;scan.angle_increment=.01
            scan.ranges=[1.,math.inf,math.nan]*360
            writer.write('/scan',serialize_message(scan),tick)
        del writer

    def test_offline_frames_and_map_backward_seek_data(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'bag';self.make_bag(path)
            value=read_bag(path)
            self.assertGreater(value['duration'],1.8)
            self.assertEqual(value['map']['width'],3)
            self.assertTrue(value['map']['image'].startswith('data:image/png;base64,'))
            self.assertLessEqual(len(value['frames']),6)
            self.assertGreater(value['frames'][-1]['pose']['x'],.15)
            self.assertIsNone(value['frames'][0]['pose'])
            self.assertTrue(all(len(f['scan'])<=180 for f in value['frames']))
            self.assertEqual(next(t['count'] for t in value['topics'] if t['name']=='/scan'),20)
            json.dumps(value,allow_nan=False)

    def test_missing_and_escaping_metadata_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):read_bag(folder)
            path=Path(folder)/'bag';self.make_bag(path)
            meta=path/'metadata.yaml';info=yaml.safe_load(meta.read_text())
            info['rosbag2_bagfile_information']['relative_file_paths']=['../outside.db3']
            meta.write_text(yaml.safe_dump(info))
            with self.assertRaisesRegex(ValueError,'路径无效'):metadata_info(path)

    def test_bag_reader_has_no_publishers_or_process_control(self):
        import inspect
        from fanmao_device import bag_reader
        source=inspect.getsource(bag_reader)
        self.assertNotIn('create_publisher',source)
        self.assertNotIn('subprocess',source)
        self.assertNotIn('rclpy.init',source)
