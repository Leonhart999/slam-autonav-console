#!/usr/bin/env bash
# Source this file after ROS setup. Build once per source revision, outside Git.
planner_source="$root/scripts/navigation/exact_goal_planner"
if [[ ! -d "$planner_source" ]]; then
    ros2 pkg prefix fanmao_exact_goal_planner >/dev/null || return 1
    return 0
fi
planner_key=$(printf '%s' "$root" | sha256sum | cut -c1-12)
planner_signature=$(sha256sum "$planner_source"/* | sha256sum | cut -d' ' -f1)
# Keep each revision's library separate: never overwrite a .so mapped by an
# existing navigation session while preparing the next source revision.
planner_cache="$HOME/.cache/fanmao/exact-goal-planner-$planner_key-${planner_signature:0:12}"
mkdir -p "$planner_cache"
exec {planner_lock}>"$planner_cache/build.lock"
flock "$planner_lock"
if [[ ! -f "$planner_cache/signature" || $(cat "$planner_cache/signature") != "$planner_signature" || ! -f "$planner_cache/install/lib/libfanmao_exact_goal_planner.so" ]]; then
    cmake -S "$planner_source" -B "$planner_cache/build" \
        -DCMAKE_INSTALL_PREFIX="$planner_cache/install" -DCMAKE_BUILD_TYPE=Release \
        -DPython3_EXECUTABLE=/usr/bin/python3
    cmake --build "$planner_cache/build" --parallel 2
    cmake --install "$planner_cache/build"
    printf '%s' "$planner_signature" > "$planner_cache/signature"
fi
flock -u "$planner_lock"
exec {planner_lock}>&-
source "$planner_cache/install/share/fanmao_exact_goal_planner/local_setup.bash"
