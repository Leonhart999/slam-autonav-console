#!/usr/bin/env bash
# Saved inspection records can be viewed with the robot and ROS offline.
set -eo pipefail
fanmao_photo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PYTHONPATH="$fanmao_photo_root/robot_ws/src/fanmao_inspection${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m fanmao_inspection.photo_browser
