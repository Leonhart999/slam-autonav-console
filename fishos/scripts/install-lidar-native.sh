#!/usr/bin/env bash
# Build the pinned FishBot lidar driver in an independent user workspace.
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
ws=${FISHBOT_LIDAR_WS:-$HOME/fishbot_lidar_ws}
src="$ws/src/ydlidar_ros2"
/usr/bin/python3 "$root/tools/vendor-bundle.py" path ydlidar_ros2 >/dev/null
/usr/bin/python3 "$root/tools/vendor-bundle.py" path fishbot_nav >/dev/null
if [[ ! -f /opt/ros/humble/setup.bash ]]; then
    echo '未安装 ROS 2 Humble，终止安装。可先运行仓库内 scripts/install_ros2_humble.sh。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
for command in git colcon cmake g++ python3; do
    if ! command -v "$command" >/dev/null; then
        echo "缺少 $command。请先安装 git build-essential cmake python3-colcon-common-extensions。" >&2
        exit 1
    fi
done
for package in ament_cmake rclcpp sensor_msgs geometry_msgs visualization_msgs; do
    ros2 pkg prefix "$package" >/dev/null || { echo "缺少 ROS 包：$package" >&2; exit 1; }
done
# Pinned archives are verified before use; no git fetch/clone fallback.
/usr/bin/python3 "$root/tools/vendor-bundle.py" extract ydlidar_ros2 "$src"
for driver_patch in "$root/dependencies/patches/ydlidar-humble-miniv1.patch" \
                    "$root/dependencies/patches/ydlidar-reconnect-path.patch" \
                    "$root/dependencies/patches/ydlidar-scan-timing.patch"; do
    if git -C "$src" apply --reverse --check "$driver_patch" 2>/dev/null; then
        echo "驱动补丁已应用：${driver_patch##*/}"
    else
        git -C "$src" apply --check "$driver_patch"
        git -C "$src" apply "$driver_patch"
    fi
done
cd "$ws"
colcon build --executor sequential --symlink-install --packages-select ydlidar \
    --cmake-args -DBUILD_TESTING=OFF -DPython3_EXECUTABLE=/usr/bin/python3
echo "驱动已构建：$ws"
nav_ws=${FISHBOT_NAV_WS:-$HOME/fishbot_nav}
/usr/bin/python3 "$root/tools/vendor-bundle.py" extract fishbot_nav "$nav_ws"
cd "$nav_ws"
colcon build --executor sequential --symlink-install --packages-select fishbot_description fishbot_bringup fishbot_cartographer \
    --cmake-args -DBUILD_TESTING=OFF -DPython3_EXECUTABLE=/usr/bin/python3
bash "$root/scripts/install-cartographer-user.sh"
echo "启动：bash $root/scripts/start-lidar-wifi.sh"
