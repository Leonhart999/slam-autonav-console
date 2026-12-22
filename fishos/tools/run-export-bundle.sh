#!/usr/bin/env bash
# Export local diagnostics and saved inspection reports without ROS or device access.
set -eo pipefail
fanmao_export_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PYTHONPATH="$fanmao_export_root/robot_ws/src/fanmao_inspection${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m fanmao_inspection.export_bundle
