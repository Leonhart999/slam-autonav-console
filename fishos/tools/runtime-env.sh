#!/usr/bin/env bash
# Source this file; source checkout and colcon installation share package names.
fanmao_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export FANMAO_RUNTIME_ROOT="$fanmao_root"
source /opt/ros/humble/setup.bash || return 1
if [[ -f "$fanmao_root/robot_ws/install/local_setup.bash" ]]; then
    source "$fanmao_root/robot_ws/install/local_setup.bash" || return 1
fi

# Select exactly one declared interface installation. Never accept an older
# FishBotConfig merely because another workspace put it on PYTHONPATH.
fanmao_workspace_install="$fanmao_root/robot_ws/install"
if [[ -n ${FANMAO_INTERFACE_INSTALL:-} ]]; then
    fanmao_interface_install="$FANMAO_INTERFACE_INSTALL"
elif [[ -f "$fanmao_workspace_install/local_setup.bash" ]] && \
    { [[ -f "$fanmao_workspace_install/share/fishbot_interfaces/package.xml" ]] ||
      [[ -f "$fanmao_workspace_install/fishbot_interfaces/share/fishbot_interfaces/package.xml" ]]; } && \
    { [[ -f "$fanmao_workspace_install/share/fanmao_interfaces/package.xml" ]] ||
      [[ -f "$fanmao_workspace_install/fanmao_interfaces/share/fanmao_interfaces/package.xml" ]]; }; then
    fanmao_interface_install="$fanmao_workspace_install"
else
    fanmao_interface_install="${XDG_DATA_HOME:-$HOME/.local/share}/fanmao/ros-interfaces/install"
fi
fanmao_interface_install=$(/usr/bin/python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).expanduser().resolve())' \
    "$fanmao_interface_install") || return 1
unset FANMAO_LOADED_INTERFACE_INSTALL
if [[ ! -f "$fanmao_interface_install/local_setup.bash" ]]; then
    echo "缺少接口安装：$fanmao_interface_install；请运行 tools/build-interfaces.sh 或 tools/build-robot.sh。" >&2
    return 1
fi
# Colcon skips existing path entries instead of moving them to the front.
# Remove only the selected prefix's entries before reloading, so a previously
# sourced explicit overlay still wins over the workspace loaded above.
fanmao_interface_environment=$(/usr/bin/python3 - "$fanmao_interface_install" <<'PY'
import os
from pathlib import Path
import shlex
import sys
prefix = Path(sys.argv[1])
for name in ('AMENT_PREFIX_PATH', 'COLCON_PREFIX_PATH', 'CMAKE_PREFIX_PATH',
             'PYTHONPATH', 'LD_LIBRARY_PATH', 'PATH', 'PKG_CONFIG_PATH',
             'CPATH', 'LIBRARY_PATH', 'ROS_PACKAGE_PATH'):
    if name in os.environ:
        remaining = [entry for entry in os.environ[name].split(os.pathsep)
                     if not entry or not Path(entry).resolve().is_relative_to(prefix)]
        print(f'export {name}={shlex.quote(os.pathsep.join(remaining))}')
PY
) || return 1
eval "$fanmao_interface_environment"
unset fanmao_interface_environment
source "$fanmao_interface_install/local_setup.bash" || return 1
# The backend's stdout is reserved for JSON-lines; diagnostics belong on stderr.
if ! /usr/bin/python3 "$fanmao_root/tools/check-interfaces.py" --installed "$fanmao_interface_install" >&2; then
    echo '接口加载失败；请重新构建所选接口并重启客户端。' >&2
    return 1
fi
export FANMAO_LOADED_INTERFACE_INSTALL="$fanmao_interface_install"
if [[ -d "$fanmao_root/robot_ws/src" ]]; then
    for fanmao_package in "$fanmao_root"/robot_ws/src/fanmao_*; do
        if [[ -f "$fanmao_package/${fanmao_package##*/}/__init__.py" ]]; then
            export PYTHONPATH="$fanmao_package${PYTHONPATH:+:$PYTHONPATH}"
        fi
    done
fi
unset fanmao_package fanmao_workspace_install fanmao_interface_install
