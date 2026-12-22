"""Bounded offline rosbag preview. No rclpy node, DDS publication or motion output."""
import base64
import io
import json
import math
import sys
import re
import yaml
from pathlib import Path

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
from PIL import Image


def yaw(q):
    return math.atan2(2 * (q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))


def map_frame(msg):
    w, h = msg.info.width, msg.info.height
    if w*h > 4_000_000 or w*h != len(msg.data):
        raise ValueError('地图尺寸超出回放预览上限')
    pixels = bytes(205 if v < 0 else 254 if v < 50 else 0 for v in msg.data)
    image = Image.frombytes('L', (w, h), pixels).transpose(Image.FLIP_TOP_BOTTOM)
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    origin = msg.info.origin
    return dict(revision=1, contentId='bag-map', width=w, height=h,
                resolution=msg.info.resolution,
                origin=dict(x=origin.position.x, y=origin.position.y, yaw=yaw(origin.orientation)),
                image='data:image/png;base64,' + base64.b64encode(stream.getvalue()).decode())


def metadata_info(path):
    path = Path(path).resolve()
    metadata = path / 'metadata.yaml'
    if not metadata.is_file():
        raise ValueError('缺少 metadata.yaml；录制可能尚未完成或需要 ros2 bag reindex')
    if metadata.stat().st_size > 1_000_000:
        raise ValueError('录制元数据过大')
    info = yaml.safe_load(metadata.read_text())['rosbag2_bagfile_information']
    if info.get('storage_identifier') != 'sqlite3':
        raise ValueError('当前版本仅支持 sqlite3 bag')
    for name in info.get('relative_file_paths', []):
        if not isinstance(name, str) or not re.fullmatch(r'[\w.-]+\.db3', name):
            raise ValueError('录制文件路径无效')
        file = path / name
        if file.is_symlink() or not file.is_file():
            raise ValueError('录制包含链接或缺失文件')
    if sum(p.stat().st_size for p in path.glob('*.db3')) > 2_000_000_000:
        raise ValueError('当前离线预览支持不超过 2 GB 的 sqlite3 录制')
    return info


def read_bag(path):
    info = metadata_info(path)
    path = Path(path).resolve()
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(path), storage_id='sqlite3'),
                rosbag2_py.ConverterOptions('', ''))
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    counts = {t: 0 for t in types}
    supported = {'/map', '/amcl_pose', '/odom', '/plan', '/scan'}
    classes, warnings = {}, []
    for topic in supported.intersection(types):
        try:
            classes[topic] = get_message(types[topic])
        except Exception:
            warnings.append(f'{topic} 消息接口不可用')
    state = dict(pose=None, path=[], scan=[], linear=None, angular=None, poseAt=None, scanAt=None, odomAt=None)
    frames, map_value, start, end, sampled = [], None, None, 0, -1
    while reader.has_next():
        topic, data, stamp = reader.read_next()
        counts[topic] = counts.get(topic, 0) + 1
        if start is None:
            start = stamp
        time = (stamp-start)/1e9
        end = max(end, time)
        if topic in classes:
            try:
                msg = deserialize_message(data, classes[topic])
                if topic == '/map':
                    if map_value is None:
                        map_value = map_frame(msg)
                elif topic == '/amcl_pose':
                    p = msg.pose.pose
                    state['poseAt'] = time
                    state['pose'] = dict(x=p.position.x, y=p.position.y, yaw=yaw(p.orientation))
                elif topic == '/odom':
                    state['odomAt'] = time
                    state['linear'], state['angular'] = msg.twist.twist.linear.x, msg.twist.twist.angular.z
                elif topic == '/plan':
                    state['path'] = [[p.pose.position.x, p.pose.position.y] for p in msg.poses[::max(1, len(msg.poses)//300)]][:300]
                elif topic == '/scan':
                    state['scanAt'] = time
                    state['scan'] = [[r*math.cos(msg.angle_min+i*msg.angle_increment),
                                      r*math.sin(msg.angle_min+i*msg.angle_increment)]
                                     for i, r in enumerate(msg.ranges) if i % max(1, len(msg.ranges)//180) == 0
                                     and math.isfinite(r) and msg.range_min <= r <= msg.range_max][:180]
            except Exception as error:
                warning = f'{topic} 无法读取：{type(error).__name__}'
                if warning not in warnings:
                    warnings.append(warning)
        if time-sampled >= 0.5 and len(frames) < 7200:
            frames.append(dict(time=time, **state))
            sampled = time
    if end > sampled:
        if len(frames) < 7200:
            frames.append(dict(time=end, **state))
        else:
            warnings.append('预览最多 7200 帧，超出部分请使用外部 rosbag 工具查看')
    if map_value is None:
        warnings.append('bag 中未读取到地图，使用随任务保存的地图（如有）')
    warnings.append('回放预览按 2 Hz 采样；雷达最多180点、路径最多300点。雷达独立按扫描坐标系显示。')
    return dict(startedAt=(start or 0)/1e6, duration=end, frames=frames, map=map_value, warnings=warnings,
                topics=[dict(name=t, type=types[t], count=counts[t]) for t in types])


def main():
    try:
        if sys.argv[1] == '--info':
            info = metadata_info(sys.argv[2])
            value = dict(duration=info['duration']['nanoseconds']/1e9,
                         startedAt=info['starting_time']['nanoseconds_since_epoch']/1e6)
        else:
            value = read_bag(sys.argv[1])
        print(json.dumps(value, allow_nan=False))
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
