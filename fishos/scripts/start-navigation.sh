#!/usr/bin/env bash
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    echo "用法：由 fanmao 客户端启动（需传入 keepout_mask:= 与 speed_mask:= 的地图掩码）"
    echo '客户端根据已保存的区域生成 Nav2 过滤掩码；不要绕过客户端启动未配置区域的导航环境。'
    exit 0
fi
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
export ROS_LOCALHOST_ONLY=${ROS_LOCALHOST_ONLY:-0}
for package in nav2_controller nav2_planner nav2_bt_navigator nav2_behaviors nav2_lifecycle_manager nav2_map_server nav2_regulated_pure_pursuit_controller nav2_navfn_planner; do
    if ! ros2 pkg prefix "$package" >/dev/null 2>&1; then
        echo "缺少 $package；安装：sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup" >&2
        exit 1
    fi
done
/usr/bin/python3 "$root/scripts/navigation/preflight.py"
source "$root/scripts/navigation/load-planner.sh"
exec ros2 launch "$root/scripts/navigation/navigation.launch.py" "$@"
