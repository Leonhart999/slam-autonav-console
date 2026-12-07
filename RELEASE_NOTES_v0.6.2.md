# SLAM and AutoNav Console v0.6.2

## Highlights

- Goals and initial poses are bound to the active navigation instance. Replacing a goal or restarting navigation no longer lets a stale command affect the new run.
- Emergency stop blocks new mission dispatch and sends zero velocity before archiving the task. This is a software stop, not a replacement for a hardware emergency stop.
- GLIM map saving streams point clouds and publishes completed maps without overwriting existing ones. A failed run-record update now produces a warning instead of asking the operator to retry a successful save.
- Built-in two-floor office Gazebo scene with distinct L1/L2 geometry and a static `lift_1` shaft.
- Reproducible L1/L2 waypoint routes and an offline demo bundle generator.
- Consistent `0.6.2` version metadata across the runtime console, ROS packages, Python distributions, and frontend package.
- Stronger FAST-LIO installation checks: an existing checkout must contain the pinned thesis patch markers.

## Scope of the two-floor feature

The two-floor scene is released as a static scene preview and layered mapping example. The current browser workflow starts the L1 route. The L2 route and the generated `demo_bundle.json` are available for offline inspection and further development.

This release does not claim cross-floor navigation. It does not include elevator control, floor-transition actions, floor-map switching, multi-floor localization, or RMF scheduling. The `lift_1` object is static geometry plus metadata.

## Installation

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone --branch v0.6.2 https://github.com/Leonhart999/slam-autonav-console.git
bash slam-autonav-console/robot_console/install/install.sh
bash slam-autonav-console/robot_console/install/start_console.sh
```

For mainland China mirrors, add `--cn`. The installer requires Ubuntu 22.04 x86_64 with ROS 2 Humble and installs or builds the workspace dependencies described in `robot_console/README.md`.

## Verification

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
cd ~/ros2_ws/src/slam-autonav-console
ROS2_WS=~/ros2_ws bash robot_console/install/check.sh
bash robot_console/install/dev_check.sh --all
```

To regenerate the scene and offline bundle from source:

```bash
python3 sim_robot/tools/make_two_floor_world.py
python3 sim_robot/tools/make_two_floor_world.py --export-demo /tmp/two-floor-demo
```

## Upgrade notes

- After checking out this release, run `bash robot_console/install/install.sh --rebuild-web` from the repository root. Without the flag, the installer keeps an existing frontend build.
- The installer checks an existing `$ROS2_WS/src/FAST_LIO` for the expected patch markers. If the check fails, move the checkout outside the workspace to preserve any local changes, then rerun the installer; alternatively, apply the release patch to a clean copy of the pinned source.
- Existing maps and run records remain under `~/robot_console_data` unless your user configuration points elsewhere.

## Known limitations

- The two-floor office has static geometry and lift metadata only; there is no elevator controller or cross-floor navigation.
- The planar loop back-end is intended for approximately horizontal single-floor environments and should not be used to optimize a multi-floor trajectory.
- Gazebo Fuel warehouse models and optional SLABIM assets are downloaded locally and are not included in the repository.

## Files in this release

- `CHANGELOG.md`
- `sim_robot/worlds/two_floor_office.sdf`
- `sim_robot/config/route_two_floor_L1.yaml`
- `sim_robot/config/route_two_floor_L2.yaml`
- `sim_robot/tools/make_two_floor_world.py`
- Updated package and runtime version metadata
