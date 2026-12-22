#!/usr/bin/env bash
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
ws=${FISHBOT_LIDAR_WS:-$HOME/fishbot_lidar_ws}
if [[ ! -f /opt/ros/humble/setup.bash || ! -f "$ws/install/local_setup.bash" ]]; then
    echo '需要 ROS 2 Humble 和已编译的 fishbot_lidar_ws。请参阅 docs/原生Ubuntu-WiFi雷达与建图.md。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
source "$ws/install/local_setup.bash"
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
export ROS_LOCALHOST_ONLY=0
exec ros2 launch "$root/scripts/lidar/wifi.launch.py"
