# Changelog

All notable changes to this project are documented here.

## [0.9.1] - 2026-12-21

### Added

- Warehouse simulation 3D live digital twin (`WarehouseMapCanvas`): epoxy floor with aisle markings, perimeter walls,
  6 pallet-racking groups, 5 work stations, 3D AMR/forklift/pedestrian models, LiDAR scan rays and points, global/local
  paths, trajectory, odometry drift ghost and scenario hazard barriers.
- Camera modes **Follow / Free / Top** with layer toggles (Scan / Path / Trail / Odom / Grid), zoom, reset view and
  expand/restore panel; the same toolbar is available on the warehouse overview, mission and fault injection pages.

### Changed

- Version bumped to 0.9.1 (`robot_console`, web, desktop, `robot_console/package.xml`).

## [0.8.0] - 2026-12-20

### Added

- Merged the lawn mower ROS 2 simulation workspace (`lawn_mower_ws`, v0.5.0) into the project and added a numbered **割草仿真** group to the console sidebar with eight pages:
  `01 割草仿真` (SIL start/stop and live status), `02 割草任务` (coverage planning, mission control, 2D lawn preview),
  `03 场景库` (scenario library and evidence), `04 故障注入`, `05 可靠性测试`, `06 压力测试`,
  `07 性能测试` and `08 异常场景仿真`.
- Backend mower service (`robot_console/mower_service.py`, `mower_routes.py`, `mower_ros.py`): isolated ROS domain (93),
  ProcessManager-managed `mower_sil` stack (`stacks.yaml`), live status aggregation, mission Action/Service control,
  timed fault windows with auto recovery, audit log, persisted test jobs and evidence download.
- Fault injection: sensor stream switches, dynamic obstacles, safety interlocks with confirmation, localization drift/jump
  and perception blindness/phantom obstacles; reliability runs (pass rate, duration distribution, failure streaks),
  stress tests (obstacle storm, sensor storm, mission cycle, mixed) and performance tests (mission KPIs, resources, topic rates).
- Mower workspace v0.5.0: localization fault service `/mower/faults/set_localization`, perception fault service
  `/mower/faults/set_perception`, `/mower/ground_truth`, `/mower/contact`, `scenarios/abnormal/` abnormal scenario library,
  and new scenario events (`set_localization_fault`, `set_perception_fault`, `set_rtk`, `set_estop`, `set_bumper`, `set_tilted`, `reset_safety`).
- Desktop package bundles `lawn_mower_ws` runtime (`resources/runtime/lawn_mower_ws`) and sources its overlay in the backend launcher.

### Changed

- Version bumped to 0.8.0 (`robot_console`, web, desktop, `sim_robot`, `lidar_nav`).

## [0.7.0] - 2026-12-13

### Added

- Adjust the maximum speed of an automated waypoint run on the Mapping page before or during the run. Mapping batches start with the configured default.
- Included the Windows launcher, installer sources and release build workflow in the tagged source tree. The installer supports download mirrors with a direct GitHub fallback.

### Changed

- Separated mapping, simulation and navigation services from HTTP routes. Split plugin management and settings into smaller modules while retaining the existing entry points. See [Backend layout](robot_console/docs/backend-layout.md).
- Only the AI assistant and Hello example are bundled. Install Bag converter, Dynamic object removal, Ground segmentation and Eye-care UI from the plugin market. Restart the console to apply plugin updates.
- The installer now rebuilds the web interface when build inputs change instead of assuming an existing build is current.

### Fixed

- Coordinate emergency stop, manual commands and batches so canceled work cannot start late. Clean up child processes and retire navigation sessions even when no browser is polling.
- Publish completed maps without overwriting existing maps. Report recording and scan retention errors separately from the map save result.
- Keep sensor observations specific to each recording and protect malformed configuration files from accidental overwrites.
- Keep running plugins on one version across backend, UI and workers. Preserve actual job status on write failures and reject non-boolean assistant approvals.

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
