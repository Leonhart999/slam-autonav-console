# Changelog

All notable changes to this project are documented here.

## [0.6.4] - 2026-12-10

### Fixed

- Rebuilt the frontends of the built-in plugins (AI assistant, bag converter, dynamic object removal, ground segmentation, eye-care theme), so the polished text of v0.6.3 now also shows on the plugin pages.

## [0.6.3] - 2026-12-09

### Changed

- Rewrote the explanatory text of the console in plainer, shorter wording: tooltips, hints, confirmation dialogs, empty states and descriptions on the Mapping, Playback, Maps, Navigation, Evaluation and Settings pages, in the SLAM parameter, loop optimization, regenerate 2D, batch, sensor profile, map editing and map import dialogs, in the built-in plugins and in the process, scene and SLAM configuration descriptions. Chinese and English texts were updated together.
- Removed internal script and file names and thesis-specific wording from user-facing text.
- Batch experiment texts now say "run" for one repetition.
- Corrected the Playback process description: the bag, rate and topics are chosen on the Playback page.

## [0.6.2] - 2026-12-07

### Added

- Added the built-in `two_floor_office` Gazebo scene with distinct L1/L2 geometry, a static `lift_1` shaft, and reproducible L1/L2 waypoint route files.
- Added `sim_robot/tools/make_two_floor_world.py` to regenerate the scene, route files, and an offline layered demo bundle containing floor-specific map grids and lift metadata.
- Installed the scene generator under the `sim_robot` package share directory so an installed workspace retains the reproducibility tool.

### Changed

- Unified the release version across the runtime console, ROS package metadata, Python distributions, and web package metadata at `0.6.2`.
- The two-floor preset is documented as a scene preview and layered mapping example. The current web workflow starts the L1 route only; it does not provide runtime lift control, cross-floor localization, or automatic floor-map switching.
- The installer now rejects an existing FAST-LIO checkout unless the pinned thesis patch markers are present, and the post-install check reports the same markers.

### Fixed

- Bind goals, waypoints, and initial poses to the active navigation instance. Late action callbacks from a replaced goal no longer affect its replacement.
- Block new mission dispatch during emergency stop, send zero velocity before archiving, and keep stopping processes even if another stop step fails.
- Stream GLIM point clouds when saving large maps and publish the completed map without overwriting an existing one. If only the run-record update fails, the UI reports that the map was saved.
- Prevent Gazebo and bag playback from starting over each other. Freeze mission timing when the simulation clock is paused.

### Validation

- Run the complete checks after sourcing ROS 2 Humble and the candidate workspace:

  ```bash
  source /opt/ros/humble/setup.bash
  source ~/ros2_ws/install/setup.bash
  cd ~/ros2_ws/src/slam-autonav-console
  ROS2_WS=~/ros2_ws bash robot_console/install/check.sh
  bash robot_console/install/dev_check.sh --all
  ```

- For a fresh install, run `bash robot_console/install/install.sh`; the installer builds the ROS packages and web frontend before executing the self-check.
- The release candidate was exercised with the isolated office FAST-LIO mapping, map save, navigation, and evaluation flow. The two-floor scene remains a static multi-level preview; it is not a cross-floor navigation implementation.

### Known limitations

- The two-floor office has static geometry and lift metadata only. There is no elevator controller, floor transition action, multi-floor map server, or scheduler integration.
- A route file for L2 is shipped for offline inspection and regeneration, but the web preset deliberately selects L1 so that the existing single-floor mapping pipeline is not presented as multi-floor navigation.
- The planar loop back-end assumes an approximately horizontal single-floor environment and must not be used as a cross-floor optimizer.
- Gazebo Fuel warehouse models and optional SLABIM building assets are downloaded locally because their licenses or distribution terms do not allow shipping them in this repository.

[0.6.2]: https://github.com/Leonhart999/slam-autonav-console/releases/tag/v0.6.2
