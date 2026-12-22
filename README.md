<p align="center"><img src="robot_console/web/public/favicon.svg" width="88" height="88" alt=""></p>

<h1 align="center">SLAM and AutoNav Console</h1>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<p align="center">
  <a href="https://docs.ros.org/en/humble/"><img src="https://img.shields.io/badge/ROS_2-Humble-22314e" alt="ROS 2 Humble"></a>
  <a href="#快速开始"><img src="https://img.shields.io/badge/Gazebo-Fortress-0369a1" alt="Gazebo Fortress"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b" alt="MIT License"></a>
</p>

<p align="center"><strong>在浏览器里用激光雷达建图、测试 Nav2 导航、比较轨迹误差</strong></p>

<p align="center">FAST-LIO2 / GLIM 建图 · rosbag2 回放 · 2D / 3D 地图检查 · evo 轨迹评估</p>

<p align="center"><a href="https://github.com/Leonhart999/slam-autonav-console/releases/latest">下载最新版</a> · <a href="#快速开始">安装指南</a> · <a href="https://github.com/Leonhart999/slam-console-plugins">插件市场</a></p>

<p align="center"><strong><a href="https://leonhart999.github.io/slam-autonav-console/console/">在线预览控制台 →</a> · <a href="https://leonhart999.github.io/slam-autonav-console/">回放仓库建图实验 →</a></strong></p>

本仓库为控制台**本体**：在 Gazebo Fortress 中运行 Nav2 闭环导航（实车建出的地图可绑定已有场景，或按 2D 栅格自动生成墙体场景），对实机录制的 rosbag2 数据包提供网页传感器探测、倍速回放、离线平面回环优化与 `evo` 轨迹评估。界面支持**中英文切换**、**浅色 / 深色 / 跟随系统 / 插件扩展主题**，并接入目录独立更新的官方插件市场（[`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins)）。本项目为哈尔滨工程大学本科毕业设计 *LiDAR-Based SLAM Mapping and Autonomous Navigation for Mobile Robots* 的配套软件。

- **[仓库建图在线演示](https://leonhart999.github.io/slam-autonav-console/)**：直接在浏览器里加载一段 230 m FAST-LIO2 仿真仓库建图运行最终保存的 3D 点云地图，并按录制时间同步回放机器人位姿、轨迹与 APE 误差曲线。
- **[控制台只读预览](https://leonhart999.github.io/slam-autonav-console/console/)**：无需 ROS 2 后端即可浏览各控制台页面、已保存的 2D/3D 地图、导航记录、评估图表与插件市场目录；该页面为静态快照（插件前端与依赖后端的设置接口在静态预览中不可用），真正启停进程、保存地图或安装插件需要在本地部署运行。

[![视频导览封面](robot_console/docs/images/video_cover.jpg)](https://www.bilibili.com/video/BV1wm4v6GEQq)

*视频导览（2:19，[在 B 站观看](https://www.bilibili.com/video/BV1wm4v6GEQq) 或 [下载 MP4](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.1.0/slam-autonav-console_tour.mp4)，49 MB）：在办公室场景用 FAST-LIO2 建图并保存，在仓库场景执行三航点 Nav2 任务，并在系统监控与实验评估页查看结果（中英双语字幕）。*

![导航页界面](robot_console/docs/images/navigation.png)

## 目录

- [核心页面](#核心页面)
- [核心功能展示](#核心功能展示)
  - [1. 实时 3D 建图与批量 SLAM 对比实验](#1-实时-3d-建图与批量-slam-对比实验)
  - [2. 实车 rosbag2 回放与网页传感器配置](#2-实车-rosbag2-回放与网页传感器配置)
  - [3. 地图页离线平面回环优化](#3-地图页离线平面回环优化)
  - [4. Nav2 闭环导航与多规划器/控制器基准测试](#4-nav2-闭环导航与多规划器控制器基准测试)
- [插件扩展与友链](#插件扩展与友链)
- [典型使用流程](#典型使用流程)
- [工作原理](#工作原理)
- [快速开始](#快速开始)
- [可选组件与配置](#可选组件与配置)
- [仓库结构](#仓库结构)
- [局限](#局限)
- [发布说明](#发布说明)
- [第三方组件](#第三方组件)
- [许可证](#许可证)

## 核心页面

| 页面 | 主要能力 |
|---|---|
| **01 建图** | 启动内置仿真场景（`office`、`warehouse`、`two_floor_office` L1 预览、可选 `hkust_4f_west`）或自己上传的 SDF / ZIP 场景；运行 **FAST-LIO2**（**仅激光**与**地面车辆约束**开关可独立组合为 4 种变体，均支持仿真与回放）或 **GLIM**；通过**参数**弹窗查看并覆盖分层 SLAM 参数；在 3D 视图中流畅观察体素地图增长；支持屏幕摇杆 / WASD 遥控或自动航点巡航，巡航中可实时调速（默认 `0.5 m/s`）；一键保存 3D + 2D 地图 |
| **02 数据回放** | 回放 rosbag2 数据包（整包或指定时间段，`0.5×–8×`）至 FAST-LIO2（含仅激光/地面车辆约束变体）、GLIM 或仅用于回放的 GLIM（仅激光）；通过网页内**传感器配置**自动探测点云/IMU 话题、逐点时间字段/单位、ring 字段与 IMU 重力倾角/加速度单位，外参默认初始化为单位矩阵并可在表单中手动填写；通过页面时间段滑块跳过起步抖动（内置 YAML 传感器配置也可通过 `start_offset` 指定默认跳过时长）；可开启**保存原始扫描**（仅 FAST-LIO2 支持）供后续回环优化与逐帧证据投影使用；浏览器内上传与回收站管理 |
| **03 地图管理** | 3D 点云与 2D 占据栅格并排预览；支持导入纯 3D `.pcd`（默认自动投影可导航 2D 栅格）或 Nav2 2D 栅格图（`map.yaml` + PGM/PNG）；支持按点云或**逐帧证据（Scan evidence）**重投影栅格、在页面直接发起**回环优化**并预览、画笔编辑栅格及外部派生——所有修改均保留原图、无损另存为新版本；支持回收站恢复 |
| **04 导航** | 载入任意地图，启动仿真与 Nav2（提供 10 组 Nav2 参数变体：`sim` 默认基线、3 组 AMCL 调优消融变体与 **NavFn / Smac / Theta\*** 规划器 × **DWB / MPPI** 控制器 6 组组合，支持 **AMCL / 真值定位**切换）；在 2D 地图上点击设初始位姿与多航点目标；叠加全局/局部代价地图、在线调节 Nav2 导航速度倍率（`0.5×–4.0×`，通过 `/speed_limit` 缩放）、切换点云/实体场景；实车回放地图可绑定场景或由栅格自动生成仿真墙体场景 |
| **05 实验评估** | 区分**建图、导航、回放**三类运行记录；计算 `evo` ATE / RPE、单目标点导航指标、回放首尾闭合/高度漂移/参考里程计偏差与 SLAM 滞后；支持**左右分栏 / 上下排列**视图；内置**批量建图**（支持 Gazebo `1×/2×/5×/10×` 物理倍速与按轮存图）与**批量导航**（支持 `set_pose` 快速复位，失败时自动回退完整重启）重复实验（统计均值 ± 标准差）、用户改参标记、同片段相对轨迹对比、运行记录/批次回收站（保护录制中与被地图引用的记录）、一键打开本地文件夹以及 CSV / PNG 导出 |
| **系统监控** | 展示控制台管理的进程组状态、话题实际/期望频率、TF 变换链、活跃节点列表以及进程退出原因 |
| **插件** | **已安装 / 插件市场**双标签管理：开关启停、更新与卸载（重启控制台生效；插件设置保存后即时生效，卸载可选彻底清除数据与 venv）、清单驱动设置表单、插件独立 Python 虚拟环境与后台作业队列；支持从 [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) 在线安装/更新（SHA-256 校验）或上传本地 `.zip`；可通过 `ROBOT_CONSOLE_NO_PLUGINS=1` 启动开关禁用全部插件 |
| **设置** | 集中管理浏览器偏好与本机配置（`/settings`）：**通用**（语言、浅色/深色/跟随系统/插件主题、紧凑/舒适密度、界面缩放、动效减弱、默认起始页、侧栏/页头显示开关、任务完成提醒）、**数据与存储**（数据目录路径、占用空间统计、配置导入/导出/恢复默认）、**实验默认值**（`evo` 容差、批量超时、导航与回放默认值）、**遥控与安全**（速度上限、断联停机、急停零速时长）、**网络与连接**（端口、只读 ROS 2 环境信息 `ROS_DOMAIN_ID`/`RMW`、GitHub/pip 代理、pip 镜像源、插件市场索引 URL 与连通性测试）及**关于**（版本检测与运行环境诊断）；修改本机配置后可通过底部**保存并重启**应用 |

2D 重投影、离线回环优化、`evo` 评估、相对轨迹对比与报告导出等耗时操作均接入页头**后台任务**抽屉，切换页面或刷新后仍可持续追踪进度、找回结果、重试或清理记录。

每次运行都会沉淀完整记录（`est.tum`、`gt.tum` / `ref.tum`、`lag.csv` 与包含 `slam_config` 的 `run.json`，或导航目标 CSV 与曲线图）；每张地图都以独立目录保存完整点云、Nav2 `map.yaml` / `map.pgm`、预览图和元数据。

<p>
  <img src="robot_console/docs/images/maps_dark.png" width="49%" alt="地图管理页：2D 占据栅格与 3D 点云并排预览，深色主题">
  <img src="robot_console/docs/images/monitor_dark.png" width="49%" alt="系统监控页：白名单进程组、话题频率与 TF 状态，深色主题">
</p>

## 核心功能展示

### 1. 实时 3D 建图与批量 SLAM 对比实验

**建图**页由后端增量体素化并通过二进制 WebSocket 推送，大场景累积点云在浏览器中依然保持高帧率渲染。支持自动航点巡航与实时限速调节（默认 `0.5 m/s`，批量实验自动重置为配置默认值）。**实验评估**页内置**批量建图**（支持 Gazebo `1×/2×/5×/10×` 物理倍速与按轮存图）与**批量导航**（支持 `set_pose` 快速复位并在失败时自动回退完整重启）重复实验框架，自动跑完 N 轮并汇总 ATE/RPE 或导航指标的 `均值 ± 标准差`（例如 `office` N = 5 FAST-LIO2 ATE `0.0305 ± 0.0012 m`，`warehouse` N = 3 ATE `0.0346 ± 0.0011 m`，GLIM 仓库 ATE `0.0149 m`）。

<p>
  <img src="robot_console/docs/images/mapping.png" width="49%" alt="建图页：仓库场景中运行 FAST-LIO2">
  <img src="robot_console/docs/images/evaluation.png" width="49%" alt="实验评估页：运行记录和批量实验">
</p>

![办公室与仓库双场景 FAST-LIO2 与 GLIM 轨迹及 3D APE 对比](robot_console/docs/images/exp_dual_slam_ape.png)

*办公室（1,056 帧）与仓库（2,332 帧）双场景下 FAST-LIO2 与 GLIM 的俯视轨迹及 3D 绝对位姿误差（APE）对比（SE(3) 刚体对齐，无尺度校正）。*

### 2. 实车 rosbag2 回放与网页传感器配置

**数据回放**页支持在浏览器中上传、管理并回放 rosbag2 数据包（整包或指定时间段，`0.5×–8×` 倍速）至 FAST-LIO2（含仅激光与地面车辆约束变体）、GLIM 或仅用于回放的 GLIM（仅激光）。内置**传感器配置**向导可自动探测点云/IMU 话题、逐点时间字段与单位、ring 字段以及 IMU 重力倾角/加速度单位，外参默认初始化为单位矩阵并支持在表单中手动配置。可通过页面时间段滑块跳过起步抖动（内置 YAML 传感器配置也可通过 `start_offset` 指定默认跳过时长），并可勾选**保存原始扫描**（仅 FAST-LIO2 支持，轮式平台可同时启用**地面车辆约束**）为后续离线回环优化和**逐帧证据（Scan evidence）** 2D 栅格投影保留原始帧数据。回放结束后自动记录首尾闭合、高度漂移、参考里程计偏差与 SLAM 滞后指标。

![网页内传感器配置向导：自动探测点云与 IMU 参数](robot_console/docs/images/playback_sensor_setup.png)

![HEU61 实车 1,120 s 长走廊回放高度稳定性与位姿覆盖率对比](robot_console/docs/images/exp_heu61_height_stability.png)

*HEU61 实车 1,120 s 长走廊回放高度稳定性与位姿覆盖率对比：无地面约束高度跨度 22.99 m，固定平面约束降至 22.43 cm，自适应平面约束进一步收敛至 8.33 cm（99.65% 位姿覆盖率）。*

### 3. 地图页离线平面回环优化

对于回放时开启**保存原始扫描**建出的地图，在**地图管理**页点击**回环优化**即可后台运行离线平面位姿图后端（`GTSAM` + `small_gicp`），展示回环候选核验表与重访处墙面前后对比图，确认后另存为派生地图版本而不破坏原图。下图为一段 611 m 实车走廊闭环实测：终点水平漂移 `2.52 m`（航向 `-1.05°`）被有效闭合，重访处墙面中位误差从 `42.2 cm` 降至 `6.4 cm`（90% 分位 `243.3 → 15.5 cm`）。

![离线平面回环优化前后对比](robot_console/docs/images/loop_optimization.png)

### 4. Nav2 闭环导航与多规划器/控制器基准测试

**导航**页支持载入任意仿真或实车保存的地图（导入纯 `.pcd` 时自动投影 2D 栅格，实车地图可按 2D 栅格一键生成 Gazebo 墙体场景），启动 Gazebo Fortress 与 Nav2 栈。界面内置 10 组 Nav2 参数变体（`sim` 默认基线、`amcl_sensor` / `amcl_motion` / `amcl_both` 3 组 AMCL 调优消融变体，以及 **NavFn / Smac / Theta\*** 规划器 × **DWB / MPPI** 控制器 6 组组合，如 `navfn_dwb`、`smac_mppi`），并可切换 **AMCL** 或**真值定位**；在 2D 栅格上设置初始位姿与多航点任务，叠加全局/局部代价地图、在线调节 Nav2 导航速度倍率（`0.5×–4.0×`，经 `/speed_limit` 缩放）并切换点云/实体场景。所有导航任务在**实验评估**页记录单目标点指标与 AMCL 定位误差曲线，支持**批量导航**重复对比（支持 `set_pose` 快速复位与故障自动重启回退）及 CSV / PNG 导出。

<p>
  <img src="robot_console/docs/images/exp_nav_warehouse_comparison.png" width="49%" alt="仓库 7 目标点 N=3 批量导航对比：NavFn+DWB 与 Smac+MPPI 在 AMCL / 真值定位下的耗时、路径长度、到点误差与恢复次数">
  <img src="robot_console/docs/images/exp_amcl_ablation.png" width="49%" alt="仓库 AMCL 传感器/运动模型参数消融实验：default / sensor / motion / both 定位误差对比">
</p>

*左：仓库 7 目标点 N=3 批量导航对比（M1/M2 地图上 NavFn+DWB 与 Smac+MPPI 在 AMCL/真值定位下的任务耗时、行驶路径长度、平均到点误差与每轮恢复次数，误差棒为样本标准差）。右：仓库 AMCL 参数消融（default / sensor / motion / both 的 AMCL 均值/最大误差与最大到点误差，虚线为 0.25 m 目标容差）。*

## 插件扩展与友链

控制台内置统一的 **Plugin Interface v1** 宿主（`plugin.yaml`、`/api/ext/<id>`、`window.RobotConsole` SDK、每插件独立 Python 虚拟环境、后台作业队列与默认停用信任模型；插件设置保存后即时生效，启停、更新与卸载需重启控制台生效，卸载时可选彻底清理数据与 venv；启动时设置 `ROBOT_CONSOLE_NO_PLUGINS=1` 可一键禁用全部插件）。

运行时仅按 `BUNDLED_PLUGIN_IDS` 默认加载 **`ai_assistant`**（AI 助手）与 **`hello_console`**（最小示例插件）；仓库内其余插件源码与外部扩展（数据包转换、地图后处理、3D 地图评估、无真值回环检查、多会话地图拼接、多楼层导航、护眼主题、远程控制等）均通过独立的官方插件市场仓库分发，可在控制台 **插件 → 插件市场** 中按需一键安装（SHA-256 校验）或上传本地 `.zip` 包。

| 关联仓库 | 说明 |
|---|---|
| [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins) | 官方插件市场目录，收录 10 个扩展插件及各自的独立 README、源码与依赖说明 |

![控制台插件管理与官方插件市场界面](robot_console/docs/images/plugins_market.png)

开发自定义插件请参考：
- [robot_console/docs/plugins.md](robot_console/docs/plugins.md)（插件接口规范）
- [robot_console/docs/plugin-guidelines.md](robot_console/docs/plugin-guidelines.md)（插件开发与安全指南）
- `robot_console/plugins/hello_console`（最小前后端示例）
- [`slam-console-plugins/CONTRIBUTING.md`](https://github.com/Leonhart999/slam-console-plugins/blob/main/CONTRIBUTING.md)（向插件市场上架的提交流程）

## 典型使用流程

<details>
<summary><strong>流程 A：仿真建图 → 自主导航 → 批量基准实验</strong></summary>

1. 进入**建图**页，选择 `office` 或 `warehouse` 场景，启动**仿真**与 **FAST-LIO2**（或 **GLIM**），通过**自动航点**或 WASD/摇杆完成一圈巡航。
2. 点击**保存地图**，自动归档 3D 点云、2D Nav2 栅格、轨迹与元数据。
3. 进入**导航**页，选择刚才的地图以及规划/控制变体（如 `navfn_dwb`、`smac_mppi`）与定位模式（`AMCL` 或 `真值定位`），启动仿真和导航并在 2D 栅格上指定目标点。
4. 进入**实验评估**页查看 ATE/RPE 和 AMCL 误差曲线，或直接发起**批量建图 / 批量导航**重复实验并导出 CSV 与 PNG 图表。

</details>

<details>
<summary><strong>流程 B：实车 rosbag2 → 离线回环优化 → 虚拟场景导航验证</strong></summary>

1. 准备 ROS 2 rosbag2 数据包（逐帧 PCD 序列可用 `robot_console/tools/pcd_frames_to_bag.py` 转换；若为 ROS 1 `.bag`，可在插件市场按需安装 `bag_convert` 转换）。
2. 进入**数据回放**页选择数据包，点开**传感器配置**自动探测话题、逐点时间字段、ring 字段与 IMU 重力倾角/加速度单位，并按需在表单中填写雷达-IMU 外参；勾选**保存原始扫描**（仅 FAST-LIO2 支持，轮式小车建议同时开启**地面车辆约束**），以 `1×–4×` 回放至 FAST-LIO2 建图。
3. 保存地图后进入**地图管理**页，运行**回环优化**闭合平面漂移并另存派生版本，必要时按**逐帧证据**重投影或用画笔微调 2D 栅格（如需动态物体去除或倾斜地面分割，可在插件市场选装对应后处理插件）。
4. 在**导航**页打开优化后的地图，由其 2D 栅格一键生成仿真墙体场景，即可在实车环境布局上进行 Nav2 闭环导航验证。

</details>

## 工作原理

```text
浏览器（Vue 3、Three.js、ECharts）  <-- HTTP + WebSocket，127.0.0.1:8000 -->  robot_console（rclpy + FastAPI）
                                                                                 |  ROS 2 话题、服务、动作
                                                     Gazebo Fortress  /  FAST-LIO2 或 GLIM  /  Nav2 + AMCL  /  evo
                                                                                 |  ctx.api / ctx.jobs / 独立 venv
                                                                          内置与市场插件（Interface v1）
```

- **白名单进程组管理**：后端按 `robot_console/config/stacks.yaml` 白名单将仿真、SLAM、回放和导航作为独立进程组启停；前端只能请求预定义名称，无法传入任意命令行。
- **分层 SLAM 参数合成**：每次运行从 `robot_console/config/slam/` 按 `base → input → derived → options → console → user` 合成生效配置，并完整写入 `run.json`，便于事后追溯与跨实验对比。
- **高帧率 3D 网页流**：点云在后端增量体素化并以紧凑二进制差分推送，解决 WSLg 下 `rviz2` 累积地图掉到 ~3 fps 的问题。
- **安全联锁与全局控制**：遥控超过 `0.5 s` 无指令或网页断连自动停车；底部状态栏常驻**急停（E-STOP）**、**中断（Abort）**与**重启（Restart）**按钮——**急停**会锁定遥控（需手动解锁）、持续下发 `1 s` 零速度、取消 Nav2 目标、中止运行中的批量任务并停止航点驱动进程（`waypoints`，配置了 `stop_on_estop: true`）；**中断**一次性停止全部运行中的栈并取消后台与插件任务；**重启**用于重启控制台进程。

## 快速开始

### 方式一：Windows 一键安装器（Windows 10/11 推荐）

下载并运行中英双语 Windows 安装器（`SLAM-AutoNav-Console-Setup-x64.exe`）。安装器会自动部署桌面启动程序（`SLAM-AutoNav-Console.exe`）、创建桌面与开始菜单快捷方式（启动 / 停止 / 重启 / 日志 / 环境修复），并自动引导完成 WSL2 + Ubuntu 22.04 + ROS 2 Humble + 控制台环境安装（安装向导中可勾选中国大陆镜像加速）。

| 下载渠道 | Windows 完整安装器（`.exe`） | 校验文件 |
|---|---|---|
| **GitHub Releases（官方直链）** | [SLAM-AutoNav-Console-Setup-x64.exe](https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |
| **国内镜像 1（`ghfast.top`）** | [SLAM-AutoNav-Console-Setup-x64.exe](https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |
| **国内镜像 2（`gh-proxy.com`）** | [SLAM-AutoNav-Console-Setup-x64.exe](https://gh-proxy.com/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SLAM-AutoNav-Console-Setup-x64.exe) | [SHA256SUMS.txt](https://gh-proxy.com/https://github.com/Leonhart999/slam-autonav-console/releases/latest/download/SHA256SUMS.txt) |

> **说明**：首次安装时，安装向导会自动检测 WSL2 与 Ubuntu 22.04（若尚未启用 WSL2 会自动触发安装，启用后可能需要重启一次 Windows，再从开始菜单运行“安装或修复 WSL 环境”继续），随后自动在 WSL2 中执行 `install.sh`。使用第三方镜像下载后建议对照 `SHA256SUMS.txt` 校验哈希值。启动器命令行参数与本地构建方式见 [installer/README.md](installer/README.md)。

### 方式二：Ubuntu 22.04 / WSL2 命令行安装

环境要求：Ubuntu 22.04 `x86_64`（原生系统或 Windows 10/11 WSL2），具备 `sudo` 权限的普通用户，建议 16 GB 内存，约 10 GB 可用磁盘空间。

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/Leonhart999/slam-autonav-console.git
# 中国大陆镜像克隆：
# git clone https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console.git
bash slam-autonav-console/robot_console/install/install.sh          # 中国大陆可加 --cn 使用国内镜像
bash slam-autonav-console/robot_console/install/start_console.sh    # 启动控制台并打开 http://localhost:8000
```

安装脚本会自动部署 ROS 2 Humble、Gazebo Fortress、Nav2、Livox-SDK2、FAST-LIO2（固定版本加补丁）、Python 虚拟环境（`~/venvs/console`、`~/venvs/evo`，并按 best-effort 尝试安装 `~/venvs/loop`）及网页前端，并在末尾执行自检；已完成步骤会自动跳过，网络中断后重跑即可续装。详细选项和离线安装说明见 [robot_console/README.md](robot_console/README.md)（英文）。

也支持 Docker 一键构建运行：

```bash
docker compose build          # 中国大陆构建：docker compose build --build-arg CN=1（或 CN=1 docker compose build）
docker compose up -d
```

详见 [docker/README.md](docker/README.md)（英文；已在 WSL2 + Docker Engine 下验证，导航页暂未在容器内测试）。

## 可选组件与配置

- **GLIM**（带回环的因子图 SLAM）：从作者 PPA 安装 `ros-humble-glim-ros`（<https://koide3.github.io/glim/installation.html>）。针对仿真 16 线激光雷达的基础配置在 `sim_robot/config/glim`，控制台通过 `robot_console/config/slam/glim.yaml` 分层覆盖；回放专用的无 IMU 模式 `GLIM（仅激光）` 使用独立配置目录 `robot_console/config/glim_lidar_only` 与 `robot_console/config/slam/glim_lidar.yaml`。
- **港科大 4 楼西侧长走廊场景**（由 [SLABIM](https://github.com/HKUST-Aerial-Robotics/SLABIM) BIM 生成）：只需下载 `BIM.zip`（96 MB）。原 SharePoint 链接已失效，请从 Hugging Face 获取（国内镜像：`https://hf-mirror.com/datasets/BobH62/SLABIM/resolve/main/BIM.zip`）：

  ```bash
  wget https://huggingface.co/datasets/BobH62/SLABIM/resolve/main/BIM.zip
  python3 -m zipfile -e BIM.zip SLABIM        # 得到 SLABIM/BIM/4F/mesh/*.ply
  bash sim_robot/tools/make_hkust_models.sh SLABIM   # 在仓库目录 ~/ros2_ws/src/slam-autonav-console 下执行
  cd ~/ros2_ws                                       # 切回 ROS 2 工作区根目录重新编译
  colcon build --packages-select sim_robot
  ```

- **离线平面回环后端环境**：安装脚本默认会按 best-effort 自动创建 `~/venvs/loop` 并安装 `robot_console/install/requirements-loop.txt`（与系统 GLIM / GTSAM 隔离）；仅在自动安装失败或跳过时，才需手动安装该虚拟环境以启用**地图管理**页的**回环优化**（及命令行 `fastlio_loop_record`、`fastlio_loop`、`fastlio_loop_export`）。详见 [robot_console/docs/fastlio-loop-backend.md](robot_console/docs/fastlio-loop-backend.md)（英文）。
- **本机配置**：可在控制台左侧边栏底部的 **设置** 页直接修改数据目录、实验默认值、遥控限速与代理（自动原子写入 `~/.config/robot_console/console.yaml` 并保留注释与轮转备份），也可手动编辑该文件（示例见 `robot_console/config/user_console.example.yaml`）。地图、运行记录、日志、数据包、传感器配置、插件数据/环境及导出文件默认存放在 `~/robot_console_data`。

## 仓库结构

| 目录 | ROS 2 包 | 内容 |
|---|---|---|
| `robot_console/` | `robot_console` | 控制台后端（FastAPI + rclpy）、前端（`web/`）、插件宿主 + 市场客户端 + 内置插件（`plugins/`）、SLAM 分层配置规格、离线回环后端、安装脚本与测试 |
| `sim_robot/` | `sim_robot` | Gazebo 场景、差速小车（16 线激光雷达、IMU、真值）、点云适配、航点驱动、FAST-LIO2 / GLIM 配置 |
| `lidar_nav/` | `lidar_nav` | Nav2 启动文件与规划/控制参数变体、真值定位节点、3D → 2D 栅格投影、导航测试脚本 |
| `docker/` | — | Dockerfile、容器入口、容器配置与离线预取包指南 |
| `installer/` | — | Windows 桌面启动器（Go）、WSL2 自动引导脚本、Inno Setup 6 安装器脚本与图标资源 |

## 局限

- **仿真优先闭环**：导航默认在 Gazebo 中闭环运行，接真机需另行编写硬件进程与话题配置；实车数据可在**数据回放**页建图（`sqlite3` 存储；MCAP 需安装 `ros-humble-rosbag2-storage-mcap`），并由地图栅格生成仿真墙体场景进行导航测试。
- **双层场景范围**：本体自带的 `two_floor_office` 是静态场景预览和分层建图示例（网页预设当前启动一楼路线，二楼路线与示例包用于离线检查），本体不包含跨楼层定位、楼层切换或电梯调度；如需跨楼层自动乘梯导航，可从插件市场安装 `multi_floor_nav` 插件。
- **传感器配置覆盖范围**：网页新建的传感器配置当前作用于 FAST-LIO2 与带 IMU 的 GLIM，`GLIM（仅激光）`暂不走传感器适配器；对于扫描结束时刻打时间戳、逐点偏移为负的雷达（如部分 Velodyne 包），探测会给出提醒，适配器当前会将负偏移截为 `0`。
- **平面回环后端假设**：假设大致水平的单层地面环境，且要求建图时已勾选保存原始扫描；不要将其用于多楼层轨迹优化。
- **其他**：暂不支持独立导入离线轨迹；仅在 Ubuntu 22.04 + ROS 2 Humble（`x86_64`）上验证；使用 GLIM 保存地图会结束当次 GLIM 运行（因 GLIM 在退出时写出优化地图）。

## 发布说明

- [v0.7.0 发布说明](RELEASE_NOTES_v0.7.0.md)
- [变更日志](CHANGELOG.md)

## 第三方组件

下表列出控制台本体使用的第三方组件；各市场插件的上游依赖与许可证请见 [`Leonhart999/slam-console-plugins`](https://github.com/Leonhart999/slam-console-plugins)。

| 组件 | 许可证 | 获取方式 |
|---|---|---|
| [FAST_LIO](https://github.com/hku-mars/FAST_LIO)、ikd-Tree | GPL-2.0 | 安装脚本下载；`robot_console/install/patches/fast_lio-thesis.patch` 将点云订阅改为 reliable QoS，并增加仅激光模式、地面车辆约束、ring 越界检查与更大 IMU 队列 |
| Livox-SDK2、livox_ros_driver2 | MIT | 安装脚本下载 |
| 仓库、货架、托盘和推车模型（Gazebo Fuel；OpenRobotics、MovAi） | CC BY-NC 4.0 / CC BY-NC-ND 4.0 | 由 `sim_robot/tools/fetch_fuel_models.sh` 下载；仅限非商业用途。在线演示仅渲染建出的点云，不包含模型本身 |
| 港科大 4 楼建筑模型（SLABIM，Huang 等，ICRA 2025） | 数据集未注明 | 由你自行下载的 SLABIM 本地生成，仓库不包含 |
| [GLIM](https://github.com/koide3/glim) | MIT | 可选，从作者 PPA 安装 |
| [evo](https://github.com/MichaelGrupp/evo) | GPL-3.0 | 安装脚本装入独立虚拟环境（`~/venvs/evo`） |
| [GTSAM](https://github.com/borglab/gtsam) | BSD-3-Clause | 用于离线平面回环后端，装入独立虚拟环境（`~/venvs/loop`） |
| [small_gicp](https://github.com/koide3/small_gicp) | MIT | 用于离线平面回环后端，装入独立虚拟环境（`~/venvs/loop`） |

## 许可证

本仓库代码基于 MIT 许可证发布（见 [LICENSE](LICENSE)）。
