#!/usr/bin/env bash
# Local fake cameras/uploads and isolated supervisor; no physical devices.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1
exec /usr/bin/python3 -m unittest discover -s "$root/tests/integration" -p 'test_*runtime.py' -v
