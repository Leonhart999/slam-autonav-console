#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=${FISHBOT_DESKTOP_WS:-$HOME/fishbot_ws}
if [[ -f "$workspace/bin/env.sh" ]]; then source "$workspace/bin/env.sh"; fi
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=${FISHBOT_DOMAIN_ID:-${ROS_DOMAIN_ID:-0}}
export PYTHONUNBUFFERED=1 RCUTILS_LOGGING_USE_STDOUT=0
if [[ $1 == record ]]; then
    shift
    exec ros2 bag record --include-hidden-topics --storage sqlite3 --storage-preset-profile resilient --max-bag-size 268435456 --qos-profile-overrides-path "$root/config/bag-qos.yaml" -o "$1" /scan /fishos/scan_navigation /fishos/scan_localization /odom /tf /tf_static /map /amcl_pose /plan /lookahead_collision_arc /fishos/cmd_vel_nav /cmd_vel /rosout /battery_state /navigate_to_pose/_action/status
fi
# Offline Reader only: never creates a ROS node or publishes messages.
exec /usr/bin/python3 -m fanmao_device.bag_reader "$@"
