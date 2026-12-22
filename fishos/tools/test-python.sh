#!/usr/bin/env bash
# Package unit tests; source checkout imports the canonical Python packages.
# Usage: test-python.sh [all|fanmao_package] [test_file_pattern]
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$root/tools/runtime-env.sh"
export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1
package="${1:-all}"
pattern="${2:-test_*.py}"
found=false
for suite in "$root"/robot_ws/src/fanmao_*/test; do
    [[ -d "$suite" ]] || continue
    name=$(basename "$(dirname "$suite")")
    [[ "$package" == all || "$package" == "$name" ]] || continue
    compgen -G "$suite/$pattern" > /dev/null || continue
    found=true
    /usr/bin/python3 -m unittest discover -s "$suite" -p "$pattern" -v
done
if [[ "$found" != true ]]; then
    printf 'No Python tests matched package %s and pattern %s\n' "$package" "$pattern" >&2
    exit 2
fi
