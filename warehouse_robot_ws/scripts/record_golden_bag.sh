#!/usr/bin/env bash
set -eo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
workspace_dir="$(cd "${script_dir}/.." && pwd)"
output_dir="${1:-${workspace_dir}/bags/golden/localization_safety}"

if [[ -e "${output_dir}" ]]; then
  echo "Refusing to overwrite existing bag: ${output_dir}" >&2
  exit 2
fi

if [[ -f /opt/ros/humble/setup.bash ]]; then
  source /opt/ros/humble/setup.bash
fi
if [[ -f "${workspace_dir}/install/setup.bash" ]]; then
  source "${workspace_dir}/install/setup.bash"
fi
set -u

echo "Recording the 0.3.0 golden localization/safety topic set."
echo "Press Ctrl-C after the required evidence window has completed."
ros2 bag record --storage sqlite3 --output "${output_dir}" \
  /map /tf /tf_static /odom /scan /battery_state \
  /warehouse/localization_status /warehouse/safety_status \
  /warehouse/mission_status /warehouse/mission_metrics \
  /simulation/scenario_state /simulation/collision_count
