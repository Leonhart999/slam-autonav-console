"""Draw named regions in RViz and navigate to their validated parking poses."""
import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import tempfile
import time

import rclpy
from action_msgs.msg import GoalStatus, GoalStatusArray
from action_msgs.srv import CancelGoal
from geometry_msgs.msg import Point, PointStamped, PoseStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile
from rclpy.signals import SignalHandlerOptions
from std_msgs.msg import Bool
from std_srvs.srv import SetBool
from visualization_msgs.msg import Marker, MarkerArray

from fanmao_navigation.common import check_target, get_map, map_signature, map_xy, wait, yaw
from fanmao_navigation.geometry import contains, validate_polygon


def read_database(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or data.get('version') != 1 or data.get('frame_id') != 'map':
        raise ValueError('区域文件格式不兼容。')
    if not isinstance(data.get('regions'), dict) or not isinstance(data.get('map_sha256'), str):
        raise ValueError('区域文件缺少地图或区域信息。')
    for name, region in data['regions'].items():
        if not name.strip() or not isinstance(region, dict):
            raise ValueError('区域名称或数据无效。')
        validate_polygon(region.get('polygon', []))
        target = region.get('target')
        if target is not None:
            if not isinstance(target, dict) or any(not isinstance(target.get(k), (int, float)) or not math.isfinite(target[k]) for k in ('x','y','yaw')):
                raise ValueError('停车点坐标无效。')
            if not contains(region['polygon'], target['x'], target['y']):
                raise ValueError('停车点必须位于所属区域内。')
    return data


def require_map(data, grid):
    if data['map_sha256'] != map_signature(grid):
        raise ValueError('区域文件与当前地图不匹配；新地图请使用新的 --file 文件。')


def edit_database(path, grid, edit):
    path.parent.mkdir(parents=True, exist_ok=True)
    with Path(str(path)+'.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read_database(path) if path.exists() else dict(
            version=1, frame_id='map', map_sha256=map_signature(grid), regions={})
        require_map(data, grid)
        edit(data['regions'])
        with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            json.dump(data, output, ensure_ascii=False, indent=2)
            output.write('\n')
        try:
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def service(node, srv_type, name, request):
    client = node.create_client(srv_type, name)
    try:
        if not client.wait_for_service(timeout_sec=5):
            raise RuntimeError(f'服务不可用：{name}')
        future = client.call_async(request)
        wait(node, future.done, 10)
        return future.result()
    finally:
        node.destroy_client(client)


def enable(node, value):
    result = service(node, SetBool, '/fishos/navigation_enable', SetBool.Request(data=value))
    if not result.success:
        raise RuntimeError(result.message)


def cancel(node):
    # Lock velocity output first; cancellation alone may take time to finish.
    enable(node, False)
    result = service(node, CancelGoal, '/navigate_to_pose/_action/cancel_goal', CancelGoal.Request())
    if result.return_code not in (CancelGoal.Response.ERROR_NONE, CancelGoal.Response.ERROR_UNKNOWN_GOAL_ID):
        raise RuntimeError(f'速度输出已锁定，但导航取消返回 {result.return_code}。')
    return result


def navigate(node, target, timeout):
    heartbeat = node.create_publisher(Bool, '/fishos/navigation_heartbeat', 1)
    node.create_timer(0.2, lambda: heartbeat.publish(Bool(data=True)))
    status = {'enabled': False, 'received': 0.0}
    def status_message(msg):
        status.update(enabled=msg.data, received=time.monotonic())
    node.create_subscription(Bool, '/fishos/navigation_enabled', status_message, 1)
    action_states = {}
    def action_status(msg):
        action_states.update({bytes(item.goal_info.goal_id.uuid): item.status for item in msg.status_list})
    node.create_subscription(GoalStatusArray, '/navigate_to_pose/_action/status', action_status,
        QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
    client = ActionClient(node, NavigateToPose, '/navigate_to_pose')
    goal_handle = None
    armed = False
    finished = False
    try:
        if not client.wait_for_server(timeout_sec=10):
            raise RuntimeError('导航 Action 不可用，请启动导航并检查节点激活状态。')
        previous = cancel(node)
        canceled_ids = [bytes(goal.goal_id.uuid) for goal in previous.goals_canceling]
        if canceled_ids:
            wait(node, lambda: all(action_states.get(identity) in (4,5,6) for identity in canceled_ids), 10)
        enable(node, True)
        armed = True
        wait(node, lambda: status['enabled'], 3)
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = node.get_clock().now().to_msg()
        pose.pose.position.x, pose.pose.position.y = float(target['x']), float(target['y'])
        pose.pose.orientation.z = math.sin(target['yaw']/2)
        pose.pose.orientation.w = math.cos(target['yaw']/2)
        last_feedback = [0.0]
        def feedback(msg):
            if time.monotonic()-last_feedback[0] > 2:
                print(f'距目标约 {msg.feedback.distance_remaining:.2f} m', flush=True)
                last_feedback[0] = time.monotonic()
        future = client.send_goal_async(NavigateToPose.Goal(pose=pose), feedback_callback=feedback)
        wait(node, future.done)
        goal_handle = future.result()
        if not goal_handle.accepted:
            raise RuntimeError('导航目标被拒绝。')
        result = goal_handle.get_result_async()
        deadline = time.monotonic()+timeout
        print('导航已开始；Ctrl+C 或另一个终端执行 regions.sh cancel 可取消。', flush=True)
        while not result.done():
            rclpy.spin_once(node, timeout_sec=0.1)
            if not status['enabled'] or time.monotonic()-status['received'] > 1:
                raise RuntimeError('速度输出已锁定或守护节点失联，导航终止。')
            if time.monotonic() > deadline:
                raise RuntimeError('导航超时，已请求停止。')
        outcome = result.result().status
        finished = True
        if outcome != GoalStatus.STATUS_SUCCEEDED:
            raise RuntimeError(f'导航未到达（状态码 {outcome}：5 取消，6 失败）。')
        print('已到达区域停车点（按配置的位置和朝向容差判定）。')
    finally:
        if armed:
            try:
                enable(node, False)
                if not finished:
                    service(node, CancelGoal, '/navigate_to_pose/_action/cancel_goal', CancelGoal.Request())
            except RuntimeError as exc:
                print(f'停止确认失败：{exc}。请现场确认小车停止，必要时关闭电机电源。', flush=True)
        client.destroy()


def markers(data):
    result = MarkerArray(markers=[Marker(action=Marker.DELETEALL)])
    colors = [(0.2,0.8,1.0), (1.0,0.7,0.2), (0.4,1.0,0.4), (1.0,0.4,0.8)]
    for index, (name, region) in enumerate(data['regions'].items()):
        def make(kind, suffix):
            m = Marker()
            m.header.frame_id = 'map'
            m.ns = 'regions_'+suffix
            m.id = index
            m.type = kind
            m.pose.orientation.w = 1.0
            m.color.r, m.color.g, m.color.b = colors[index % len(colors)]
            m.color.a = 1.0
            return m
        points = region['polygon']
        line = make(Marker.LINE_STRIP, 'boundary')
        line.scale.x = 0.025
        line.points = [Point(x=float(x), y=float(y), z=0.03) for x,y in points+points[:1]]
        result.markers.append(line)
        label = make(Marker.TEXT_VIEW_FACING, 'name')
        label.pose.position.x, label.pose.position.y = map(float, points[0])
        label.pose.position.z = 0.25
        label.scale.z = 0.16
        label.text = name
        result.markers.append(label)
        if region.get('target'):
            target = region['target']
            arrow = make(Marker.ARROW, 'target')
            arrow.pose.position.x, arrow.pose.position.y = float(target['x']), float(target['y'])
            arrow.pose.position.z = 0.05
            arrow.pose.orientation.z = math.sin(target['yaw']/2)
            arrow.pose.orientation.w = math.cos(target['yaw']/2)
            arrow.scale.x, arrow.scale.y, arrow.scale.z = 0.3, 0.06, 0.06
            result.markers.append(arrow)
    return result


def main():
    parser = argparse.ArgumentParser(description='多边形区域标注与按名称导航；区域边界不是禁行线。')
    parser.add_argument('--file', type=Path, default=Path.home()/'fishbot_maps/regions.json')
    commands = parser.add_subparsers(dest='command', required=True)
    draw = commands.add_parser('draw', help='用 RViz Publish Point 依次选择边界顶点')
    draw.add_argument('name')
    draw.add_argument('--vertices', type=int, required=True, choices=range(3,101))
    for name in ('target','delete','go'):
        command = commands.add_parser(name)
        command.add_argument('name')
        if name == 'go':
            command.add_argument('--timeout', type=float, default=180)
    for name in ('list','show','cancel'):
        commands.add_parser(name)
    args = parser.parse_args()
    if hasattr(args, 'name') and (not args.name.strip() or len(args.name) > 64):
        parser.error('区域名称必须为 1～64 个字符。')
    if args.command == 'go' and (not math.isfinite(args.timeout) or args.timeout <= 0):
        parser.error('超时必须是正数秒。')
    node = None
    try:
        if args.command == 'list':
            data = read_database(args.file)
            for name, region in data['regions'].items():
                print(f"{name}: {len(region['polygon'])} 个顶点；停车点：{region.get('target') or '未设置'}")
            return
        rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
        node = rclpy.create_node('fishos_regions_'+args.command)
        if args.command == 'cancel':
            cancel(node)
            print('已锁定速度输出并请求取消导航。')
            return
        grid = get_map(node)
        if args.command == 'draw':
            points = []
            def clicked(msg):
                if msg.header.frame_id != 'map':
                    print('忽略非 map 坐标的点击。', flush=True)
                    return
                x,y = msg.point.x, msg.point.y
                if not all(math.isfinite(v) for v in (x,y)):
                    return
                mx,my = map_xy(grid,x,y)
                if not (0 <= mx < grid.info.width*grid.info.resolution and 0 <= my < grid.info.height*grid.info.resolution):
                    print('点在地图外，请重新选择。', flush=True)
                    return
                points.append([x,y])
                print(f'顶点 {len(points)}/{args.vertices}: ({x:.2f}, {y:.2f})', flush=True)
            node.create_subscription(PointStamped, '/clicked_point', clicked, 10)
            print(f'请用 RViz Publish Point 顺序点击 {args.vertices} 个顶点；不重复首点，Ctrl+C 放弃。', flush=True)
            wait(node, lambda: len(points) >= args.vertices, 300)
            points = points[:args.vertices]
            validate_polygon(points)
            def add(regions):
                if args.name in regions:
                    raise ValueError('同名区域已存在；保留原区域。需要重画时先 delete。')
                regions[args.name] = dict(polygon=points, target=None)
            edit_database(args.file, grid, add)
            print(f'已保存区域 {args.name}。接着执行 target 为其设置停车点。')
            return
        data = read_database(args.file)
        require_map(data, grid)
        if args.command == 'show':
            publisher = node.create_publisher(MarkerArray, '/fishos/regions',
                QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
            current_map = [grid]
            node.create_subscription(OccupancyGrid, '/map', lambda m: current_map.__setitem__(0,m),
                QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
            def publish():
                try:
                    latest = read_database(args.file)
                    require_map(latest, current_map[0])
                    publisher.publish(markers(latest))
                except (OSError, ValueError) as exc:
                    publisher.publish(MarkerArray(markers=[Marker(action=Marker.DELETEALL)]))
                    node.get_logger().error(str(exc))
            node.create_timer(1.0, publish)
            publish()
            print('区域边界、名称和停车箭头已发布，文件修改后会自动更新。', flush=True)
            rclpy.spin(node)
            return
        if args.name not in data['regions']:
            raise ValueError(f'区域不存在：{args.name}')
        if args.command == 'delete':
            edit_database(args.file, grid, lambda regions: regions.pop(args.name))
            print(f'已删除区域 {args.name}。')
        elif args.command == 'target':
            selected = []
            node.create_subscription(PoseStamped, '/fishos/region_goal', selected.append, 10)
            print('请用 RViz 2D Goal Pose 在区域内按下并拖出停车朝向；此操作只保存，不发起运动。', flush=True)
            wait(node, lambda: bool(selected), 300)
            msg = selected[0]
            if msg.header.frame_id != 'map':
                raise ValueError('目标点坐标系必须为 map。')
            x,y = msg.pose.position.x, msg.pose.position.y
            if not all(math.isfinite(v) for v in (x,y)):
                raise ValueError('目标坐标无效。')
            heading = yaw(msg.pose.orientation)
            check_target(grid,x,y)
            def set_target(regions):
                if args.name not in regions or not contains(regions[args.name]['polygon'],x,y):
                    raise ValueError('停车点不在指定区域内。')
                regions[args.name]['target'] = dict(x=x,y=y,yaw=heading)
            edit_database(args.file, grid, set_target)
            print(f'已保存 {args.name} 的停车点和朝向。')
        elif args.command == 'go':
            target = data['regions'][args.name].get('target')
            if not target:
                raise ValueError('该区域尚未设置停车点，请先执行 target。')
            check_target(grid,target['x'],target['y'])
            # One foreground navigation client per user/domain, even across different files.
            lock_path = Path.home()/'.cache/fishos'/f"navigation-{os.environ.get('ROS_DOMAIN_ID','0')}.lock"
            lock_path.parent.mkdir(parents=True,exist_ok=True)
            with lock_path.open('a') as lock:
                try:
                    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:
                    raise RuntimeError('已有导航命令正在运行，请先执行 cancel 并等待其退出。')
                navigate(node,target,args.timeout)
    except KeyboardInterrupt:
        print('已退出当前操作；导航操作会在退出前请求取消并锁定速度输出。')
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        parser.exit(1,f'错误：{exc}\n')
    finally:
        if node is not None:
            node.destroy_node()
            rclpy.shutdown()


if __name__ == '__main__':
    main()
