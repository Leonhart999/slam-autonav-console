#!/usr/bin/env bash
set -eo pipefail
cd /home/zack/worksuite/robotic/examples/quadruped_robot_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
exec python3 results/0.8.0-verification-20261011-eJYgM0/run_profiles.py
