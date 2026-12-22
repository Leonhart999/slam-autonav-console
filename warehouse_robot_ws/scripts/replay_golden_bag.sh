#!/usr/bin/env bash
set -eo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
workspace_dir="$(cd "${script_dir}/.." && pwd)"
bag_dir="${1:-${workspace_dir}/bags/golden/localization_safety}"

if [[ ! -f "${bag_dir}/metadata.yaml" ]]; then
  echo "Golden bag metadata not found: ${bag_dir}/metadata.yaml" >&2
  exit 2
fi

if [[ -f /opt/ros/humble/setup.bash ]]; then
  source /opt/ros/humble/setup.bash
fi
if [[ -f "${workspace_dir}/install/setup.bash" ]]; then
  source "${workspace_dir}/install/setup.bash"
fi
set -u
ros2 bag play "${bag_dir}"
