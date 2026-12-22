"""Read-only startup check; never changes the existing robot session."""
import time
import rclpy
from lifecycle_msgs.srv import GetState
from fanmao_navigation.common import wait

def main():
    rclpy.init()
    node = rclpy.create_node('fishos_navigation_preflight')
    try:
        deadline = time.monotonic()+2
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
        names = {name for name, _ in node.get_node_names_and_namespaces()}
        if names & {'controller_server', 'planner_server', 'bt_navigator', 'behavior_server', 'fishos_velocity_guard', 'cartographer_node', 'slam_toolbox'}:
            raise RuntimeError('已有建图或导航节点，请先退出它们，保留固定地图定位。')
        if node.get_publishers_info_by_topic('/cmd_vel'):
            raise RuntimeError('发现 /cmd_vel 发布者，请先退出所有遥控或其他速度控制程序。')
        for name in ('map_server', 'amcl'):
            client = node.create_client(GetState, f'/{name}/get_state')
            if not client.wait_for_service(timeout_sec=3):
                raise RuntimeError('请先运行 start-localization.sh 并完成初始定位。')
            future = client.call_async(GetState.Request())
            wait(node, future.done)
            if future.result().current_state.id != 3:
                raise RuntimeError(f'{name} 未激活。')
        print('定位节点已激活；导航启动后默认锁定速度输出，regions go 才会启用。')
    except RuntimeError as exc:
        raise SystemExit(str(exc))
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
