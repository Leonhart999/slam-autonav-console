#!/usr/bin/env bash
# Read-only ROS graph worker. Never launches drivers, Agent or navigation.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=${FISHBOT_DESKTOP_WS:-$HOME/fishbot_ws}
if [[ -f "$workspace/bin/env.sh" ]]; then source "$workspace/bin/env.sh"; fi
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=${FISHBOT_DOMAIN_ID:-${ROS_DOMAIN_ID:-0}}
export RCUTILS_LOGGING_USE_STDOUT=0 PYTHONUNBUFFERED=1
exec /usr/bin/python3 -u -m fanmao_device.monitor
