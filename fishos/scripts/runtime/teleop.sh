#!/usr/bin/env bash
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then
    printf '请直接执行 teleop.sh，不要 source。\n' >&2
    return 1
fi
set -eo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
printf '请先完成通信验收并架空驱动轮。按 k 停车，确认停止后再退出。\n'
exec ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args -p speed:=0.05 -p turn:=0.3 -p stamped:=false
