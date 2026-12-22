#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$root/tools/runtime-env.sh"
cd "$root"
export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1
python3 tools/check-interfaces.py
bash "$root/tools/test-python.sh"
bash "$root/tools/test-runtime.sh"
/usr/bin/python3 -m unittest discover -s "$root/tests/integration" -p test_filter_masks.py -v
/usr/bin/python3 -m unittest discover -s "$root/tests/integration" -p test_interface_build.py -v
