#!/usr/bin/env bash
# Invoked in an interactive terminal by the desktop; keep sudo outside Electron.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
dry_run=false
if [[ ${1:-} == --dry-run ]]; then dry_run=true; shift; fi
state=${1:?缺少安装状态目录}
shift
[[ -d "$state" && -O "$state" && ! -L "$state" ]] || exit 2
for action in "$@"; do
    case "$action" in system|ros|nav|agent|lidar|interfaces) ;; *) exit 2 ;; esac
done
source /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 22.04 && $EUID != 0 ]] || exit 2
finish() {
    rc=$?
    printf '%s\n' "$rc" > "$state/result.tmp"
    mv "$state/result.tmp" "$state/result"
    if (( rc )); then echo "安装未完成（退出码 $rc），请查看日志后重试。"; else echo '安装完成，请回客户端重新检查并重启客户端。'; fi
    echo "日志：$state/install.log"
}
if ! $dry_run; then
    trap finish EXIT
    exec > >(tee "$state/install.log") 2>&1
    printf '%s\n' "$$" > "$state/started"
fi
run() {
    printf '执行：'; printf '%q ' "$@"; printf '\n'
    if ! $dry_run; then "$@"; fi
}
unset AMENT_PREFIX_PATH CMAKE_PREFIX_PATH COLCON_PREFIX_PATH PYTHONPATH LD_LIBRARY_PATH ROS_DISTRO ROS_VERSION CONDA_PREFIX VIRTUAL_ENV
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export CMAKE_BUILD_PARALLEL_LEVEL=1
export MAKEFLAGS=-j1
total=$(($# + 1))
step=0
progress() {
    if $dry_run; then return; fi
    printf '{"step":%s,"total":%s,"action":"%s"}\n' "$step" "$total" "$1" > "$state/progress.tmp"
    mv "$state/progress.tmp" "$state/progress.json"
}
run /usr/bin/python3 "$root/tools/vendor-bundle.py" verify
for action in "$@"; do
    step=$((step + 1))
    progress "$action"
    echo "===== 安装步骤：$action ====="
    case "$action" in
        system)
            run sudo apt-get update
            run sudo apt-get --no-remove -o DPkg::Lock::Timeout=300 -o Acquire::Retries=3 install -y ffmpeg git curl ca-certificates build-essential cmake python3-pil python3-yaml python3-numpy python3-rosdep python3-colcon-common-extensions python3-vcstool iproute2 iputils-ping xterm
            ;;
        ros)
            # Official mode preserves existing Ubuntu sources; never apt upgrade.
            run sudo bash "$root/scripts/install_ros2_humble.sh" --bundled --mirror official --minimal --skip-upgrade --skip-smoke-test --user "$(id -un)"
            ;;
        nav)
            run sudo apt-get update
            run sudo apt-get --no-remove -o DPkg::Lock::Timeout=300 -o Acquire::Retries=3 install -y ros-humble-ros2bag ros-humble-rosbag2-py ros-humble-rosbag2-storage-default-plugins ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-cartographer-ros
            ;;
        agent)
            ws=${FISHBOT_DESKTOP_WS:-$HOME/fishbot_ws}
            FISHBOT_ROBOT_IP=192.168.123.100 FISHBOT_AGENT_PORT=8888 FISHBOT_DOMAIN_ID=0
            if [[ -f "$ws/bin/config.sh" ]]; then source "$ws/bin/config.sh"; fi
            run bash "$root/scripts/install-fishbot.sh" --workspace "$ws" --robot-ip "$FISHBOT_ROBOT_IP" --port "$FISHBOT_AGENT_PORT" --domain-id "$FISHBOT_DOMAIN_ID" --jobs 1
            ;;
        lidar)
            run sudo apt-get update
            run sudo apt-get --no-remove -o DPkg::Lock::Timeout=300 -o Acquire::Retries=3 install -y ros-humble-cartographer-ros ros-humble-xacro ros-humble-robot-state-publisher ros-humble-joint-state-publisher
            run bash "$root/scripts/install-lidar-native.sh" ;;
        interfaces)
            if [[ -z ${FANMAO_INTERFACE_INSTALL:-} && -f "$root/robot_ws/install/local_setup.bash" ]]; then
                run bash "$root/tools/build-robot.sh"
            else
                run bash "$root/tools/build-interfaces.sh"
            fi
            ;;
    esac
    echo "===== 完成：$action ====="
done

step=$((step + 1))
progress verify
echo '===== 验证：检查完整运行环境，不启动设备 ====='
run /usr/bin/python3 "$root/tools/check-desktop-environment.py" --verify
