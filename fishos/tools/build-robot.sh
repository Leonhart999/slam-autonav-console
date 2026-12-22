#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
/usr/bin/python3 "$root/tools/check-interfaces.py"
source /opt/ros/humble/setup.bash
cd "$root/robot_ws"
# Preserve colcon's existing output override while checking the actual result.
install_base="$root/robot_ws/install"
next_install_base=false
for argument in "$@"; do
    if $next_install_base; then
        install_base="$argument"
        next_install_base=false
    elif [[ "$argument" == --install-base ]]; then
        next_install_base=true
    elif [[ "$argument" == --install-base=* ]]; then
        install_base="${argument#--install-base=}"
    fi
done
/usr/bin/python3 /usr/bin/colcon build --base-paths src --install-base "$install_base" --executor sequential --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3 "$@"
source "$install_base/local_setup.bash"
/usr/bin/python3 "$root/tools/check-interfaces.py" --installed "$install_base"
echo 'ROS 工作空间构建完成。源码开发入口：tools/run-backend.sh；不会自动启动或移动小车。'
