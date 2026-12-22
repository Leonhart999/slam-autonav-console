#!/usr/bin/env bash
# Source this helper from an installer. Keep system rosdep configuration intact.
prepare_bundled_rosdep() {
    local bundle_root=$1 cache
    cache=$(/usr/bin/python3 "$bundle_root/tools/vendor-bundle.py" rosdep-root) || return
    /usr/bin/python3 "$bundle_root/tools/vendor-bundle.py" rosdep "$cache" || return
    export ROSDEP_SOURCE_PATH="$cache/sources.list.d"
    export ROSDISTRO_INDEX_URL
    ROSDISTRO_INDEX_URL=$(/usr/bin/python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).absolute().as_uri())' "$cache/index-v4.yaml") || return
    export ROS_HOME="$cache/ros-home"
}
