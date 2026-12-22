#!/usr/bin/env bash
set -e
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ! -f /opt/ros/humble/setup.bash ]]; then
    echo '需要先安装 ROS 2 Humble。' >&2
    exit 1
fi
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
export ROS_LOCALHOST_ONLY=0
exec /usr/bin/python3 "$root/scripts/localization/relocalize.py" "$@"
