#!/usr/bin/env bash
# Offline archive service: no ROS environment or hardware processes.
set -eo pipefail
fanmao_backup_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PYTHONPATH="$fanmao_backup_root/robot_ws/src/fanmao_navigation${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m fanmao_navigation.backup "$@"
