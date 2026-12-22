#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1
exec /usr/bin/python3 "$root/tests/integration/test_mapping_integration.py"
