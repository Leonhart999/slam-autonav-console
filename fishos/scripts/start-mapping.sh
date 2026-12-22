#!/usr/bin/env bash
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
ws=${FISHBOT_NAV_WS:-$HOME/fishbot_nav}
runtime=${FISHBOT_CARTOGRAPHER_RUNTIME:-$HOME/fishbot_cartographer_runtime}
if [[ ! -f /opt/ros/humble/setup.bash || ! -f "$ws/install/local_setup.bash" ]]; then
    echo '需要 ROS 2 Humble 和已编译的 fishbot_nav。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
source "$ws/install/local_setup.bash"
if [[ -d "$runtime/root/opt/ros/humble" ]]; then
    prefix="$runtime/root/opt/ros/humble"
    multiarch=$(dpkg-architecture -qDEB_HOST_MULTIARCH)
    export AMENT_PREFIX_PATH="$prefix${AMENT_PREFIX_PATH:+:$AMENT_PREFIX_PATH}"
    export LD_LIBRARY_PATH="$prefix/lib:$runtime/root/usr/lib/$multiarch${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export PYTHONPATH="$prefix/local/lib/python3.10/dist-packages:$prefix/lib/python3.10/site-packages${PYTHONPATH:+:$PYTHONPATH}"
fi
cartographer_share=/opt/ros/humble/share/cartographer
if [[ -d "$runtime/root/opt/ros/humble/share/cartographer" ]]; then
    cartographer_share="$runtime/root/opt/ros/humble/share/cartographer"
fi
if [[ ! -d "$cartographer_share/configuration_files" ]] || ! ros2 pkg prefix cartographer_ros >/dev/null; then
    echo '缺少 Cartographer，请运行 scripts/install-cartographer-user.sh。' >&2
    exit 1
fi
mkdir -p "$runtime/config"
cp "$cartographer_share/configuration_files/"*.lua "$runtime/config/"
cp "$ws/src/fishbot_cartographer/config/fishbot_2d.lua" "$runtime/config/"
export FISHBOT_CARTOGRAPHER_CONFIG="$runtime/config"
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
export ROS_LOCALHOST_ONLY=${ROS_LOCALHOST_ONLY:-0}
echo '使用 fishbot_nav 配套模型：雷达 x=0、y=0、离地 z=0.151m、yaw=0。'
echo '需与实际安装一致；不要同时运行另一套 odom TF、机器人模型或 SLAM。'
exec ros2 launch "$root/scripts/lidar/mapping.launch.py" "$@"
