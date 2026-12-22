#!/usr/bin/env bash
# Build only the shared ROS interfaces, including from a read-only DEB payload.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ${1:-} == --help ]]; then
    cat <<'HELP'
用法：bash tools/build-interfaces.sh
仅编译 fishbot_interfaces 和 fanmao_interfaces，不启动 ROS 节点。
可选环境变量：
  FANMAO_INTERFACE_INSTALL  安装目录（默认 ${XDG_DATA_HOME:-~/.local/share}/fanmao/ros-interfaces/install）
  FANMAO_INTERFACE_CACHE    构建和日志目录（默认 ${XDG_CACHE_HOME:-~/.cache}/fanmao/ros-interfaces）
HELP
    exit 0
fi
if (( $# )); then
    echo '不支持的位置参数；请使用 --help 查看配置方式。' >&2
    exit 2
fi
if [[ ! -f /opt/ros/humble/setup.bash || ! -x /usr/bin/colcon ]]; then
    echo '需要 ROS 2 Humble 和系统 colcon，请先完成机器人开发环境安装。' >&2
    exit 1
fi
/usr/bin/python3 "$root/tools/check-interfaces.py"
interface_install=$(/usr/bin/python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).expanduser().resolve())' \
    "${FANMAO_INTERFACE_INSTALL:-${XDG_DATA_HOME:-$HOME/.local/share}/fanmao/ros-interfaces/install}")
interface_cache=$(/usr/bin/python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).expanduser().resolve())' \
    "${FANMAO_INTERFACE_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fanmao/ros-interfaces}")
# A CMake cache belongs to one source path and set of build definitions. The
# install path stays stable so existing deployments keep finding their overlay.
source_key=$(/usr/bin/python3 - "$root" "$interface_install" <<'PY'
import hashlib
from pathlib import Path
import platform
import sys
root = Path(sys.argv[1])
digest = hashlib.sha256(str(root).encode() + sys.argv[2].encode() + platform.machine().encode() + sys.version.encode())
for name in ('fishbot_interfaces', 'fanmao_interfaces'):
    for file in sorted((root/'robot_ws/src'/name).rglob('*')):
        if file.is_file() and (file.name in ('CMakeLists.txt', 'package.xml') or file.suffix == '.srv'):
            digest.update(str(file.relative_to(root)).encode())
            digest.update(file.read_bytes())
print(digest.hexdigest()[:20])
PY
)
mkdir -p "$interface_install" "$interface_cache/build" "$interface_cache/log"
# Serialize all builds targeting this installation, even with different caches.
exec 9>"$interface_install/.fanmao-build.lock"
flock 9

# Do not bake an unrelated workspace or Conda Python path into setup scripts.
unset AMENT_PREFIX_PATH CMAKE_PREFIX_PATH COLCON_PREFIX_PATH PYTHONPATH LD_LIBRARY_PATH
source /opt/ros/humble/setup.bash
cd "$interface_cache"
/usr/bin/python3 /usr/bin/colcon --log-base "$interface_cache/log" build \
    --base-paths "$root/robot_ws/src/fishbot_interfaces" "$root/robot_ws/src/fanmao_interfaces" \
    --build-base "$interface_cache/build/$source_key" \
    --install-base "$interface_install" --merge-install --executor sequential \
    --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3 -DPYTHON_EXECUTABLE=/usr/bin/python3
source "$interface_install/local_setup.bash"
/usr/bin/python3 "$root/tools/check-interfaces.py" --installed "$interface_install"
echo "接口构建完成：$interface_install"
echo "构建日志：$interface_cache/log；重启客户端后加载新接口。"
