#!/usr/bin/env bash
# Source this file. Do not use set -e/-u here: preserve the caller's shell options.
if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    printf '请使用 source 加载：source %q\n' "$0" >&2
    exit 1
fi
if [[ -n ${ROS_DISTRO:-} && ${ROS_DISTRO:-} != humble ]]; then
    printf '当前已加载 %s，请在新终端加载 Humble 环境。\n' "$ROS_DISTRO" >&2
    return 1
fi
_fishbot_ws=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd) || return 1
source "$_fishbot_ws/bin/config.sh" || return 1
# ROS setup scripts may reference unset variables; restore nounset afterward.
_fishbot_nounset=false
case $- in *u*) _fishbot_nounset=true; set +u ;; esac
_fishbot_source_status=0
source "$FISHBOT_ROS_PREFIX/setup.bash" || _fishbot_source_status=$?
if (( _fishbot_source_status == 0 )); then
    source "$_fishbot_ws/install/local_setup.bash" || _fishbot_source_status=$?
fi
if $_fishbot_nounset; then set -u; fi
if (( _fishbot_source_status != 0 )); then
    printf 'ROS 或 Agent 工作区加载失败，请重新运行安装脚本。\n' >&2
    return 1
fi
export CMAKE_PREFIX_PATH="$_fishbot_ws/deps${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"
export LD_LIBRARY_PATH="$_fishbot_ws/deps/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ROS_DOMAIN_ID="$FISHBOT_DOMAIN_ID"
export ROS_LOCALHOST_ONLY=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export NO_PROXY="${NO_PROXY:+$NO_PROXY,}localhost,127.0.0.1,::1"
export no_proxy="$NO_PROXY"
unset _fishbot_ws _fishbot_nounset _fishbot_source_status
