#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1
export FASTRTPS_DEFAULT_PROFILES_FILE="$root/tests/integration/test_udp.xml"
bash "$root/scripts/navigation/test_route_stability.sh"
source "$root/scripts/navigation/load-planner.sh"
"$planner_cache/build/test_exact_goal"
bash "$root/tools/test-python.sh" fanmao_bringup test_process_recovery.py
bash "$root/tools/test-python.sh" fanmao_navigation
/usr/bin/python3 -m unittest discover -s "$root/tests/integration" -p test_cruise_runtime.py -v
/usr/bin/python3 -m unittest discover -s "$root/tests/integration" -p test_filter_masks.py -v
exec /usr/bin/python3 "$root/tests/integration/test_navigation_integration.py"
