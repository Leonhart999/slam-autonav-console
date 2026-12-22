#!/usr/bin/env bash
# 启动合并工程 slam-autonav-console（控制台后端 + 工程内 fishos 实车适配层 + 割草仿真 + 仓储仿真）
# 用法：bash slam-autonav-console/start-console.sh
set -eo pipefail
source /opt/ros/humble/setup.bash
source "$HOME/ros2_ws/install/setup.bash"
script_path="$(readlink -f -- "${BASH_SOURCE[0]}")"
project_dir="$(cd -- "$(dirname -- "$script_path")" && pwd)"
# 割草机器人仿真工作空间（独立 ROS_DOMAIN_ID=93，由 console.yaml 的 mower 配置注入）
export MOWER_WS="${MOWER_WS:-$project_dir/lawn_mower_ws}"
if [ -f "$MOWER_WS/install/setup.bash" ]; then
  source "$MOWER_WS/install/setup.bash"
fi
# 仓储机器人仿真工作空间（独立 ROS_DOMAIN_ID=94，由 console.yaml 的 warehouse 配置注入）
export WAREHOUSE_WS="${WAREHOUSE_WS:-$project_dir/warehouse_robot_ws}"
if [ -f "$WAREHOUSE_WS/install/setup.bash" ]; then
  source "$WAREHOUSE_WS/install/setup.bash"
fi
# 四足机器狗仿真工作空间（独立 ROS_DOMAIN_ID=95，由 console.yaml 的 quadruped 配置注入）
export QUADRUPED_WS="${QUADRUPED_WS:-$project_dir/quadruped_robot_ws}"
if [ -f "$QUADRUPED_WS/install/setup.bash" ]; then
  source "$QUADRUPED_WS/install/setup.bash"
fi
cd "$project_dir/robot_console"
export ROBOT_CONSOLE_USER_CONFIG="${ROBOT_CONSOLE_USER_CONFIG:-$HOME/.config/robot_console/console.yaml}"
export FISHOS_ROOT="${FISHOS_ROOT:-$project_dir/fishos}"
export PYTHONPATH=".:${PYTHONPATH:-}"
exec "${ROBOT_CONSOLE_PYTHON:-$HOME/venvs/console/bin/python}" -u -m robot_console.main --config config/console.yaml
