<p align="center"><img src="robot_console/web/public/favicon.svg" width="88" height="88" alt=""></p>

<h1 align="center">SLAM and AutoNav Console</h1>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center">
  <a href="https://docs.ros.org/en/humble/"><img src="https://img.shields.io/badge/ROS_2-Humble-22314e" alt="ROS 2 Humble"></a>
  <a href="#quick-start"><img src="https://img.shields.io/badge/Gazebo-Fortress-0369a1" alt="Gazebo Fortress"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b" alt="MIT License"></a>
</p>

<p align="center"><strong>Map with LiDAR, test Nav2 navigation, and compare trajectory errors in your browser</strong></p>

<p align="center">FAST-LIO2 / GLIM mapping · rosbag2 playback · 2D / 3D map inspection · evo trajectory evaluation</p>

<p align="center"><a href="https://github.com/Leonhart999/slam-autonav-console/releases/latest">Latest release</a> · <a href="#quick-start">Installation guide</a> · <a href="https://github.com/Leonhart999/slam-console-plugins">Plugin catalog</a></p>

<p align="center"><strong><a href="https://leonhart999.github.io/slam-autonav-console/console/">Preview the console →</a> · <a href="https://leonhart999.github.io/slam-autonav-console/">Replay the warehouse run →</a></strong></p>

This repository hosts the **console core**: closed-loop Nav2 navigation runs in Gazebo Fortress (maps built from real-robot bags can be bound to an existing world or have wall worlds generated automatically from their saved 2D grids), while real-robot datasets run through rosbag2 playback, browser-based sensor probing, offline planar loop optimization, and `evo` trajectory evaluation. The interface supports **Chinese / English**, **light / dark / follow system / plugin-extensible themes**, and an **independently updated GitHub plugin catalog** ([`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins)). Built for the bachelor thesis *LiDAR-Based SLAM Mapping and Autonomous Navigation for Mobile Robots* (Harbin Engineering University).

- **[Live warehouse replay](https://leonhart999.github.io/slam-autonav-console/)**: loads the final saved 3D point-cloud map from a recorded 230 m FAST-LIO2 mapping run in the simulated warehouse and replays the robot pose, trajectory, and APE curve over time in your browser.
- **[Read-only console preview](https://leonhart999.github.io/slam-autonav-console/console/)**: click through the console pages, saved 2D/3D maps, Gazebo navigation runs, `evo` charts, and the plugin market catalog with no ROS 2 backend. The preview is a static snapshot (plugin frontends and backend settings APIs are unavailable in static preview); launching stacks, saving maps, or installing plugins requires a local installation.

[![Video tour cover](robot_console/docs/images/video_cover.jpg)](https://www.bilibili.com/video/BV1wm4v6GEQq)

*Video tour (2:19, [watch on Bilibili](https://www.bilibili.com/video/BV1wm4v6GEQq) or [download the MP4](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.1.0/slam-autonav-console_tour.mp4), 49 MB): mapping the office world with FAST-LIO2, saving the map, a three-waypoint Nav2 mission in the warehouse, and reviewing results on the Monitor and Evaluation pages. Captions in Chinese and English.*

![Navigation page](robot_console/docs/images/navigation.png)

## Table of Contents

- [Core Pages](#core-pages)
- [Core Feature Showcase](#core-feature-showcase)
  - [1. Live 3D Mapping & Batch SLAM Experiments](#1-live-3d-mapping--batch-slam-experiments)
  - [2. Real-Robot rosbag2 Playback & Browser Sensor Setup](#2-real-robot-rosbag2-playback--browser-sensor-setup)
  - [3. Offline Planar Loop Optimization in the Maps Page](#3-offline-planar-loop-optimization-in-the-maps-page)
  - [4. Closed-Loop Nav2 Navigation & Multi-Planner/Controller Benchmarking](#4-closed-loop-nav2-navigation--multi-plannercontroller-benchmarking)
- [Plugins & Related Repositories](#plugins--related-repositories)
- [Typical Workflows](#typical-workflows)
- [How It Works](#how-it-works)
- [Quick Start](#quick-start)
- [Optional Parts & Configuration](#optional-parts--configuration)
- [Repository Layout](#repository-layout)
- [Limitations](#limitations)
- [Release Notes](#release-notes)
- [Third-Party Components](#third-party-components)
- [License](#license)

## Core Pages

| Page | Capabilities |
|---|---|
| **01 Mapping** | Launch built-in worlds (`office`, `warehouse`, `two_floor_office` L1 preview, optional `hkust_4f_west`) or your own uploaded SDF / ZIP scene; run **FAST-LIO2** (**LiDAR-only** and **ground-vehicle constraint** toggles can be combined into 4 variants, all supporting both sim and bag) or **GLIM**; inspect and override layered SLAM parameters in the **Parameters** dialog; watch the voxelized 3D map grow in real time; drive with an on-screen joystick / WASD or an automated waypoint loop with live speed control (`0.5 m/s` default); save versioned 3D + 2D maps |
| **02 Playback** | Replay any rosbag2 bag (full bag or time slice, `0.5×–8×`) into FAST-LIO2 (including LiDAR-only and ground-vehicle constraint variants), GLIM, or bag-only GLIM (LiDAR only); auto-probe real-robot LiDAR/IMU topics, per-point timestamp fields/units, ring fields, and IMU gravity tilt/acceleration units in **Sensor setup** (extrinsics initialize to identity and are configured manually in the form); skip shaky starts via the UI time-range slider (built-in YAML sensor profiles can also set a default `start_offset`); record raw scans (**Save raw scans**, supported only by FAST-LIO2) for downstream loop closure and scan-evidence projection; upload and trash bags in the browser |
| **03 Maps** | Inspect saved maps (3D point cloud + 2D occupancy grid side by side); import cloud-only `.pcd` files (auto-projects a navigable 2D grid) or Nav2 2D grids (`map.yaml` + PGM/PNG); regenerate 2D grids via cloud projection or **Scan evidence**, run **Loop optimization** directly from the page with preview, edit grids with a brush, or derive maps — all saving non-destructively as new map versions; move to / restore from the recycle bin |
| **04 Navigation** | Load any saved map, launch Gazebo + Nav2 (10 Nav2 variants: `sim` baseline, 3 AMCL tuning variants `amcl_sensor` / `amcl_motion` / `amcl_both`, and 6 **NavFn / Smac / Theta\*** planner × **DWB / MPPI** controller combinations; **AMCL** or **ground-truth localizer** switch), click initial pose and multi-waypoint goals on the 2D grid, overlay global/local costmaps, tune Nav2 navigation speed multiplier (`0.5×–4.0×` via `/speed_limit`), switch between point-cloud and solid world models, and bind or auto-generate a Gazebo world for maps built from real-robot bags |
| **05 Evaluation** | Separate records for **Mapping**, **Navigation**, and **Playback**; `evo` ATE / RPE metrics, per-goal navigation metrics, playback closure/height-drift/reference-odometry deviation and SLAM lag; **Side by side** or **Stacked** layouts; automated **Batch mapping** (Gazebo `1×/2×/5×/10×` physics speed + per-run map saving) and **Batch navigation** (fast `set_pose` reset with automatic restart fallback) experiments (mean ± std), user-override badges, relative trajectory comparison, run/batch recycle bin (protecting active and map-referenced runs), one-click open folder, and CSV / PNG export |
| **Monitor** | Live status of console-managed process groups, topic publish rates vs. expected rates, TF tree chain, active ROS 2 nodes, and process exit reasons |
| **Plugins** | Unified **Installed / Plugin market** tabs: enable/disable, update, and uninstall plugins (takes effect on restart; plugin settings take effect immediately, and uninstall can optionally purge data/venv), auto-generated settings forms, per-plugin isolated Python virtual environments and background job queues, one-click install/update from [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) (SHA-256 verified) or local `.zip` upload; set `ROBOT_CONSOLE_NO_PLUGINS=1` to disable all plugins |
| **Settings** | Centralized browser preferences and machine overrides (`/settings`): **General** (language, light / dark / follow system / plugin themes, density, UI scale, reduced motion, start page, sidebar/header display toggles, task-completion notifications), **Data & storage** (data folder paths, size breakdown, config export/import/reset), **Experiment defaults** (`evo` tolerances, batch timeouts, nav & playback defaults), **Teleop & safety** (velocity limits, watchdog, E-stop zero-velocity hold), **Network & connection** (port, read-only ROS 2 info `ROS_DOMAIN_ID`/`RMW`, GitHub/pip proxies, pip mirror & market index URLs with connectivity test), and **About** (release update check and runtime diagnostics); apply machine changes with the bottom **Save and restart** bar |

Long-running operations (2D regridding, offline loop optimization, `evo` evaluation, relative trajectory comparison, report export) run through the header **Background tasks** drawer so progress survives page switches and reloads, and finished jobs can be inspected, retried, removed, or cleared.

Every run leaves a self-contained record (`est.tum`, `gt.tum` / `ref.tum`, `lag.csv`, and `run.json` containing `slam_config`, or navigation goal CSVs + plots), and every saved map is a portable folder containing the 3D cloud, Nav2 `map.yaml` / `map.pgm`, preview figures, and metadata.

<p>
  <img src="robot_console/docs/images/maps_dark.png" width="49%" alt="Maps page: side-by-side 2D grid and 3D point cloud preview in dark theme">
  <img src="robot_console/docs/images/monitor_dark.png" width="49%" alt="System Monitor: whitelisted process groups, topic rates, and TF status in dark theme">
</p>

## Core Feature Showcase

### 1. Live 3D Mapping & Batch SLAM Experiments

In **Mapping**, voxel deltas stream over binary WebSocket so large accumulated maps render smoothly in the browser. Automated waypoint loops support live speed adjustment (`0.5 m/s` default; batch runs reset to the configured default). In **Evaluation**, automated **Batch mapping** (with Gazebo `1×/2×/5×/10×` physics speed and per-run map saving) and **Batch navigation** (fast `set_pose` reset with automatic restart fallback) repeat the same route and aggregate ATE/RPE or navigation metrics as `mean ± std` (for example, `office` N = 5 FAST-LIO2 ATE `0.0305 ± 0.0012 m`, `warehouse` N = 3 ATE `0.0346 ± 0.0011 m`, GLIM warehouse `0.0149 m`).

<p>
  <img src="robot_console/docs/images/mapping.png" width="49%" alt="Mapping page with FAST-LIO2 running in the warehouse world">
  <img src="robot_console/docs/images/evaluation.png" width="49%" alt="Evaluation page with run records and batch experiments">
</p>

![Office and warehouse FAST-LIO2 vs. GLIM trajectories and 3D APE](robot_console/docs/images/exp_dual_slam_ape.png)

*Top-down trajectories and 3D absolute pose error (APE) comparing FAST-LIO2 and GLIM in the office (1,056 frames) and warehouse (2,332 frames) worlds (SE(3) rigid alignment, no scale correction).*

### 2. Real-Robot rosbag2 Playback & Browser Sensor Setup

In **Playback**, upload, manage, and replay rosbag2 recordings (full bag or time slice, `0.5×–8×`) into FAST-LIO2 (including LiDAR-only and ground-vehicle constraint variants), GLIM, or bag-only GLIM (LiDAR only). The built-in **Sensor setup** wizard probes point-cloud and IMU topics, per-point timestamp fields and units, ring fields, and IMU gravity tilt/acceleration units; extrinsics initialize to identity and are configured manually in the form. Use the UI time-range slider to skip shaky starts (built-in YAML sensor profiles can also specify a default `start_offset`), and enable **Save raw scans** (supported only by FAST-LIO2; add **Ground-vehicle constraint** for wheeled platforms) to preserve per-frame scans for offline loop optimization and **Scan evidence** 2D regridding. Completed playback runs record endpoint closure, height drift, reference-odometry deviation, and SLAM lag.

![Browser sensor setup wizard with auto-detected LiDAR and IMU fields](robot_console/docs/images/playback_sensor_setup.png)

![HEU61 1,120 s corridor replay height stability and pose coverage comparison](robot_console/docs/images/exp_heu61_height_stability.png)

*Height stability and pose coverage on the 1,120 s HEU61 real-robot long-corridor bag: height span drops from 22.99 m without ground constraints to 22.43 cm with a fixed planar constraint, and converges further to 8.33 cm with an adaptive planar constraint (99.65% pose coverage).*

### 3. Offline Planar Loop Optimization in the Maps Page

For maps recorded with **Save raw scans**, clicking **Loop optimization** on the **Maps** page runs the offline planar pose-graph back-end (`GTSAM` + `small_gicp`) as a background task, displays verified loop candidates and before/after wall alignment figures, and lets you save an optimized derived map without modifying the original. In the real-robot 611 m corridor loop shown below, horizontal endpoint drift of `2.52 m` (`-1.05°` heading) is closed, cutting revisit wall median error from `42.2 cm` down to `6.4 cm` (`p90: 243.3 → 15.5 cm`).

![Offline planar loop optimization comparison](robot_console/docs/images/loop_optimization.png)

### 4. Closed-Loop Nav2 Navigation & Multi-Planner/Controller Benchmarking

In **Navigation**, load any saved simulated or real-robot map (importing a cloud-only `.pcd` auto-projects a 2D grid, and real-robot maps can auto-generate a Gazebo wall world from their 2D grid) and launch Gazebo Fortress + Nav2. Choose from 10 Nav2 variants (`sim` baseline, 3 AMCL tuning variants `amcl_sensor` / `amcl_motion` / `amcl_both`, and 6 **NavFn / Smac / Theta\*** planner × **DWB / MPPI** controller pairings such as `navfn_dwb` and `smac_mppi`) and toggle **AMCL** or **ground-truth localization**. Place initial poses and multi-waypoint goals on the 2D grid, overlay global/local costmaps, adjust the Nav2 navigation speed multiplier (`0.5×–4.0×` via `/speed_limit`), and switch between point-cloud and solid world models. Every run logs per-goal metrics and AMCL error curves in **Evaluation**, with automated **Batch navigation** trials (fast `set_pose` reset with automatic restart fallback) and CSV / PNG export.

<p>
  <img src="robot_console/docs/images/exp_nav_warehouse_comparison.png" width="49%" alt="Warehouse 7-goal N=3 batch navigation comparison: NavFn+DWB vs. Smac+MPPI under AMCL and ground-truth localization across mission time, path length, arrival error, and recovery count">
  <img src="robot_console/docs/images/exp_amcl_ablation.png" width="49%" alt="Warehouse AMCL sensor/motion model parameter ablation: default / sensor / motion / both localization and goal error comparison">
</p>

*Left: Warehouse 7-goal batch navigation (N=3; mission time, driven path length, mean arrival error, and recovery count per mission for NavFn+DWB and Smac+MPPI under AMCL and GT localization across maps M1/M2; error bars show sample std). Right: Warehouse AMCL parameter ablation (`default` / `sensor` / `motion` / `both` comparing mean and max AMCL error and max goal error against the 0.25 m goal tolerance).*

## Plugins & Related Repositories

The console includes a **Plugin Interface v1** host (`plugin.yaml`, `/api/ext/<id>`, `window.RobotConsole` SDK, per-plugin isolated Python virtual environments, background job queues, and a default-disabled trust model; plugin settings take effect immediately, while enable/disable, update, and uninstall take effect after restarting the console, and uninstall can optionally purge data/venv; set `ROBOT_CONSOLE_NO_PLUGINS=1` to disable all plugins).

At runtime, `BUNDLED_PLUGIN_IDS` loads only **`ai_assistant`** and **`hello_console`** by default; other in-repo plugin sources and external extensions (bag conversion, map post-processing, 3D map evaluation, ground-truth-free loop diagnosis, multi-session map alignment, multi-floor navigation, eye-care theme, remote control, etc.) are distributed via the official plugin catalog repository and installed from **Plugins → Plugin market** (SHA-256 verified) or via local `.zip` upload.

| Related Repository | Description |
|---|---|
| [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) | Official plugin catalog with 10 extensions, per-plugin READMEs, source code, and dependency notes |

![Console plugin manager and official Plugin Market UI](robot_console/docs/images/plugins_market.png)

To build your own plugin, see:
- [robot_console/docs/plugins.md](robot_console/docs/plugins.md) (Plugin Interface v1 specification)
- [robot_console/docs/plugin-guidelines.md](robot_console/docs/plugin-guidelines.md) (plugin development and safety guidelines)
- `robot_console/plugins/hello_console` (minimal frontend + backend example)
- [`slam-console-plugins/CONTRIBUTING.md`](https://github.com/Leonhart999/slam-console-plugins/blob/main/CONTRIBUTING.md) (catalog submission guide)

## Typical Workflows

<details>
<summary><strong>Workflow A: Simulation Mapping → Navigation → Batch Benchmark</strong></summary>

1. Open **Mapping**, pick `office` or `warehouse`, start **Simulation**, start **FAST-LIO2** (or **GLIM**), and run the **Waypoints** route (or drive via WASD / joystick).
2. Click **Save map** to store the 3D point cloud, 2D Nav2 grid, trajectories, and metadata.
3. Open **Navigation**, select the saved map, choose a planner/controller variant (e.g. `navfn_dwb` or `smac_mppi`) and localizer (`AMCL` or `Ground truth`), start Simulation + Navigation, and send single or multi-waypoint goals.
4. Open **Evaluation** to inspect ATE/RPE, AMCL error curves, or launch automated **Batch mapping** / **Batch navigation** trials and export CSV + PNG figures.

</details>

<details>
<summary><strong>Workflow B: Real-Robot rosbag2 → Offline Loop Closure → Virtual Navigation</strong></summary>

1. Prepare a ROS 2 rosbag2 recording (per-frame PCD sequences can be converted with `robot_console/tools/pcd_frames_to_bag.py`; for ROS 1 `.bag` files, install `bag_convert` from the plugin market if needed).
2. Open **Playback**, pick the bag, run **Sensor setup** to auto-detect topics, point-time fields, ring fields, and IMU gravity tilt/acceleration units, and enter LiDAR-to-IMU extrinsics manually in the form if needed; toggle **Save raw scans** (supported only by FAST-LIO2; also enable **Ground-vehicle constraint** for wheeled robots), and play the bag at `1×–4×` into FAST-LIO2.
3. Save the map, then open **Maps**: run **Loop optimization** to close planar drift into a derived map version, and optionally regrid via **Scan evidence** or touch up the 2D grid with the brush (optional map post-processing plugins for dynamic removal or tilted ground segmentation are available in the plugin market).
4. Open **Navigation** with the optimized map, generate a Gazebo wall world from its 2D grid, and test Nav2 routes on your real-world layout.

</details>

## How It Works

```text
Browser (Vue 3, Three.js, ECharts)  <-- HTTP + WebSocket, 127.0.0.1:8000 -->  robot_console (rclpy + FastAPI)
                                                                                 |  ROS 2 topics, services, actions
                                                     Gazebo Fortress  /  FAST-LIO2 or GLIM  /  Nav2 + AMCL  /  evo
                                                                                 |  ctx.api / ctx.jobs / isolated venvs
                                                                       Bundled & Market Plugins (Interface v1)
```

- **Whitelisted process management**: the backend starts simulation, SLAM, playback, and navigation as separate process groups from `robot_console/config/stacks.yaml`; the browser can only request named stacks, never arbitrary shell commands.
- **Layered SLAM parameters**: each run synthesizes its effective config in layers (`base → input → derived → options → console → user` from `robot_console/config/slam/`) and archives it into `run.json` for reproducible comparisons.
- **High-FPS 3D web streaming**: point clouds are voxelized in the backend and streamed as compact binary deltas, keeping browser rendering smooth even where `rviz2` under WSLg drops to ~3 fps.
- **Safety interlocks & global controls**: teleoperation halts the robot after `0.5 s` without commands or on WebSocket disconnect; the bottom status bar provides **E-STOP**, **Abort**, and **Restart** controls — **E-STOP** locks teleop (requiring manual unlock), publishes `1 s` of zero velocity, cancels Nav2 goals, aborts running batches, and stops the `waypoints` driver (`stop_on_estop: true`); **Abort** stops all running stacks and cancels console/plugin jobs; **Restart** restarts the console process.

## Quick Start

### Option 1: Windows Installer (Recommended for Windows 10/11)

Download and run the bilingual Windows installer (`SLAM-AutoNav-Console-Setup-x64.exe`). It installs the desktop launcher (`SLAM-AutoNav-Console.exe`), creates Desktop & Start Menu shortcuts (Start / Stop / Restart / Logs / Setup), and runs the guided WSL2 + Ubuntu 22.04 + ROS 2 Humble installer automatically (with an optional mainland China mirror checkbox).

| Download Channel | Windows Full Installer (`.exe`) | Checksums |
|---|---|---|
| **GitHub Releases (Official)** | [SLAM-AutoNav-Console-Setup-x64.exe](https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |
| **Mainland China Mirror 1 (`ghfast.top`)** | [SLAM-AutoNav-Console-Setup-x64.exe](https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |
| **Mainland China Mirror 2 (`gh-proxy.com`)** | [SLAM-AutoNav-Console-Setup-x64.exe](https://gh-proxy.com/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://gh-proxy.com/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |

> **Note:** On first run, the installer checks WSL2 and Ubuntu 22.04 (installing them if missing; a Windows reboot may be required if WSL2 was not previously enabled), then runs `install.sh` inside WSL2. Verify the downloaded file against `SHA256SUMS.txt` when using a third-party mirror. See [installer/README.md](installer/README.md) for launcher CLI options and local build steps.

### Option 2: Native Ubuntu 22.04 / WSL2 Command Line

Requirements: Ubuntu 22.04 `x86_64` (native or WSL2 on Windows 10/11), a normal user with `sudo`, 16 GB RAM recommended, ~10 GB free disk.

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/Leonhart999/slam-autonav-console.git
# Mainland China mirror clone:
# git clone https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console.git
bash slam-autonav-console/robot_console/install/install.sh          # add --cn for mirrors in mainland China
bash slam-autonav-console/robot_console/install/start_console.sh    # starts the console, opens http://localhost:8000
```

The installer sets up ROS 2 Humble, Gazebo Fortress, Nav2, Livox-SDK2, FAST-LIO2 (pinned commit plus a small patch), the Python environments (`~/venvs/console`, `~/venvs/evo`, plus best-effort setup of `~/venvs/loop`), and the web frontend, then runs a self-check. Completed steps are skipped automatically, so re-running after a transient network failure resumes cleanly. See [robot_console/README.md](robot_console/README.md) for installer flags and offline setup.

Alternatively, run the stack in Docker:

```bash
docker compose build          # mainland China: docker compose build --build-arg CN=1 (or CN=1 docker compose build)
docker compose up -d
```

See [docker/README.md](docker/README.md) for details (tested on WSL2 + Docker Engine; the Navigation page has not yet been tested inside the container).

## Optional Parts & Configuration

- **GLIM** (factor-graph SLAM with loop closure): install `ros-humble-glim-ros` from the author's PPA (<https://koide3.github.io/glim/installation.html>). Base configs for the simulated 16-line LiDAR live in `sim_robot/config/glim`, with layered overrides in `robot_console/config/slam/glim.yaml`; bag-only `GLIM (LiDAR only)` uses `robot_console/config/glim_lidar_only` and `robot_console/config/slam/glim_lidar.yaml`.
- **HKUST 4F west world** (long corridors, built from the BIM of [SLABIM](https://github.com/HKUST-Aerial-Robotics/SLABIM)): only `BIM.zip` (96 MB) is needed. The SharePoint links in the SLABIM README are no longer accessible; download from Hugging Face instead (mainland China mirror: `https://hf-mirror.com/datasets/BobH62/SLABIM/resolve/main/BIM.zip`):

  ```bash
  wget https://huggingface.co/datasets/BobH62/SLABIM/resolve/main/BIM.zip
  python3 -m zipfile -e BIM.zip SLABIM        # gives SLABIM/BIM/4F/mesh/*.ply
  bash sim_robot/tools/make_hkust_models.sh SLABIM   # run in repo dir ~/ros2_ws/src/slam-autonav-console
  cd ~/ros2_ws                                       # switch back to ROS 2 workspace root to build
  colcon build --packages-select sim_robot
  ```

- **Offline planar loop back-end environment**: the installer attempts best-effort setup of `~/venvs/loop` from `robot_console/install/requirements-loop.txt` (isolated from system GLIM / GTSAM). Manual setup is only needed if automatic installation failed or was skipped, to enable **Loop optimization** on the **Maps** page (and the CLI tools `fastlio_loop_record`, `fastlio_loop`, `fastlio_loop_export`). See [robot_console/docs/fastlio-loop-backend.md](robot_console/docs/fastlio-loop-backend.md).
- **Machine-specific configuration**: edit data folders, experiment defaults, teleop limits, and proxies directly from the **Settings** button at the bottom of the sidebar (atomically writes `~/.config/robot_console/console.yaml` with comment preservation and rotating backups), or edit the file manually (template: `robot_console/config/user_console.example.yaml`). Maps, run records, logs, bags, sensor profiles, plugin data/venvs, and exports live under `~/robot_console_data` by default.

## Repository Layout

| Folder | ROS 2 package | Contents |
|---|---|---|
| `robot_console/` | `robot_console` | Console backend (FastAPI + rclpy), web frontend (`web/`), plugin host + market client + bundled plugins (`plugins/`), layered SLAM specs, loop back-end, installer, tests |
| `sim_robot/` | `sim_robot` | Gazebo worlds, diff-drive robot (16-line LiDAR, IMU, ground truth), cloud adapter, waypoint driver, FAST-LIO2 / GLIM configs |
| `lidar_nav/` | `lidar_nav` | Nav2 launch and planner/controller parameter variants, ground-truth localizer, 3D → 2D grid projection, navigation test tools |
| `docker/` | — | Dockerfile, entrypoint, container configuration, and offline prefetch guide |
| `installer/` | — | Windows desktop launcher (`Go`), guided WSL2 setup script, Inno Setup 6 installer script, and icon assets |

## Limitations

- **Simulation-first closed loop**: navigation runs closed-loop in Gazebo; driving a physical robot requires its own hardware stacks and topic mappings. Real-robot datasets can be mapped on **Playback** (`sqlite3` storage; MCAP requires `ros-humble-rosbag2-storage-mcap`) and tested in a Gazebo world generated from the saved map.
- **Two-floor scene scope**: `two_floor_office` in the console core is a static scene preview and layered mapping example (the web preset starts the L1 route; the L2 route and generated demo bundle are for offline inspection) without built-in cross-floor localization, floor-map switching, or elevator scheduling. For automated cross-floor elevator navigation, install the `multi_floor_nav` plugin from the plugin market.
- **Sensor profiles**: browser-created sensor profiles configure FAST-LIO2 and IMU-enabled GLIM (`GLIM (LiDAR only)` does not yet route through the sensor adapter). Scan-end-stamped LiDARs with negative per-point offsets (e.g. some Velodyne bags) are flagged during probing and clamped to `0` by the adapter.
- **Planar loop back-end assumption**: assumes an approximately horizontal single-floor environment and requires raw scans recorded during playback; do not use it as a multi-floor optimizer.
- **Other**: no standalone offline trajectory import yet; tested on Ubuntu 22.04 + ROS 2 Humble (`x86_64`) only; saving a GLIM map stops the GLIM process because GLIM exports its optimized map on exit.

## Release Notes

- [v0.7.0 release notes](RELEASE_NOTES_v0.7.0.md)
- [Changelog](CHANGELOG.md)

## Third-Party Components

The table below covers third-party components used by the console core. For plugin upstream libraries and licenses, see [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins).

| Component | License | How it gets onto your machine |
|---|---|---|
| [FAST_LIO](https://github.com/hku-mars/FAST_LIO), ikd-Tree | GPL-2.0 | Downloaded by the installer; `robot_console/install/patches/fast_lio-thesis.patch` switches cloud subscription to reliable QoS and adds LiDAR-only mode, ground-vehicle constraint, ring bounds check and deeper IMU queue |
| Livox-SDK2, livox_ros_driver2 | MIT | Downloaded by the installer |
| Warehouse, shelf, pallet and cart models (Gazebo Fuel; OpenRobotics, MovAi) | CC BY-NC 4.0 / CC BY-NC-ND 4.0 | Downloaded by `sim_robot/tools/fetch_fuel_models.sh`; non-commercial use only. The online demo renders only the mapped point cloud, not the models |
| HKUST 4F building model (SLABIM, Huang et al., ICRA 2025) | Not stated by dataset | Built locally from your own SLABIM download; not included in this repo |
| [GLIM](https://github.com/koide3/glim) | MIT | Optional, installed from the author's PPA |
| [evo](https://github.com/MichaelGrupp/evo) | GPL-3.0 | Installed into its own virtual environment (`~/venvs/evo`) by the installer |
| [GTSAM](https://github.com/borglab/gtsam) | BSD-3-Clause | Used by the offline planar loop back-end; installed into its own virtual environment (`~/venvs/loop`) |
| [small_gicp](https://github.com/koide3/small_gicp) | MIT | Used by the offline planar loop back-end; installed into its own virtual environment (`~/venvs/loop`) |

## License

The code in this repository is released under the MIT license (see [LICENSE](LICENSE)).
