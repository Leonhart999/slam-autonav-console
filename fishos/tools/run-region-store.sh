#!/usr/bin/env bash
# Offline map editing needs Python + Pillow + YAML, not a ROS installation.
set -eo pipefail
fanmao_region_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PYTHONPATH="$fanmao_region_root/robot_ws/src/fanmao_navigation${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m fanmao_navigation.region_store "$@"
