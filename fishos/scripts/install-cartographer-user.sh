#!/usr/bin/env bash
# Download authenticated APT packages and extract a user-local native runtime.
set -e
if [[ ! -f /opt/ros/humble/setup.bash ]]; then
    echo '未安装 ROS 2 Humble，终止安装。可先运行 scripts/install_ros2_humble.sh。' >&2
    exit 1
fi
source /etc/os-release
if [[ "$ID" != ubuntu || "$VERSION_ID" != 22.04 ]]; then
    echo '此运行时安装脚本针对 Ubuntu 22.04。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
runtime=${FISHBOT_CARTOGRAPHER_RUNTIME:-$HOME/fishbot_cartographer_runtime}
mkdir -p "$runtime/debs" "$runtime/root"
runtime=$(cd -- "$runtime" && pwd)
if [[ ! -x "$runtime/root/opt/ros/humble/lib/cartographer_ros/cartographer_node" ]]; then
download=$(mktemp -d "$runtime/debs/download-XXXXXX")
cd "$download"
apt-get download ros-humble-cartographer ros-humble-cartographer-ros \
    ros-humble-cartographer-ros-msgs liblua5.2-0
sha256sum ./*.deb > SHA256SUMS
for deb in ./*.deb; do
    dpkg-deb -x "$deb" "$runtime/root"
done
else
    echo "已有 Cartographer 用户运行时，检查依赖并复用。"
fi
prefix="$runtime/root/opt/ros/humble"
multiarch=$(dpkg-architecture -qDEB_HOST_MULTIARCH)
export LD_LIBRARY_PATH="$prefix/lib:$runtime/root/usr/lib/$multiarch${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
python3 - "$prefix/lib/cartographer_ros" <<'PY'
import subprocess, sys
from pathlib import Path
for name in ('cartographer_node', 'cartographer_occupancy_grid_node'):
    result = subprocess.run(['ldd', str(Path(sys.argv[1]) / name)], capture_output=True, text=True)
    missing = [line.strip() for line in result.stdout.splitlines() if 'not found' in line]
    if result.returncode or missing:
        sys.exit(f'{name} 缺少系统运行库：{missing or result.stderr}。请补齐依赖，或使用 sudo apt install ros-humble-cartographer-ros。')
PY
echo "Cartographer 原生运行时准备完成：$runtime"
echo '仅解包到用户目录，没有修改 /opt/ros 或系统软件包状态。'
