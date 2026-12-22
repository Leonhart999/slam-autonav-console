#!/usr/bin/env bash
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
source /opt/ros/humble/setup.bash
test_dir=$(mktemp -d /tmp/fanmao-route-stability-XXXXXX)
trap 'rm -rf -- "$test_dir"' EXIT
g++ -std=c++17 "$root/scripts/navigation/test_route_stability.cpp" \
    -I/opt/ros/humble/include -L/opt/ros/humble/lib \
    -Wl,-rpath,/opt/ros/humble/lib -lbehaviortree_cpp_v3 -ldl -pthread \
    -o "$test_dir/test_route_stability"
"$test_dir/test_route_stability" /opt/ros/humble "$root"
