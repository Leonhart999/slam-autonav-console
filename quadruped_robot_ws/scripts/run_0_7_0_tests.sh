#!/usr/bin/env bash
set -eo pipefail

workspace_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${workspace_dir}"

source /opt/ros/humble/setup.bash
set -u
export PYTHONWARNINGS="ignore:1.12.1-git20200711.33e2d80-dfsg1-0.6 is an invalid version"
python3 scripts/check_version.py
xacro src/quadruped_description/urdf/quadruped.urdf.xacro \
  sim_gazebo:=true \
  controllers_file:="${workspace_dir}/src/quadruped_gazebo/config/controllers.yaml" \
  > /tmp/quadruped_0_7_0.urdf
check_urdf /tmp/quadruped_0_7_0.urdf
gz sdf -k src/quadruped_gazebo/worlds/terrain_lab.world
colcon build --symlink-install
set +u
source install/setup.bash
set -u
colcon test --event-handlers console_cohesion+ --return-code-on-test-failure
colcon test-result --verbose
ros2 run quadruped_tests preflight
ros2 run quadruped_tests scenario_runner \
  --scenario-directory scenarios \
  --output-directory results/0.7.0
