#!/usr/bin/env bash
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then
    printf '请直接执行 stop.sh，不要 source。\n' >&2
    return 1
fi
set -eo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
printf '请先停止其他速度发布程序。即将发布 10 次零速度；请目视确认停车。\n'
exec ros2 topic pub --times 10 --rate 10 /cmd_vel geometry_msgs/msg/Twist \
    '{linear: {x: 0.0}, angular: {z: 0.0}}'
