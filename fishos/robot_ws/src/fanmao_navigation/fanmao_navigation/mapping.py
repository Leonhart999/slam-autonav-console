"""Owns one Cartographer session. ROS callbacks stay nonblocking during PNG/save/stop."""
from concurrent.futures import ThreadPoolExecutor
import math
import os
from pathlib import Path
import time

from nav_msgs.msg import OccupancyGrid
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener, TransformException

from fanmao_navigation.map_store import MAX_CELLS, Snapshot, save_snapshot

CONFLICT_NODES = {'cartographer_node', 'cartographer_occupancy_grid_node', 'slam_toolbox', 'amcl',
                  'map_server', 'odom2tf', 'robot_state_publisher', 'controller_server',
                  'planner_server', 'bt_navigator', 'behavior_server', 'fishos_velocity_guard'}
CONFLICT_NODES.update({'keepout_filter_mask_server', 'keepout_costmap_filter_info_server',
                       'speed_filter_mask_server', 'speed_costmap_filter_info_server'})


class Mapping:
    def __init__(self, bridge, root):
        self.node, self.root = bridge, root
        self.directory = Path(os.environ.get('FANMAO_MAPS_DIR', str(Path.home()/'fishbot_maps'))).expanduser().resolve()
        self.status = 'idle'
        self.error = ''
        self.start_at = self.started_wall = 0.0
        self.map_at = 0.0
        self.map_stamp = 0.0
        self.raw = None
        self.snapshot = None
        self.preview = None
        self.revision = 0
        self.encoded_revision = 0
        self.saved_id = None
        self.last_saved = None
        self.child = None
        self.image_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix='map-preview')
        self.work = ThreadPoolExecutor(max_workers=1, thread_name_prefix='map-operation')
        self.encoding = None
        self.job = None
        self.pose = None
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, bridge)
        bridge.create_subscription(OccupancyGrid, '/map', self.on_map, 1)

    @property
    def active(self):
        return self.status in ('starting', 'running', 'stopping')

    @property
    def unsaved(self):
        return self.raw is not None and (self.preview is None or self.preview['contentId'] != self.saved_id
                                        or self.encoded_revision != self.revision)

    def preflight(self):
        node = self.node
        if node.navigation.active:
            return '请先关闭任务中心的定位导航环境'
        if not node.connected:
            return '请先在设备页连接底盘和雷达'
        if time.monotonic()-node.connected_at < 2:
            return '正在发现设备，请稍候'
        if not node.sensor_state('odom')['fresh'] or not node.sensor_state('scan')['fresh']:
            return '建图需要实时有效的里程计和雷达数据'
        if node.conflicts():
            return '存在其他速度控制程序，请先在原程序中停止并退出'
        if not node.pose or abs(node.pose['linear']) > 0.01 or abs(node.pose['angular']) > 0.03:
            return '请先停车，待里程计确认静止后开始建图'
        names = {name for name, _ in node.get_node_names_and_namespaces()}
        conflicts = names & CONFLICT_NODES
        if conflicts or node.count_publishers('/map'):
            return '已有建图、定位、导航或地图/TF 服务，请先在原程序退出：' + ', '.join(sorted(conflicts))
        return ''

    def start(self, discard=False):
        if self.active or self.child or self.job:
            raise ValueError('当前建图会话尚未结束，请先结束建图')
        if self.unsaved and discard is not True:
            raise ValueError('当前地图尚未保存；请先保存或确认放弃后新建')
        error = self.preflight()
        if error:
            raise ValueError(error)
        self.node.stop('切换到建图模式，遥控已锁定')
        # Retire an in-flight preview before replacing its session's data.
        if self.encoding:
            self.encoding.cancel()
            self.encoding = None
        self.raw = self.snapshot = self.preview = self.pose = None
        self.map_at = self.map_stamp = 0.0
        self.saved_id = None
        self.encoded_revision = self.revision
        self.buffer.clear()
        self.node.emit(dict(type='map', map=None))
        self.start_at, self.started_wall = time.monotonic(), time.time()
        self.status, self.error = 'starting', ''
        try:
            self.child = self.node.start_service('mapping', ['bash', str(self.root/'scripts/start-mapping.sh')])
        except Exception as exc:
            self.status, self.error = 'error', str(exc)
            raise

    def on_map(self, msg):
        if self.status not in ('starting', 'running'):
            return
        info, p, q = msg.info, msg.info.origin.position, msg.info.origin.orientation
        stamp = msg.header.stamp.sec+msg.header.stamp.nanosec/1e9
        now = self.node.get_clock().now().nanoseconds/1e9
        valid = (msg.header.frame_id == 'map' and self.started_wall-0.1 <= stamp and -0.1 <= now-stamp <= 5
                 and 0 < info.width*info.height <= MAX_CELLS and len(msg.data) == info.width*info.height
                 and all(math.isfinite(x) for x in (info.resolution, p.x, p.y, q.x, q.y, q.z, q.w))
                 and info.resolution > 0 and abs(q.x) < 1e-5 and abs(q.y) < 1e-5
                 and abs(q.z*q.z+q.w*q.w-1) < 0.01)
        if not valid:
            self.error = '收到无效、过期或非二维地图，未更新预览'
            return
        self.raw = msg
        self.map_at, self.map_stamp = time.monotonic(), stamp
        self.revision += 1

    @staticmethod
    def encode(msg, revision):
        p, q = msg.info.origin.position, msg.info.origin.orientation
        snapshot = Snapshot(msg.info.width, msg.info.height, float(msg.info.resolution), p.x, p.y,
                            math.atan2(2*q.w*q.z, 1-2*q.z*q.z), msg.data.tobytes())
        return snapshot, snapshot.preview(revision)

    def stop(self, request_id):
        if self.job:
            raise ValueError('地图操作进行中，请稍候')
        self.node.stop('建图已结束，遥控已锁定')
        if not self.child:
            self.status, self.error, self.pose = 'stopped', '', None
            self.node.emit(dict(type='reply', id=request_id, result=None))
            return
        self.status = 'stopping'
        # Stop in a worker so ROS control and telemetry continue while launch exits.
        self.job = ('stop', request_id, self.work.submit(self.node.terminate_processes, [self.child]))

    def save(self, name, request_id):
        if self.job:
            raise ValueError('地图操作进行中，请稍候')
        if not self.snapshot or not self.preview:
            raise ValueError('尚未收到可保存的地图')
        if self.status in ('starting', 'stopping'):
            raise ValueError('请等待建图模式切换完成')
        if self.status == 'running' and (not self.map_fresh() or not self.node.sensor_state('scan')['fresh']
                                         or not self.node.sensor_state('odom')['fresh']):
            raise ValueError('地图或传感器数据已过期，请恢复数据后保存，或结束建图后保存最后快照')
        self.node.stop('保存地图前已锁定遥控')
        self.error = ''
        # Export the immutable snapshot currently shown in the client. New frames
        # may arrive while writing; their different content stays marked unsaved.
        self.job = ('save', request_id, self.work.submit(save_snapshot, self.directory, name, self.snapshot))

    def map_fresh(self):
        # Cartographer can republish an unchanged grid with a new timestamp after
        # sensors stop. A fresh message alone does not mean live SLAM data.
        return (self.raw is not None and time.monotonic()-self.map_at <= 5
                and -0.1 <= time.time()-self.map_stamp <= 5
                and self.node.sensor_state('scan')['fresh'] and self.node.sensor_state('odom')['fresh'])

    def control_error(self):
        if self.status in ('starting', 'stopping') or self.job:
            return '建图模式切换或地图保存中，遥控已锁定'
        if self.status == 'running' and (not self.map_fresh() or not self.pose):
            return '建图地图或 map 坐标变换未就绪，遥控已锁定'
        if self.status == 'error':
            return '建图异常，请结束本次建图后再启用遥控'
        return ''

    def poll(self):
        if self.job and self.job[2].done():
            method, request_id, future = self.job
            self.job = None
            try:
                result = future.result()
                if method == 'save':
                    self.last_saved, self.saved_id = result, result['contentId']
                    self.node.log('地图已保存：'+result['path'])
                else:
                    self.node.children.pop('mapping', None)
                    self.child = None
                    self.status, self.error, self.pose = 'stopped', '', None
                    self.node.log('建图已结束，保留最后地图快照')
                self.node.emit(dict(type='reply', id=request_id, result=result))
            except Exception as exc:
                self.error = str(exc)
                self.node.emit(dict(type='reply', id=request_id, error=str(exc)))
        if self.child and self.status in ('starting', 'running') and self.child.poll() is not None:
            self.status, self.error, self.pose = 'error', f'建图进程退出（{self.child.returncode}），请查看连接日志', None
            self.node.stop(self.error)
        if self.status == 'starting' and time.monotonic()-self.start_at > 45:
            self.status, self.error = 'error', '等待建图数据超时，请结束本次建图并检查日志'
            self.node.stop(self.error)
        if self.encoding and self.encoding.done():
            try:
                self.snapshot, self.preview = self.encoding.result()
                self.encoded_revision = self.preview['revision']
                if self.status in ('starting', 'running'):
                    self.error = ''
                self.node.emit(dict(type='map', map=self.preview))
            except Exception as exc:
                self.error = str(exc)
                self.encoded_revision = self.revision
            self.encoding = None
        if self.raw is not None and not self.encoding and self.revision != self.encoded_revision:
            self.encoding = self.image_worker.submit(self.encode, self.raw, self.revision)
        self.pose = None
        if self.status in ('starting', 'running'):
            try:
                transform = self.buffer.lookup_transform('map', 'base_footprint', Time())
                stamp = transform.header.stamp.sec+transform.header.stamp.nanosec/1e9
                t, q = transform.transform.translation, transform.transform.rotation
                if (-0.1 <= time.time()-stamp <= 1.5 and stamp >= self.started_wall-0.1
                        and all(math.isfinite(v) for v in (t.x, t.y, q.x, q.y, q.z, q.w))):
                    self.pose = dict(x=t.x, y=t.y, yaw=math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z)))
            except TransformException:
                pass
            if self.status == 'starting' and self.preview and self.map_fresh() and self.pose:
                self.status = 'running'

    def disconnect(self):
        # Called after zero velocity and process cleanup. Cached map remains saveable.
        self.child = None
        self.pose = None
        if self.status != 'idle':
            self.status = 'stopped'

    def state(self):
        return dict(status=self.status, error=self.error, unsaved=self.unsaved,
                    saving=bool(self.job and self.job[0] == 'save'), hasMap=self.preview is not None,
                    mapFresh=self.active and self.map_fresh(),
                    mapAgeMs=round((time.monotonic()-self.map_at)*1000) if self.map_at else None,
                    pose=self.pose, mapsDirectory=str(self.directory), lastSaved=self.last_saved,
                    startBlockReason='' if self.active else self.preflight())

    def close(self):
        self.image_worker.shutdown(wait=True, cancel_futures=True)
        self.work.shutdown(wait=True, cancel_futures=True)
