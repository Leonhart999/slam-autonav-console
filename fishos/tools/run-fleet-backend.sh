#!/usr/bin/env bash
# Explicit vehicle configuration is restored after the legacy workspace env.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=${FISHBOT_DESKTOP_WS:?missing vehicle workspace}
[[ -f "$workspace/bin/env.sh" ]] || { echo '车辆底盘工作区未安装' >&2; exit 1; }
source "$workspace/bin/env.sh"
source "$root/tools/runtime-env.sh"
export FISHBOT_DOMAIN_ID=${FANMAO_FLEET_DOMAIN:?}
export ROS_DOMAIN_ID=$FISHBOT_DOMAIN_ID
export FISHBOT_AGENT_PORT=${FANMAO_FLEET_AGENT_PORT:?}
export FISHBOT_LIDAR_PORT=${FANMAO_FLEET_LIDAR_PORT:?}
export FISHBOT_ROBOT_IP=${FANMAO_FLEET_ROBOT_IP:?}
export FISHBOT_LIDAR_IP=${FANMAO_FLEET_LIDAR_IP:?}
export FISHBOT_CAMERA_IP=''
mkdir -p -- "$(dirname -- "$FANMAO_CAMERA_SOCKET")"
exec /usr/bin/python3 -u -m fanmao_bringup.supervisor --workspace "$workspace"
