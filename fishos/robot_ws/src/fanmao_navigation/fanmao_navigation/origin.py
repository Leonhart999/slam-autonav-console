"""Save/reuse a tape-mark pose, bound to the actual published occupancy map."""
import argparse
import json
import math
from pathlib import Path
import time
import sys

import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped
from lifecycle_msgs.srv import GetState
from nav_msgs.msg import OccupancyGrid
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_srvs.srv import Empty


from fanmao_navigation.map_geometry import map_signature

def wait_for(node, condition, seconds=15):
    deadline = time.monotonic() + seconds
    while rclpy.ok() and time.monotonic() < deadline:
        if condition():
            return
        rclpy.spin_once(node, timeout_sec=0.1)
    raise RuntimeError('等待超时：请检查 AMCL 已激活、地图已加载、雷达和里程计持续更新。')


def main():
    parser = argparse.ArgumentParser(description='在胶带处确认定位正确并停稳后保存，下次摆回相同位置/朝向再加载。')
    parser.add_argument('action', choices=['save', 'load'])
    parser.add_argument('file', type=Path, help='胶带起点 JSON 文件；保存时不覆盖已有文件')
    args = parser.parse_args()
    rclpy.init()
    node = rclpy.create_node('fishos_localization_origin')
    try:
        if args.action == 'save' and args.file.exists():
            raise RuntimeError('文件已存在，请选择新的文件名，保留原有起点记录。')
        record = json.loads(args.file.read_text()) if args.action == 'load' else None
        if record is not None:
            if record.get('version') != 1 or record.get('frame_id') != 'map':
                raise RuntimeError('起点文件格式或坐标系不兼容。')
            for key in ('x', 'y', 'yaw'):
                if not isinstance(record.get(key), (int, float)) or not math.isfinite(record[key]):
                    raise RuntimeError('起点文件包含无效坐标。')
        state = node.create_client(GetState, '/amcl/get_state')
        if not state.wait_for_service(timeout_sec=10):
            raise RuntimeError('未找到 AMCL，请先启动定位。')
        future = state.call_async(GetState.Request())
        wait_for(node, future.done)
        if future.result().current_state.id != 3:
            raise RuntimeError('AMCL 尚未激活，请检查定位终端日志。')

        received = {}
        map_qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        node.create_subscription(OccupancyGrid, '/map',
                                 lambda msg: received.update(map=msg), map_qos)
        wait_for(node, lambda: 'map' in received)
        grid = received['map']
        if grid.header.frame_id != 'map':
            raise RuntimeError('当前地图坐标系不是 map。')
        signature = map_signature(grid)
        if args.action == 'save':
            # Volatile subscription excludes a cached pose from before the robot was moved.
            node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose',
                                     lambda msg: received.update(pose=msg), 1)
            update = node.create_client(Empty, '/request_nomotion_update')
            if not update.wait_for_service(timeout_sec=5):
                raise RuntimeError('未找到 AMCL 静止更新服务。')
            future = update.call_async(Empty.Request())
            wait_for(node, future.done)
            def fresh_pose():
                msg = received.get('pose')
                if msg is None:
                    return False
                stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
                age = node.get_clock().now().nanoseconds / 1e9 - stamp
                return msg.header.frame_id == 'map' and 0 <= age < 2
            wait_for(node, fresh_pose)
            pose = received['pose'].pose.pose
            q = pose.orientation
            values = [pose.position.x, pose.position.y, q.x, q.y, q.z, q.w]
            if not all(math.isfinite(value) for value in values):
                raise RuntimeError('定位结果包含无效数值。')
            yaw = math.atan2(2 * (q.w * q.z + q.x * q.y),
                             1 - 2 * (q.y * q.y + q.z * q.z))
            record = dict(version=1, frame_id='map', map_sha256=signature,
                          x=pose.position.x, y=pose.position.y, yaw=yaw)
            with args.file.open('x') as stream:
                json.dump(record, stream, ensure_ascii=False, indent=2)
                stream.write('\n')
            print(f'已保存起点：{args.file}；仅记录当前估计，请自行确认小车在胶带处且激光与地图对齐。')
        else:
            if record.get('map_sha256') != signature:
                raise RuntimeError('当前地图与起点记录不匹配。重新建图后必须重新确认并保存起点。')
            publisher = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 1)
            wait_for(node, lambda: publisher.get_subscription_count() > 0)
            msg = PoseWithCovarianceStamped()
            msg.header.frame_id = 'map'
            msg.header.stamp = node.get_clock().now().to_msg()
            msg.pose.pose.position.x = float(record['x'])
            msg.pose.pose.position.y = float(record['y'])
            msg.pose.pose.orientation.z = math.sin(record['yaw'] / 2)
            msg.pose.pose.orientation.w = math.cos(record['yaw'] / 2)
            # Allow for hand placement error: 15 cm and ~11 degrees (one sigma).
            msg.pose.covariance[0] = msg.pose.covariance[7] = 0.15 ** 2
            msg.pose.covariance[35] = 0.20 ** 2
            publisher.publish(msg)
            from rclpy.duration import Duration
            if not publisher.wait_for_all_acked(Duration(seconds=3)):
                raise RuntimeError('初始位置消息未获确认，请检查通信。')
            print('已发送胶带起点作为初始估计。请检查激光与地图对齐；发送成功不代表定位已验证。')
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f'错误：{exc}\n')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
