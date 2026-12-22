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

This repository hosts the **console core**: closed-loop Nav2 navigation runs in Gazebo Fortress (including wall worlds generated automatically from saved 2D grids), while real-robot datasets run through rosbag2 playback, browser-based sensor probing, offline planar loop optimization, and `evo` trajectory evaluation. The interface supports **Chinese / English**, **light / dark / plugin-extensible themes**, and an **independently updated GitHub plugin catalog** ([`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins)). Built for the bachelor thesis *LiDAR-Based SLAM Mapping and Autonomous Navigation for Mobile Robots* (Harbin Engineering University).

- **[Live warehouse replay](https://leonhart999.github.io/slam-autonav-console/)**: step through a recorded 230 m FAST-LIO2 mapping run in the simulated warehouse with live 3D point-cloud playback and APE metrics in your browser.
- **[Read-only console preview](https://leonhart999.github.io/slam-autonav-console/console/)**: click through the console pages, saved 2D/3D maps, Gazebo navigation runs, `evo` charts, and the plugin market catalog with no ROS 2 backend. The preview is static and read-only; launching stacks, saving maps, or installing plugins requires a local installation.

[[robot_console/docs/images/video_cover.jpg]](https://www.bilibili.com/video/BV1wm4v6GEQq)

*Video tour (2:19, [watch on Bilibili](https://www.bilibili.com/video/BV1wm4v6GEQq) or [download the MP4](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.1.0/slam-autonav-console_tour.mp4), 49 MB): mapping the office world with FAST-LIO2, saving the map, a three-waypoint Nav2 mission in the warehouse, and reviewing results on the Monitor and Evaluation pages. Captions in Chinese and English.*

[robot_console/docs/images/navigation.png]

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
| **01 Mapping** | Launch built-in worlds (`office`, `warehouse`, optional `hkust_4f_west`) or your own uploaded SDF / ZIP scene; run **FAST-LIO2** (standard, **LiDAR-only**, and **ground-vehicle constraint** modes) or **GLIM**; inspect and override layered SLAM parameters in the **Parameters** dialog; watch the voxelized 3D map grow in real time; drive with an on-screen joystick / WASD or an automated waypoint loop with live speed control (`0.5 m/s` default); save versioned 3D + 2D maps |
| **02 Playback** | Replay any rosbag2 bag (full bag or time slice, `0.5×–8×`) into FAST-LIO2, GLIM, or GLIM (LiDAR only); auto-probe real-robot topics, per-point timestamp fields/units, IMU acceleration units and extrinsics in **Sensor setup**; skip shaky starts (`start_offset`); record raw scans (**Save raw scans**) for downstream loop closure and scan-evidence projection; upload and trash bags in the browser |
| **03 Maps** | Inspect saved maps (3D point cloud + 2D occupancy grid side by side); auto-project a navigable 2D grid when importing a cloud-only `.pcd`; regenerate 2D grids via cloud projection or **Scan evidence**; run **Loop optimization** directly from the page and preview before saving; edit grids with a brush; move to / restore from the recycle bin |
| **04 Navigation** | Load any saved map, launch Gazebo + Nav2 (**NavFn / Smac / Theta\*** planners × **DWB / MPPI** controllers, **AMCL** or **ground-truth localizer** switch), click initial pose and multi-waypoint goals on the 2D grid, overlay global/local costmaps, tune simulation speed, switch between point-cloud and solid world models, and bind or auto-generate a Gazebo world for maps built from real-robot bags |
| **05 Evaluation** | Separate records for **Mapping**, **Navigation**, and **Playback**; `evo` ATE / RPE metrics, per-goal navigation metrics, playback closure/height-drift/reference-odometry deviation and SLAM lag; **Side by side** or **Stacked** layouts; automated **Batch mapping** and **Batch navigation** experiments (mean ± std), user-override badges, relative trajectory comparison, CSV / PNG export |
| **Monitor** | Live status of console-managed process groups, topic publish rates vs. expected rates, TF tree chain, active ROS 2 nodes, and process exit reasons |
| **Plugins** | Unified **Installed / Plugin market** tabs: enable/disable and update plugins (takes effect on restart), auto-generated settings forms, per-plugin isolated Python virtual environments and background job queues, one-click install/update from [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) (SHA-256 verified) or local `.zip` upload |
| **Settings** | Centralized browser preferences and machine overrides (`/settings`): **General** (language, theme / follow system / plugin themes, density, UI scale, reduced motion, start page, task-completion notifications), **Data & storage** (data folder paths, size breakdown, config export/import/reset), **Experiment defaults** (`evo` tolerances, batch timeouts, nav & playback defaults), **Teleop & safety** (velocity limits, watchdog, E-stop zero-velocity hold), **Network & connection** (port, GitHub/pip proxies with connectivity test), and **About** (release update check and runtime diagnostics) |

Long-running operations (2D regridding, offline loop optimization, `evo` evaluation, relative trajectory comparison, report export) run through the header **Background tasks** drawer so progress survives page switches and reloads, and finished jobs can be inspected, retried, removed, or cleared.

Every run leaves a self-contained record (`est.tum`, `gt.tum` / `ref.tum`, `slam_config`, lag logs, or navigation goal CSVs + plots), and every saved map is a portable folder containing the 3D cloud, Nav2 `map.yaml` / `map.pgm`, preview figures, and metadata.

## Core Feature Showcase

### 1. Live 3D Mapping & Batch SLAM Experiments

In **Mapping**, voxel deltas stream over binary WebSocket so large accumulated maps render smoothly in the browser. Automated waypoint loops support live speed adjustment (`0.5 m/s` default; batch runs reset to the configured default). In **Evaluation**, batch mapping and navigation experiments repeat the same route automatically and aggregate ATE/RPE or navigation metrics as `mean ± std` (for example, `office` N = 5 FAST-LIO2 ATE `0.0305 ± 0.0012 m`, `warehouse` N = 3 ATE `0.0346 ± 0.0011 m`, GLIM warehouse `0.0149 m`).

<p>
  <img src="robot_console/docs/images/mapping.png" width="49%" alt="Mapping page with FAST-LIO2 running in the warehouse world">
  <img src="robot_console/docs/images/evaluation.png" width="49%" alt="Evaluation page with run records and batch experiments">
</p>

### 2. Real-Robot rosbag2 Playback & Browser Sensor Setup

In **Playback**, upload, manage, and replay rosbag2 recordings (full bag or time slice, `0.5×–8×`) into FAST-LIO2, GLIM, or GLIM (LiDAR only). The built-in **Sensor setup** wizard probes point-cloud and IMU topics, per-point timestamp fields and units, IMU acceleration units, and LiDAR-to-IMU extrinsics. Set `start_offset` to skip shaky starts, and enable **Save raw scans** (plus **Ground-vehicle constraint** for wheeled platforms) to preserve per-frame scans for offline loop optimization and **Scan evidence** 2D regridding. Completed playback runs record endpoint closure, height drift, reference-odometry deviation, and SLAM lag.

### 3. Offline Planar Loop Optimization in the Maps Page

For maps recorded with **Save raw scans**, clicking **Loop optimization** on the **Maps** page runs the offline planar pose-graph back-end (`GTSAM` + `small_gicp`) as a background task, displays verified loop candidates and before/after wall alignment figures, and lets you save an optimized derived map without modifying the original. In the real-robot 611 m corridor loop shown below, horizontal endpoint drift of `2.52 m` (`-1.05°` heading) is closed, cutting revisit wall median error from `42.2 cm` down to `6.4 cm` (`p90: 243.3 → 15.5 cm`).

[robot_console/docs/images/loop_optimization.png]

### 4. Closed-Loop Nav2 Navigation & Multi-Planner/Controller Benchmarking

In **Navigation**, load any saved simulated or real-robot map (importing a cloud-only `.pcd` auto-projects a 2D grid, and real-robot maps can auto-generate a Gazebo wall world from their 2D grid) and launch Gazebo Fortress + Nav2. Switch between **NavFn / Smac / Theta\*** planners paired with **DWB / MPPI** controllers (e.g. `navfn_dwb`, `smac_mppi`) and toggle **AMCL** or **ground-truth localization**. Place initial poses and multi-waypoint goals on the 2D grid, overlay global/local costmaps, adjust simulation speed, and switch between point-cloud and solid world models. Every run logs per-goal metrics and AMCL error curves in **Evaluation**, with automated **Batch navigation** trials and CSV / PNG export.

## Plugins & Related Repositories

The console includes a **Plugin Interface v1** host (`plugin.yaml`, `/api/ext/<id>`, `window.RobotConsole` SDK, per-plugin isolated Python virtual environments, background job queues, and a default-disabled trust model; plugin enable/disable and updates take effect after restarting the console).

Only **`ai_assistant`** and **`hello_console`** are bundled by default. All market extensions (bag conversion, map post-processing, 3D map evaluation, ground-truth-free loop diagnosis, multi-session map alignment, multi-floor navigation, eye-care theme, remote control, etc.) are maintained in the official plugin catalog repository and installed from **Plugins → Plugin market** (SHA-256 verified) or via local `.zip` upload.

| Related Repository | Description |
|---|---|
| [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) | Official plugin catalog with 10 extensions, per-plugin READMEs, source code, and dependency notes |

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
2. Open **Playback**, pick the bag, run **Sensor setup** to auto-detect topics, point-time fields, IMU units and extrinsics, toggle **Save raw scans** (and **Ground-vehicle constraint** for wheeled robots), and play the bag at `1×–4×` into FAST-LIO2.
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
- **Safety interlocks**: teleoperation halts the robot after `0.5 s` without commands or on WebSocket disconnect; **E-STOP** publishes zero velocity, cancels Nav2 goals, and terminates all driving processes.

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

The installer sets up ROS 2 Humble, Gazebo Fortress, Nav2, Livox-SDK2, FAST-LIO2 (pinned commit plus a small patch), the Python environments (`console` and `evo`), and the web frontend, then runs a self-check. Completed steps are skipped automatically, so re-running after a transient network failure resumes cleanly. See [robot_console/README.md](robot_console/README.md) for installer flags and offline setup.

Alternatively, run the stack in Docker:

```bash
docker compose build          # add CN=1 in mainland China
docker compose up -d
```

See [docker/README.md](docker/README.md) for details (tested on WSL2 + Docker Engine; the Navigation page has not yet been tested inside the container).

## Optional Parts & Configuration

- **GLIM** (factor-graph SLAM with loop closure): install `ros-humble-glim-ros` from the author's PPA (<https://koide3.github.io/glim/installation.html>). Base configs for the simulated 16-line LiDAR live in `sim_robot/config/glim`, with layered overrides in `robot_console/config/slam/glim.yaml`.
- **HKUST 4F west world** (long corridors, built from the BIM of [SLABIM](https://github.com/HKUST-Aerial-Robotics/SLABIM)): only `BIM.zip` (96 MB) is needed. The SharePoint links in the SLABIM README are no longer accessible; download from Hugging Face instead (mainland China mirror: `https://hf-mirror.com/datasets/BobH62/SLABIM/resolve/main/BIM.zip`):

  ```bash
  wget https://huggingface.co/datasets/BobH62/SLABIM/resolve/main/BIM.zip
  python3 -m zipfile -e BIM.zip SLABIM        # gives SLABIM/BIM/4F/mesh/*.ply
  bash sim_robot/tools/make_hkust_models.sh SLABIM
  colcon build --packages-select sim_robot
  ```

- **Offline planar loop back-end environment**: to enable **Loop optimization** on the **Maps** page (and the CLI tools `fastlio_loop_record`, `fastlio_loop`, `fastlio_loop_export`), install `robot_console/install/requirements-loop.txt` into a separate Python venv (default `~/venvs/loop`) so system GLIM / GTSAM stays untouched. See [robot_console/docs/fastlio-loop-backend.md](robot_console/docs/fastlio-loop-backend.md).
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
| [evo](https://github.com/MichaelGrupp/evo) | GPL-3.0 | Installed into its own virtual environment by the installer |

## License

The code in this repository is released under the MIT license (see [LICENSE](LICENSE)).
