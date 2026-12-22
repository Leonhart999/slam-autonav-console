#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=${FISHBOT_DESKTOP_WS:-$HOME/fishbot_ws}
if [[ ! -f "$workspace/bin/env.sh" ]]; then
    echo "找不到 $workspace/bin/env.sh；请先安装 FishBot，或设置 FISHBOT_DESKTOP_WS。" >&2
    exit 1
fi
source "$workspace/bin/env.sh"
source "$root/tools/runtime-env.sh"
export FISHBOT_ROBOT_IP FISHBOT_LIDAR_IP FISHBOT_CAMERA_IP FISHBOT_AGENT_PORT FISHBOT_DOMAIN_ID FISHBOT_BATTERY_TOPIC
exec /usr/bin/python3 -u -m fanmao_bringup.supervisor --workspace "$workspace" "$@"
