#!/usr/bin/env bash
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
ws=${FISHBOT_NAV_WS:-$HOME/fishbot_nav}
if [[ $# -eq 0 || ${1:-} == --help || ${1:-} == -h ]]; then
    echo "用法：bash $0 /绝对路径/地图.yaml [rviz:=false] [auto_localize:=true]"
    echo '先停止建图，保留 Agent 和雷达。默认打开 RViz，用 2D Pose Estimate 设置初始位置。'
    echo '无需地面标记或固定起点；在地图上指定小车当前大致位置和朝向。'
    echo 'auto_localize:=true 会在就绪后尝试全局定位，不驱动小车；结果仍须在 RViz 核对。'
    exit 0
fi
map_yaml=$(realpath -e -- "$1")
shift
if [[ ! -f "$map_yaml" ]]; then
    echo '地图 YAML 不是普通文件。' >&2
    exit 1
fi
if [[ ! -f /opt/ros/humble/setup.bash || ! -f "$ws/install/local_setup.bash" ]]; then
    echo '需要 ROS 2 Humble 和已编译的 fishbot_nav。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
source "$ws/install/local_setup.bash"
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
export ROS_LOCALHOST_ONLY=${ROS_LOCALHOST_ONLY:-0}
for package in nav2_amcl nav2_map_server nav2_lifecycle_manager fishbot_description fishbot_bringup; do
    if ! ros2 pkg prefix "$package" >/dev/null 2>&1; then
        echo "缺少 ROS 包：$package。定位依赖可安装：sudo apt install ros-humble-nav2-amcl ros-humble-nav2-map-server ros-humble-nav2-lifecycle-manager" >&2
        exit 1
    fi
done
# Read-only graph check: never stop another session or publish velocity commands.
nodes=$(ros2 node list --no-daemon --spin-time 2)
if [[ "$nodes" =~ /cartographer_node|/slam_toolbox|/amcl|/map_server|/odom2tf|/robot_state_publisher ]]; then
    echo '发现已有建图、定位或机器人 TF 节点，请先在原终端退出它们，保留 Agent 和雷达。' >&2
    echo "$nodes" >&2
    exit 1
fi
echo '加载固定地图进行定位；不会发布运动命令。机器人模型和雷达安装位置沿用建图配置。'
exec ros2 launch "$root/scripts/localization/localization.launch.py" map:="$map_yaml" "$@"
