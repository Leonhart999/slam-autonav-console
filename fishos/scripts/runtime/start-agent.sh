#!/usr/bin/env bash
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then
    printf '请直接执行 start-agent.sh，不要 source。\n' >&2
    return 1
fi
set -eo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
if [[ -n $(ss -H -lun "sport = :$FISHBOT_AGENT_PORT") ]]; then
    printf 'UDP %s 已占用。请检查现有程序，不会启动第二个 Agent。\n' "$FISHBOT_AGENT_PORT" >&2
    ss -lunp "sport = :$FISHBOT_AGENT_PORT"
    exit 1
fi
printf '启动 UDP Agent：端口 %s，Domain %s。Ctrl+C 停止。\n' "$FISHBOT_AGENT_PORT" "$ROS_DOMAIN_ID"
exec ros2 run micro_ros_agent micro_ros_agent udp4 --port "$FISHBOT_AGENT_PORT" -v4
