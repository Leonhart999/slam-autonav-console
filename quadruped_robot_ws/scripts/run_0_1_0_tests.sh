#!/usr/bin/env bash
set -eo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${workspace_dir}"

source /opt/ros/humble/setup.bash
set -u
export PYTHONWARNINGS="ignore:1.12.1-git20200711.33e2d80-dfsg1-0.6 is an invalid version"
python3 scripts/check_version.py
colcon build --symlink-install
set +u
source install/setup.bash
set -u
colcon test --event-handlers console_cohesion+ --return-code-on-test-failure
colcon test-result --verbose
ros2 run quadruped_tests preflight
ros2 run quadruped_tests scenario_runner \
  --scenario-directory scenarios \
  --output-directory results/0.1.0
