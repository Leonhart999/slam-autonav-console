# 凡猫测试学院｜仓储移动机器人测试实训平台

这是凡猫测试学院建设的仓储移动机器人软件测试实训产品，运行于 Ubuntu 22.04 + ROS 2 Humble。系统使用确定性差速运动学仿真，提供基础路径点控制和 Nav2 自动导航两种控制方式，并包含安全监督、故障注入、仓库地图、动态障碍、运行 Profile、通信故障、配置证据、RViz2 可视化和中文 Qt 操作台。

| 产品信息 | 内容 |
| --- | --- |
| 所属机构 | 凡猫测试学院 |
| 产品名称 | 仓储移动机器人测试实训平台 |
| 当前正式版本 | `0.5.0` |
| 发布日期 | 2026-08-21 |
| 产品定位 | ROS 2、Nav2、机器人功能测试与自动化测试实训 |

> `0.5.0` 新增独立 WMS Lite、PostgreSQL、REST API、业务主数据、搬运单、
> Outbox 和 Warehouse Console，并保留 `0.4.0` 的 ROS 2 SIL 能力。WMS 本版本
> 不会选车或调用 ROS 2；机器人执行 WMS 订单的闭环属于 `0.6.0`。

当前版本已经打通单机器人教学闭环：

```text
接收任务 → 前往取货点 → 前往投递点 → 返回充电区 → 完成
```

它适合用于 ROS 2 Topic、Service、Action、参数、TF、Nav2、安全机制和自动化测试教学，但不是生产级导航或功能安全系统。

仓库根目录已正式发布 `0.5.0` WMS Lite 业务层，提供 PostgreSQL、REST API、
业务位置、容器、搬运单、幂等、审计、Outbox 和 Warehouse Console。该业务层与
ROS 工作空间解耦；按统一版本规则，工作空间包版本同步提升到 `0.5.0`。运行方法见
[0.5.0 开发与运行说明](../docs/仓储移动机器人0.5.0开发与运行说明.md)。

## 当前状态

- 当前工作空间统一版本为 `0.5.0`。
- 13 个 ROS 2 软件包可完成构建。
- 165 项 ROS 包测试通过，并提供统一 SIL 栈 `launch_testing` 故障闭环测试。
- WMS Lite 的领域、契约、API、数据库、幂等和并发自动化测试通过。
- Warehouse Console 可查看位置、容器、订单，创建订单并查看真实时间线。
- 五个发布场景均已通过自动场景执行器生成 JSON、JUnit 和 Markdown 证据。
- Nav2 无界面模式已验证完整任务返回 `SUCCEEDED / COMPLETED`。
- Nav2 使用版本化 PGM/YAML 地图、`map_server`、AMCL 和动态 `map → odom`。
- 定位、任务、安全、指标和实训状态均提供结构化 ROS 接口。
- 仓库占据地图会同时用于全局规划、任务目标校验和静态激光回波生成，报告记录地图 ID 与 SHA-256。
- 已实现六种仓库班次场景、两类动态交通角色与三条跨区搬运预设。
- 货架内、地图外、未知区域或净空不足的任务目标会在进入 Nav2 前被拒绝。
- 自定义 Python 节点支持 Ctrl-C 干净退出。
- 0.4.0 新增统一 `sil/gazebo/hardware` profile；当前只有 `sil` 可运行，
  Gazebo 与实机 profile 会明确失败关闭，不会静默回退到 SIL。
- 0.4.0 新增传输故障代理、异常值/时间戳安全校验、硬件健康门禁、导航
  无进展检测与有限恢复、自动配置快照、资源指标和三项专项实训。

最后验证日期：2026-08-21。

### 0.5.0 实现状态

| 能力域 | 当前实现 | 状态 |
| --- | --- | --- |
| WMS Lite | 业务位置、地图点位、容器、SKU 摘要、搬运单、幂等、审计与 Outbox | 已实现 |
| Warehouse Console | 位置、容器、订单创建/查询和真实时间线 | 已实现 |
| WMS/WCS 契约 | `/api/v1`、OpenAPI、v1 事件信封、状态投影和稳定错误码 | 已实现 |
| 统一启动 | `warehouse_robot.launch.py` 统一选择 `sil/gazebo/hardware` 模式 | SIL 已实现 |
| 运行 Profile | YAML schema 校验、能力声明、关键 Topic 超时和失败关闭 | 已实现 |
| 硬件健康 | 检查激光、里程计、电量、急停和碰撞条，未就绪时拒绝任务 | 已实现 |
| 通信故障 | 延迟、抖动、丢包、连续断流、重复、乱序、冻结、时间戳和 NaN | 已实现 |
| 安全输入校验 | 新鲜度、非有限值、电量范围、扫描内容和消息时间戳校验 | 已实现 |
| 导航恢复 | 实际里程计位移看门狗、局部/全局代价地图清理、有限重规划 | 已实现 |
| 配置证据 | 软件、Git、ROS/RMW、模式、Profile、地图和配置 SHA-256 快照 | 已实现 |
| 指标与教学 | 恢复/故障指标、操作台状态与控制、3 项 0.4 专项实验 | 已实现 |
| 质量工具 | 统一栈测试、独立 ROS 域重复启动、长稳采样和覆盖率采集 | 工具已实现 |
| Gazebo/实机 | Profile 仅用于配置审查和失败关闭，尚无可运行适配器 | 未实现 |

这里的“已实现”表示 0.5.0 教学软件发布基线已有代码和自动化验证，不代表 WMS
已接入机器人，也不代表通过 Gazebo、HIL、真实机器人或功能安全验收。

## 版本与更新日志

- [VERSION](VERSION) 是工作空间当前版本的唯一基线。
- [CHANGELOG.md](CHANGELOG.md) 记录每个正式版本的新增、变更和修复。
- [VERSIONING.md](VERSIONING.md) 规定统一版本、语义化升级、CHANGELOG 格式、发布门禁和 Git 标签命名。

检查工作空间全部 ROS 2 包及 Python 包的版本是否与 `VERSION` 一致：

```bash
python3 scripts/check_version.py
```

后续开发内容先写入 `CHANGELOG.md` 的
`[Unreleased]`，只在形成正式发布时才同步提升所有包版本。

## 功能概览

- 差速运动积分以及 `/odom`、`/imu/data`、`/scan`、`/battery_state`。
- 12.0 m × 8.0 m 仓库占据地图、六组货架和五个作业站点。
- 仓库墙体、货架、未知区域和动态障碍的合成激光回波。
- NavFn 全局规划、DWB 局部规划、行为树恢复和速度平滑。
- 版本化 Warehouse V2 地图、AMCL 初始定位、协方差/时效健康门禁和重定位。
- Collision Monitor 前向减速/停止区，以及激光、里程计、电量和定位数据新鲜度门禁。
- 人员横穿、叉车穿行、人车混行、巷道封锁与站点占用场景。
- 搬运 Action：取货点 → 投递点 → 充电点；任务 ID、暂停、恢复、取消和阶段重试。
- 搬运目标的地图边界、占据状态和机器人净空预校验。
- 低电量拒单、任务中低电量返航和严重低电量中止。
- 安全速度通道、速度限幅、命令超时、急停和碰撞锁存。
- 故障应用、自动到期、手动清除和故障状态持久发布。
- RViz2 地图、货架、站点、机器人、轨迹、雷达、路径和 TF 可视化。
- 中文操作台：凡猫 Logo、适配常见电脑屏幕的标签页与滚动布局、班次场景切换、
  任务预设、安全输入、动态角色、故障注入和实时状态。
- YAML 场景执行器、五场景套件命令、确定性重置、碰撞计数和三格式测试证据。
- 任务指标、凡猫测试学院实训实验、检查点评分、报告导出和固定黄金 rosbag。
- 基础无界面、基础可视化和 Nav2 自动导航三种运行模式。
- 统一运行入口、硬件能力/健康状态和任务接单门禁。
- 激光、里程计、电池与 IMU 的延迟、抖动、丢包、断流、重复、乱序、冻结、
  未来/旧时间戳和 NaN 故障代理。
- 导航无进展看门狗、局部/全局代价地图清理、阶段重规划上限和恢复状态。
- 软件、Git、地图、参数、运行 profile 的自动配置快照及 SHA-256。
- 独立 WMS Lite、PostgreSQL 持久化、业务位置/容器/搬运单、幂等 API、审计、
  Outbox、事件契约和 Warehouse Console。

| 软件包 | 类型 | 主要功能 |
|---|---|---|
| `warehouse_robot_interfaces` | 接口包 | 定义整个系统共用的 Message、Service 和 Action |
| `warehouse_robot_bringup` | 启动配置包 | 保存参数、地图和 Launch 文件，统一启动机器人系统 |
| `warehouse_robot_simulation` | 仿真包 | 模拟差速机器人、传感器、障碍物和仓库场景 |
| `warehouse_robot_hardware` | 硬件抽象包 | 管理 SIL/Gazebo/实机运行模式及硬件健康状态 |
| `warehouse_robot_localization` | 定位监控包 | 监控 AMCL 位姿、协方差、时效、地图版本和初始化状态 |
| `warehouse_robot_fault_injection` | 业务故障注入包 | 注入低电量、雷达丢失、IMU 漂移等确定性故障 |
| `warehouse_robot_transport_faults` | 通信故障包 | 注入延迟、抖动、丢包、乱序、时间戳异常等通信故障 |
| `warehouse_robot_safety` | 安全控制包 | 对速度、安全输入和传感器健康状态进行最终仲裁 |
| `warehouse_robot_mission` | 任务管理包 | 执行取货、投递、返充任务，并封装 Nav2 导航 |
| `warehouse_robot_metrics` | 指标与实训包 | 采集任务指标、生成报告并管理课程实验 |
| `warehouse_robot_diagnostics` | 诊断证据包 | 生成配置快照、版本指纹、校验和和系统指标 |
| `warehouse_robot_visualization` | 可视化包 | 提供 RViz 仓库场景和中文 Qt 操作台 |
| `warehouse_robot_tests` | 自动化测试包 | 执行场景测试、测试套件和测试结果输出 |

## 系统架构

```mermaid
flowchart LR
    UI["命令行 / 中文操作台"] --> Mission["warehouse_mission<br/>ExecuteMission Action"]
    Mission --> Nav2["Nav2<br/>NavFn + DWB + BT"]
    Nav2 --> Raw["/cmd_vel_nav_raw"]
    Raw --> Smooth["velocity_smoother"]
    Smooth --> Collision["collision_monitor"]
    Collision --> NavCmd["/cmd_vel_nav"]
    NavCmd --> Safety["safety_supervisor<br/>数据新鲜度与复位门禁"]
    Safety --> Cmd["/cmd_vel"]
    Cmd --> Sim["warehouse_simulation"]

    Map["版本化地图 + map_server"] --> AMCL["AMCL<br/>map → odom"]
    Map --> Nav2
    AMCL --> Loc["定位健康"]
    Loc --> Mission
    Loc --> Safety
    Map --> Mission
    Map --> Sim
    Sim --> RawSensors["/warehouse/raw/scan<br/>/warehouse/raw/odom<br/>/warehouse/raw/battery_state<br/>/warehouse/raw/imu/data"]
    RawSensors --> Proxy["传输故障代理"]
    Proxy --> Sensors["/scan /odom<br/>/battery_state /imu/data"]
    Sensors --> Nav2
    Sensors --> Safety
    Sensors --> Profile
    Profile["运行 Profile / 硬件健康"] --> Mission
    Recovery["无进展检测 / 清图 / 重规划"] --> Mission
    Fault["fault_injector"] --> Sim
    Estop["急停 / 碰撞条"] --> Safety
    Test["YAML 场景执行器"] --> Mission
    Mission --> Metrics["指标 / 报告 / 实训证据"]
```

正常 Nav2 速度链路为：

```text
controller_server → /cmd_vel_nav_raw → velocity_smoother
                  → /cmd_vel_collision_in → collision_monitor
                  → /cmd_vel_nav → safety_supervisor
                  → /cmd_vel → warehouse_simulation
```

任何进入模拟底盘的速度都必须经过安全监督节点。

## 软件包结构

| 包 | 作用 |
| --- | --- |
| `warehouse_robot_interfaces` | 搬运/场景 Action，以及任务、安全、硬件、故障、恢复、配置和指标接口 |
| `warehouse_robot_simulation` | 差速运动学、传感器、安全输入、地图激光回波和多角色动态场景 |
| `warehouse_robot_safety` | 速度限幅、命令超时、碰撞和急停锁存 |
| `warehouse_robot_mission` | 基础路径点控制、Nav2 任务封装和目标地图校验 |
| `warehouse_robot_fault_injection` | 可控、可定时清除的教学故障 |
| `warehouse_robot_bringup` | 统一参数和三种启动入口 |
| `warehouse_robot_visualization` | 仓库地图、TF、Marker、轨迹、RViz 配置和中文操作台 |
| `warehouse_robot_localization` | AMCL 初始位姿、定位协方差/时效健康和重定位服务 |
| `warehouse_robot_metrics` | 任务指标、报告导出、实训控制器和检查点评分 |
| `warehouse_robot_tests` | YAML 场景执行、三格式证据和完整栈系统测试 |
| `warehouse_robot_hardware` | `sil/gazebo/hardware` profile 校验、能力发现和输入健康状态 |
| `warehouse_robot_transport_faults` | 白名单传感器 Topic 的确定性通信、时间与内容故障代理 |
| `warehouse_robot_diagnostics` | 配置快照、软件/地图/运行模式指纹和进程资源指标 |

工作空间主要目录：

```text
warehouse_robot_ws/
├── docker/          # Dockerfile、图形启动和构建验证脚本
├── bags/golden/     # 0.3.0 固定回放数据、清单和校验信息
├── maps/            # 地图说明；可发布资产安装在 bringup/maps
├── scenarios/       # 基线、人车混行、巷道封锁、站点占用和低电量场景
├── scripts/         # 版本一致性、重复启动、长稳采样等工作空间工具
├── src/             # 13 个 ROS 2 软件包
├── test_cases/      # SIL 功能测试与实机功能测试工作簿
├── training/        # 实训实验定义和统一评分规则
├── CHANGELOG.md     # 正式版本更新记录
├── VERSION          # 当前统一版本
├── VERSIONING.md    # 版本选择和发布规则
└── README.md
```

`build/`、`install/` 和 `log/` 是本地构建产物，不应提交。

## 环境要求

- Ubuntu 22.04 LTS。
- ROS 2 Humble Desktop。
- Python 3.10。
- Nav2 Humble 版本。
- 图形模式需要 RViz2、PyQt5 和可用的 X11/XWayland `$DISPLAY`。
- Docker 图形模式需要 Docker Engine，并允许脚本临时授权容器访问 X Server。

## 快速开始

构建工作空间：

```bash
cd examples/warehouse_robot_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

推荐先使用 0.5.0 统一 SIL 入口验证：

```bash
ros2 launch warehouse_robot_bringup warehouse_robot.launch.py \
  mode:=sil rviz:=false panel:=false
```

就绪后应看到 `warehouse_sil_v1` Profile、硬件输入健康和 Nav2 生命周期均完成
激活。可在另一终端快速确认：

```bash
ros2 topic echo /warehouse/hardware_status --once
ros2 topic echo /warehouse/navigation_ready --once
ros2 topic echo /warehouse/configuration_snapshot --once
```

兼容的原 Nav2 入口仍可使用：

```bash
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py \
  rviz:=false panel:=false scenario:=normal_operation \
  dynamic_obstacle:=false
```

新终端中加载环境并下发默认任务：

```bash
cd examples/warehouse_robot_ws
source /opt/ros/humble/setup.bash
source install/setup.bash

ros2 action send_goal \
  /warehouse/execute_mission \
  warehouse_robot_interfaces/action/ExecuteMission \
  "{pickup: {x: -4.7, y: 0.95, theta: 0.0}, dropoff: {x: 4.8, y: 3.1, theta: 3.1416}, charger: {x: -5.0, y: -3.1, theta: 0.0}}" \
  --feedback
```

预期结果：

```text
Goal accepted
GO_PICKUP → GO_DROPOFF → RETURN_CHARGER
success: true
final_state: COMPLETED
Goal finished with status: SUCCEEDED
```

## 运行模式

### 0.4 统一运行入口（开发态）

```bash
# 当前可执行模式
ros2 launch warehouse_robot_bringup warehouse_robot.launch.py mode:=sil

# 显式指定 profile；省略时按 mode 选择内置 profile
ros2 launch warehouse_robot_bringup warehouse_robot.launch.py \
  mode:=sil hardware_profile:=/absolute/path/to/sil.yaml
```

统一入口参数包括 `mode`、`hardware_profile`、`rviz`、`panel`、`scenario`、
`dynamic_obstacle` 和 `transport_faults`。`transport_faults` 在统一 SIL 入口默认
开启；仿真传感器先发布到 `/warehouse/raw/*`，经白名单代理后再进入原标准 Topic。

当前模式可用性：

| `mode` | 状态 | 行为 |
| --- | --- | --- |
| `sil` | 可用 | 启动确定性仿真、Nav2、安全、硬件健康、诊断与故障代理 |
| `gazebo` | 尚未交付 | profile 校验后明确报错退出，不回退到 SIL |
| `hardware` | 软件参考 profile，未接实机 | 明确报错退出；需冻结真实设备和安全审批 |

原有三个入口继续兼容：

| 模式 | 启动命令 | 导航方式 | 用途 |
| --- | --- | --- | --- |
| 基础无界面 | `warehouse_mvp.launch.py` | 简化路径点控制器 | Topic、Service、Action、安全和快速回归 |
| 基础可视化 | `warehouse_visual.launch.py` | 简化路径点控制器 | RViz、操作台和基础控制教学 |
| Nav2 自动导航 | `warehouse_nav2.launch.py` | NavFn + DWB + BT | 全局规划、局部避障和完整演示 |

### 基础无界面模式

```bash
ros2 launch warehouse_robot_bringup warehouse_mvp.launch.py
```

该模式不启动地图可视化和 Nav2，适合验证简化路径点控制、安全链路与故障接口。

### 基础可视化模式

```bash
ros2 launch warehouse_robot_bringup warehouse_visual.launch.py
```

可关闭窗口，只保留可视化数据节点：

```bash
ros2 launch warehouse_robot_bringup warehouse_visual.launch.py \
  rviz:=false panel:=false
```

### Nav2 自动导航模式

```bash
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py
```

默认会启动 RViz2、中文操作台和“人车混行”场景。启动参数如下：

| 参数 | 默认值 | 作用 |
| --- | --- | --- |
| `rviz` | `true` | 是否启动 RViz2 |
| `panel` | `true` | 是否启动中文操作台 |
| `scenario` | `mixed_traffic` | 初始仓库班次场景 |
| `dynamic_obstacle` | `true` | 是否启动所选场景中的动态角色 |
| `map` | 安装目录下 `warehouse_v2.yaml` | `map_server` 加载的版本化地图 YAML |

常用组合：

```bash
# 只启动 RViz，不启动操作台
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py panel:=false

# 无界面运行，仍会发布地图、TF 和 Marker 数据
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py \
  rviz:=false panel:=false

# 正常班次，只验证静态仓库导航
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py \
  scenario:=normal_operation dynamic_obstacle:=false
```

## 系统检查

```bash
ros2 node list
ros2 topic list -t
ros2 service list -t
ros2 action list -t
```

检查 Nav2 生命周期：

```bash
ros2 lifecycle get /controller_server
ros2 lifecycle get /planner_server
ros2 lifecycle get /bt_navigator
```

这些节点正常运行时应处于 `active` 状态。

观察关键数据：

```bash
ros2 topic echo /warehouse/mission_state
ros2 topic echo /warehouse/mission_status
ros2 topic echo /warehouse/localization_status
ros2 topic echo /warehouse/safety_status
ros2 topic echo /warehouse/hardware_status --once
ros2 topic echo /warehouse/transport_fault_status --once
ros2 topic echo /warehouse/recovery_status --once
ros2 topic echo /warehouse/configuration_snapshot --once
ros2 topic echo /warehouse/system_metrics --once
ros2 topic echo /odom
ros2 topic echo /scan --once
ros2 topic hz /cmd_vel
ros2 topic echo /diagnostics
```

## ROS 2 接口

### Topic

| Topic | 类型 | 说明 |
| --- | --- | --- |
| `/map` | `nav_msgs/msg/OccupancyGrid` | Nav2 使用的仓库占据地图 |
| `/warehouse/map` | `nav_msgs/msg/OccupancyGrid` | 教学可视化地图 |
| `/odom` | `nav_msgs/msg/Odometry` | 模拟里程计和机器人位姿 |
| `/imu/data` | `sensor_msgs/msg/Imu` | 模拟姿态和角速度 |
| `/scan` | `sensor_msgs/msg/LaserScan` | 墙体、货架、动态障碍和故障障碍的 360° 合成扫描 |
| `/battery_state` | `sensor_msgs/msg/BatteryState` | 0～1 范围的剩余电量 |
| `/warehouse/raw/scan` | `sensor_msgs/msg/LaserScan` | 启用通信故障代理时的仿真原始激光 |
| `/warehouse/raw/odom` | `nav_msgs/msg/Odometry` | 启用通信故障代理时的仿真原始里程计 |
| `/warehouse/raw/battery_state` | `sensor_msgs/msg/BatteryState` | 启用通信故障代理时的仿真原始电量 |
| `/warehouse/raw/imu/data` | `sensor_msgs/msg/Imu` | 启用通信故障代理时的仿真原始 IMU |
| `/bumper` | `std_msgs/msg/Bool` | 手动或几何碰撞触发状态 |
| `/emergency_stop` | `std_msgs/msg/Bool` | 模拟急停输入 |
| `/cmd_vel_nav_raw` | `geometry_msgs/msg/Twist` | Nav2 控制器原始速度 |
| `/cmd_vel_collision_in` | `geometry_msgs/msg/Twist` | 速度平滑后的 Collision Monitor 输入 |
| `/cmd_vel_nav` | `geometry_msgs/msg/Twist` | Collision Monitor 裁决后、安全监督前的速度 |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 最终安全速度 |
| `/warehouse/mission_state` | `std_msgs/msg/String` | 当前任务阶段或结果状态 |
| `/warehouse/mission_status` | `warehouse_robot_interfaces/msg/MissionStatus` | 任务 ID、阶段、进度、错误码、重试和当前位姿 |
| `/warehouse/localization_status` | `warehouse_robot_interfaces/msg/LocalizationStatus` | AMCL 健康、协方差、年龄、地图 ID 和校验和 |
| `/warehouse/safety_status` | `warehouse_robot_interfaces/msg/SafetyStatus` | 安全裁决、锁存、输入状态和关键数据年龄 |
| `/warehouse/hardware_status` | `warehouse_robot_interfaces/msg/HardwareStatus` | 运行模式、profile、能力、缺失输入和健康状态 |
| `/warehouse/transport_fault_status` | `warehouse_robot_interfaces/msg/TransportFaultStatus` | 当前传输故障、种子、剩余时间和实际统计 |
| `/warehouse/mission_waypoints` | `geometry_msgs/msg/PoseArray` | 操作台当前取货点、投递点和充电区的 RViz 预览 |
| `/warehouse/recovery_status` | `warehouse_robot_interfaces/msg/RecoveryStatus` | 恢复策略、任务/阶段、次数、触发错误与结果 |
| `/warehouse/configuration_snapshot` | `warehouse_robot_interfaces/msg/ConfigurationSnapshot` | 当前配置证据 ID、路径和 SHA-256 |
| `/warehouse/system_metrics` | `warehouse_robot_interfaces/msg/SystemMetrics` | 诊断节点进程 CPU、峰值常驻内存和发布频率 |
| `/warehouse/mission_metrics` | `warehouse_robot_interfaces/msg/MissionMetrics` | 任务结果、耗时、距离、安全/恢复/重试、配置、Profile 和传输故障统计 |
| `/warehouse/training_status` | `warehouse_robot_interfaces/msg/TrainingStatus` | 实验、步骤、进度、评分和报告路径 |
| `/warehouse/navigation_ready` | `std_msgs/msg/Bool` | 全部 Nav2 导航生命周期节点已激活 |
| `/warehouse/path` | `nav_msgs/msg/Path` | 实际运动轨迹 |
| `/plan` | `nav_msgs/msg/Path` | Nav2 全局路径 |
| `/local_plan` | `nav_msgs/msg/Path` | Nav2 局部路径 |
| `/diagnostics` | `diagnostic_msgs/msg/DiagnosticArray` | 安全、定位、硬件 Profile 等标准诊断 |
| `/fault_injection/state` | `warehouse_robot_interfaces/msg/FaultState` | 当前故障状态，使用 transient-local QoS |
| `/simulation/scenario_state` | `std_msgs/msg/String` | 当前班次场景，使用 transient-local QoS |
| `/simulation/scenario_markers` | `visualization_msgs/msg/MarkerArray` | 人员、叉车及其标签 |
| `/simulation/dynamic_obstacle_enabled` | `std_msgs/msg/Bool` | 当前场景动态角色是否在运行 |
| `/simulation/dynamic_obstacle` | `geometry_msgs/msg/PointStamped` | 首个动态角色的兼容位置接口 |

### Service

| Service | 类型 | 说明 |
| --- | --- | --- |
| `/simulation/set_emergency_stop` | `std_srvs/srv/SetBool` | 触发或释放急停输入 |
| `/simulation/set_bumper` | `std_srvs/srv/SetBool` | 触发或释放碰撞条 |
| `/simulation/set_dynamic_obstacle` | `std_srvs/srv/SetBool` | 启动、暂停或重放当前场景的动态角色 |
| `/simulation/set_scenario` | `warehouse_robot_interfaces/srv/SetScenario` | 在运行时切换仓库班次场景 |
| `/simulation/reset` | `std_srvs/srv/Trigger` | 将仿真位姿、场景角色、碰撞计数和安全输入确定性复位 |
| `/warehouse/localization/reset` | `std_srvs/srv/Trigger` | 重新发布获批初始位姿并等待 AMCL 收敛 |
| `/safety/reset` | `warehouse_robot_interfaces/srv/ResetSafety` | 安全条件满足后解除锁存 |
| `/warehouse/control_mission` | `warehouse_robot_interfaces/srv/ControlMission` | 按任务 ID 暂停、恢复或取消任务 |
| `/warehouse/export_report` | `warehouse_robot_interfaces/srv/ExportReport` | 导出指标汇总 JSON 和 Markdown 报告 |
| `/warehouse/control_training` | `warehouse_robot_interfaces/srv/ControlTraining` | 启动实验、提交检查点、评分或重置实训会话 |
| `/warehouse/transport_fault/apply` | `warehouse_robot_interfaces/srv/ApplyTransportFault` | 对白名单传感器应用确定性通信/数据故障 |
| `/warehouse/transport_fault/clear` | `warehouse_robot_interfaces/srv/ClearTransportFault` | 清除代理状态并保留最近一次审计计数 |
| `/warehouse/configuration/capture` | `warehouse_robot_interfaces/srv/CaptureConfiguration` | 手动生成脱敏配置快照与校验和 |
| `/warehouse/hardware/reset` | `warehouse_robot_interfaces/srv/ResetHardware` | 清理硬件健康历史并重新执行输入门禁 |
| `/fault_injector/apply` | `warehouse_robot_interfaces/srv/ApplyFault` | 应用故障 |
| `/fault_injector/clear` | `warehouse_robot_interfaces/srv/ClearFault` | 清除故障 |

### Action

| Action | 类型 | 说明 |
| --- | --- | --- |
| `/warehouse/execute_mission` | `warehouse_robot_interfaces/action/ExecuteMission` | 完整取货、投递和返航任务 |
| `/warehouse/run_scenario` | `warehouse_robot_interfaces/action/RunScenario` | 执行 YAML 场景并输出自动判定证据 |
| `/navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | Nav2 单航点导航，由任务节点调用 |

`ExecuteMission` 目标包含 `pickup`、`dropoff` 和 `charger` 三个 `Pose2D`；反馈包含当前阶段、总体进度和当前位置；结果包含成功标志、最终状态和说明。

### 0.4 故障与证据命令

```bash
# 1.5 秒激光连续断流；相同 seed 可重复
ros2 run warehouse_robot_transport_faults transport_fault_control apply \
  --target scan --fault burst_drop --duration 1.5 --seed 42

# 注入旧里程计时间戳，安全原因应出现 odom_timestamp_stale
ros2 run warehouse_robot_transport_faults transport_fault_control apply \
  --target odom --fault past_stamp --value 2.0 --duration 2.0 --seed 42

ros2 run warehouse_robot_transport_faults transport_fault_control clear
ros2 run warehouse_robot_diagnostics capture_configuration \
  --reason manual-verification
```

支持的代理对象为 `scan`、`odom`、`battery`、`imu`；故障类型为 `delay`、
`jitter`、`drop`、`burst_drop`、`duplicate`、`reorder`、`freeze`、
`future_stamp`、`past_stamp` 和 `invalid_value`。代理不会接管最终 `/cmd_vel`、
物理急停或安全 PLC 通道。

### 0.4 Profile、恢复与配置证据

在启动前校验 SIL Profile：

```bash
ros2 run warehouse_robot_hardware validate_hardware_profile \
  src/warehouse_robot_hardware/config/profiles/sil.yaml
```

运行中可查看 Profile 能力和缺失输入；`ready=false` 时统一入口的任务节点拒绝
新任务：

```bash
ros2 topic echo /warehouse/hardware_status --once
ros2 service call /warehouse/hardware/reset \
  warehouse_robot_interfaces/srv/ResetHardware \
  "{clear_health_history: true}"
```

导航阶段连续 12 秒没有达到最小实际位移，且机器人仍未进入目标容差时，会发布
`/warehouse/recovery_status`，依次清理局部和全局代价地图，然后在
`stage_retry_count` 上限内重新规划。恢复超限后以稳定错误码
`ERROR_NAVIGATION_STALLED=206` 结束任务。

诊断节点在模式、Profile 和地图信息齐备后自动生成一次配置快照，也可手动采集：

```bash
ros2 run warehouse_robot_diagnostics capture_configuration \
  --reason before-training
```

默认 JSON 输出到 `/tmp/warehouse_robot_reports/configuration/`。快照包含配置文件
校验和与允许列出的 ROS 环境信息；名称包含 `password`、`secret`、`token`、
`credential` 或 `serial` 的硬件字段会被替换为 `REDACTED`。

## 地图感知导航

Warehouse V2 由同一确定性布局生成器导出为 PGM/YAML，Nav2 模式由
`nav2_map_server` 以 transient-local QoS 发布到 `/map`；场景地图单独发布到
`/warehouse/map`，供仿真雷达和目标校验使用：

- 尺寸：12.0 m × 8.0 m。
- 分辨率：0.05 m/cell。
- 原点：`(-6.0, -4.0)`。
- 内容：仓库边界、六组双排货架、交通标线和五个作业站点。
- 站点：充电区 C01、收货区 R01、拣选位 P01、发货区 S01、缓存区 B01。
- 任务点：RViz 使用绿色“①取货点”、橙色“②投递点”和蓝色“③充电区”立柱、
  朝向箭头及坐标文字标注；切换操作台任务预设或修改坐标时实时更新。
- 地图 ID：`WAREHOUSE_V2`。
- PGM SHA-256：`c28306e48c6437fc70ce643731f308e2b07f7ad7a7684f695a19fc9678f5bfae`。
- 坐标关系：AMCL 动态发布 `map → odom`；仿真发布 `odom → base_link`。

地图有四种用途：

1. `map_server` 为 AMCL 和 NavFn 全局代价地图提供发布版地图。
2. 场景地图为仿真节点提供静态激光回波，并承载巷道封锁和站点占用变化。
3. 任务节点在接受任务前，用场景地图和机器人净空半径检查三个任务目标。
4. 定位健康节点检查 AMCL 协方差、数据年龄和动态 TF；未收敛时禁止任务。

操作台的“AMCL 初始位姿与重定位”区域可直接输入 X、Y 和朝向并发布；也可在
命令行发送任意初始位姿，或按发布配置重置为默认位姿：

```bash
ros2 topic pub --once /initialpose \
  geometry_msgs/msg/PoseWithCovarianceStamped \
  "{header: {frame_id: map}, pose: {pose: {position: {x: 0.0, y: 0.0}, orientation: {w: 1.0}}}}"

ros2 service call /warehouse/localization/reset std_srvs/srv/Trigger '{}'
```

默认机器人半径和目标净空半径均为 0.22 m。任务会在以下情况被拒绝：

- 当前已有任务执行。
- 尚未收到里程计，或 Nav2/地图尚未就绪。
- AMCL 未初始化、定位过期或协方差超过阈值。
- 电量不高于低电量阈值。
- 任一目标位于地图外、占据区、未知区或净空不足区域。

下面的取货点位于货架中心，应返回 `Goal was rejected`：

```bash
ros2 action send_goal \
  /warehouse/execute_mission \
  warehouse_robot_interfaces/action/ExecuteMission \
  "{pickup: {x: -2.35, y: 0.0, theta: 0.0}, dropoff: {x: 4.8, y: 3.1, theta: 3.1416}, charger: {x: -5.0, y: -3.1, theta: 0.0}}"
```

## 任务 ID、暂停、恢复和取消

每个搬运任务都会获得 `M-XXXXXXXXXXXX` 形式的唯一 ID，并通过
`/warehouse/mission_status` 发布。任务节点保留原有 `ExecuteMission.action`
用法，同时用 `ControlMission.srv` 提供稳定控制接口。

暂停当前任务（将当前 MissionStatus 中的 ID 替换到请求内）：

```bash
ros2 service call /warehouse/control_mission \
  warehouse_robot_interfaces/srv/ControlMission \
  "{mission_id: 'M-XXXXXXXXXXXX', command: 1}"
```

`command: 1/2/3` 分别表示 `PAUSE/RESUME/CANCEL`。暂停会取消当前 Nav2 子目标
并进入 `PAUSED`，恢复会从尚未完成的业务阶段重新规划；取消会清理子目标并以
稳定错误码结束。Nav2 阶段失败按 `stage_retry_count` 重试；无进展时先发布恢复
状态并清理局部/全局代价地图，超限后进入 `FAILED`。

## 仓库 V2 场景与动态避障

系统支持六个可确定性重复的班次场景：

| 场景 ID | 操作台名称 | 行为 |
| --- | --- | --- |
| `normal_operation` | 正常班次 | 仅使用基础仓库地图 |
| `pedestrian_crossing` | 人员横穿 | 行人南北穿越中央交叉口 |
| `forklift_crossing` | 叉车穿行 | 叉车沿南侧东西货运通道往返 |
| `mixed_traffic` | 人车混行 | 行人与叉车同时运行，Nav2 默认场景 |
| `aisle_blocked` | 巷道封锁 | 向占据地图加入一处封锁区，触发改道规划 |
| `station_occupied` | 发货站占用 | 阻塞 S01，相关任务在下发前被拒绝 |

在运行时切换场景：

```bash
ros2 service call \
  /simulation/set_scenario \
  warehouse_robot_interfaces/srv/SetScenario \
  "{scenario_name: 'aisle_blocked'}"
```

场景切换会同步到 `/simulation/scenario_state`。巷道封锁和站点占用会重建 `/map`；行人与叉车则会：

- 显示为 RViz 中的红色行人和黄色叉车。
- 投影到 `/scan`。
- 进入 Nav2 局部代价地图。
- 在与机器人发生几何接触时触发 `/bumper`。

暂停并重新播放当前场景的所有动态角色：

```bash
ros2 service call \
  /simulation/set_dynamic_obstacle \
  std_srvs/srv/SetBool \
  "{data: false}"

ros2 service call \
  /simulation/set_dynamic_obstacle \
  std_srvs/srv/SetBool \
  "{data: true}"
```

动态角色只通过激光进入局部代价地图，由 DWB 减速、停车或绕行。静态封锁物会写入全局占据地图，使 NavFn 直接规划替代路线。

操作台还提供“拣选位→发货区”、“收货区→缓存区”和“西侧→东侧”三条任务预设，仍可手工修改三个航点。

## 急停、碰撞与安全复位

Collision Monitor 先根据前向减速区和停止区处理速度，安全监督节点再执行最终
限幅、命令看门狗和关键输入新鲜度检查。Nav2 模式要求 `/scan`、`/odom`、
`/battery_state` 和定位状态持续新鲜；任一数据过期或定位不健康时，最终
`/cmd_vel` 强制为零并发布明确原因。急停或碰撞会额外进入锁存状态。

触发急停：

```bash
ros2 service call \
  /simulation/set_emergency_stop \
  std_srvs/srv/SetBool \
  "{data: true}"
```

物理输入仍然有效、关键数据仍过期或定位仍不健康时，调用 `/safety/reset` 会
失败。正确恢复顺序是先恢复数据并释放输入，再人工复位：

```bash
ros2 service call \
  /simulation/set_emergency_stop \
  std_srvs/srv/SetBool \
  "{data: false}"

ros2 service call \
  /safety/reset \
  warehouse_robot_interfaces/srv/ResetSafety \
  "{}"
```

碰撞条可用相同方式操作：

```bash
ros2 service call /simulation/set_bumper std_srvs/srv/SetBool "{data: true}"
ros2 service call /simulation/set_bumper std_srvs/srv/SetBool "{data: false}"
```

## 故障注入

故障注入节点同一时间管理一个故障。`duration_sec > 0` 时自动清除，`duration_sec = 0` 时保持到人工清除。

| 故障 | 效果 |
| --- | --- |
| `scan_dropout` | 停止发布 `/scan` |
| `imu_drift` | 在 IMU 角速度中加入偏移 |
| `odom_jump` | 在发布的里程计 X 位置中加入跳变量 |
| `battery_low` | 将发布电量限制到指定值 |
| `front_obstacle` | 在机器人正前方生成指定距离的激光障碍 |

将电量强制为 10%，持续 5 秒：

```bash
ros2 service call \
  /fault_injector/apply \
  warehouse_robot_interfaces/srv/ApplyFault \
  "{fault_type: 'battery_low', value: 0.1, duration_sec: 5.0}"
```

让雷达停止发布，直到手动清除：

```bash
ros2 service call \
  /fault_injector/apply \
  warehouse_robot_interfaces/srv/ApplyFault \
  "{fault_type: 'scan_dropout', value: 0.0, duration_sec: 0.0}"

ros2 service call \
  /fault_injector/clear \
  warehouse_robot_interfaces/srv/ClearFault \
  "{}"
```

中文操作台中所有会触发 ROS 2 交互的按钮都会先在“操作日志”中显示参数对应、
可复制执行的命令，包括搬运任务的 `ros2 action send_goal`、初始位姿的
`ros2 topic pub --once`，以及定位、场景、动态角色、任务控制、安全输入、普通/
通信故障、配置快照和实训控制的 `ros2 service call`。命令之后继续显示成功、
失败或服务未就绪结果，可直接复制到已加载工作空间的终端中复现实验操作。

## 主要参数

基础参数位于 `src/warehouse_robot_bringup/config/mvp.yaml`，Nav2 参数位于 `src/warehouse_robot_bringup/config/nav2.yaml`。

| 节点 | 参数 | 默认值 | 说明 |
| --- | --- | ---: | --- |
| `warehouse_simulation` | `update_rate_hz` | 20.0 | 运动学更新频率 |
| `warehouse_simulation` | `scan_rate_hz` | 10.0 | 激光发布频率 |
| `warehouse_simulation` | `static_map_obstacles_enabled` | `true` | 是否把占据地图投影到激光 |
| `warehouse_simulation` | `occupied_threshold` | 50 | 视为占据的栅格阈值 |
| `warehouse_simulation` | `dynamic_obstacle_enabled` | `false` | 所选场景动态角色的默认运行状态 |
| `warehouse_simulation` | `scenario_name` | `normal_operation` | 仓库场景 ID；Nav2 启动文件默认覆盖为 `mixed_traffic` |
| `warehouse_simulation` | `dynamic_actor_yield_margin` | 0.15 m | 动态角色进入机器人净空前的互相避让余量 |
| `safety_supervisor` | `max_linear_speed` | 0.6 m/s | 最终线速度限制 |
| `safety_supervisor` | `max_angular_speed` | 1.5 rad/s | 最终角速度限制 |
| `safety_supervisor` | `command_timeout_sec` | 0.5 s | 导航命令超时 |
| `safety_supervisor` | `scan_timeout_sec` | 0.6 s | 激光数据最大允许年龄 |
| `safety_supervisor` | `odom_timeout_sec` | 0.6 s | 里程计数据最大允许年龄 |
| `safety_supervisor` | `battery_timeout_sec` | 2.5 s | 电量数据最大允许年龄 |
| `safety_supervisor` | `localization_timeout_sec` | 1.5 s | 定位状态最大允许年龄 |
| `localization_monitor` | `max_position_variance` | 0.25 | AMCL 平面位置方差门限 |
| `localization_monitor` | `max_yaw_variance` | 0.20 | AMCL 航向方差门限 |
| `localization_monitor` | `initial_pose_retry_sec` | 1.0 s | AMCL 确认位姿前的初始位姿重发周期 |
| `warehouse_mission` | `low_battery_threshold` | 0.15 | 低电量拒单/返航阈值 |
| `warehouse_mission` | `critical_battery_threshold` | 0.05 | 严重低电量中止阈值 |
| `warehouse_mission` | `require_map_for_mission` | `true` | Nav2 任务是否必须等待地图 |
| `warehouse_mission` | `goal_clearance_radius` | 0.22 m | 任务目标所需机器人净空 |
| `warehouse_mission` | `waypoint_timeout_sec` | 45 s | 当前配置中的 Nav2 单航点超时 |
| `warehouse_mission` | `stage_retry_count` | 1 | 单业务阶段最大重试次数 |
| `warehouse_mission` | `progress_timeout_sec` | 12 s | 未取得有效实际位移时触发恢复 |
| `warehouse_mission` | `minimum_progress_m` | 0.15 m | 重置无进展计时所需的最小里程计位移 |
| `warehouse_mission` | `progress_goal_tolerance_m` | 0.30 m | 目标附近最终转向不触发无进展恢复 |

Nav2 控制器、代价地图、规划器、行为和速度平滑参数也可在 `nav2.yaml` 中调整。修改速度、膨胀半径、机器人半径或目标净空时，应成组评审并重新执行导航场景。

## 测试与验证

凡猫测试学院功能测试实训用例见 [仓储移动机器人功能测试用例.xlsx](test_cases/仓储移动机器人功能测试用例.xlsx)。工作簿包含测试计划、170 条功能与自动化回归用例、58 项需求追踪、执行记录、缺陷记录、范围排除和填写规范。

独立的实机功能测试资产见 [仓储移动机器人实机功能测试用例.xlsx](test_cases/仓储移动机器人实机功能测试用例.xlsx)。该工作簿面向真实仓储移动机器人，包含 120 条偏功能层用例、41 项实机需求、24 项场地与安全开测检查，以及实机配置、批准阈值、执行记录、缺陷记录和安全范围排除。当前工程仍是 SIL 教学原型；执行实机用例前必须完成真实底盘、传感器、定位、BMS、充电机和安全回路适配，并由测试负责人和安全负责人批准。人员不得充当动态障碍物。

运行当前自动化测试：

```bash
cd examples/warehouse_robot_ws
source /opt/ros/humble/setup.bash
python3 scripts/check_version.py
colcon build --symlink-install
source install/setup.bash
colcon test
colcon test-result --verbose
```

当前自动化范围包括：

- 基础路径点控制器。
- 安全速度限幅、命令超时、数据新鲜度、外部停止和安全锁存。
- 仓库占据地图几何。
- 场景静态障碍占据、多角色往返运动、机器人净空避让和碰撞计数。
- 激光射线与圆形障碍相交。
- 激光射线与占据栅格相交。
- 任务目标的边界、占据状态、未知区域和机器人净空。
- AMCL 健康状态、协方差、数据时效和 TF 刷新。
- 任务 ID、暂停/恢复/取消、阶段重试和控制错误路径。
- profile schema、硬件能力与健康门禁、故障代理确定性和审计统计。
- NaN、旧/未来时间戳、断流等安全输入异常及恢复闭环。
- 导航无进展判定、恢复次数上限、配置快照和秘密字段脱敏。
- 指标累计、跳变过滤、报告模型和实训检查点评分。
- 场景 YAML 校验、JUnit/JSON/Markdown 证据生成和完整栈启动就绪。

预期摘要：

```text
Summary: 161 tests, 0 errors, 0 failures, 0 skipped
```

### 自动执行场景

启动包含场景执行器的无界面完整栈：

```bash
ros2 launch warehouse_robot_tests warehouse_scenario.launch.py
```

另一终端执行单场景：

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run warehouse_robot_tests run_scenario \
  --scenario mixed_traffic.yaml \
  --result-dir test_results/mixed_traffic
```

执行五个发布场景；默认首个失败即停止，加 `--keep-going` 可收集完整结果：

```bash
ros2 run warehouse_robot_tests run_scenario_suite \
  --result-dir test_results/release --keep-going
```

`--repeats 10` 可用于黄金场景稳定性测试。每个场景先执行确定性仿真复位、场景
切换和重定位，再应用故障、下发任务并检查任务终态、碰撞计数和安全锁存；输出
文件同时包含软件版本、地图 ID 和地图校验和。

0.3 兼容完整栈 `launch_testing` 冒烟测试：

```bash
launch_test \
  install/warehouse_robot_tests/share/warehouse_robot_tests/launch_test/warehouse_stack_launch.py
```

0.4 统一 SIL 栈测试会验证 profile、Nav2 就绪、激光断流、NaN、旧里程计
时间戳、安全恢复、故障统计保留、配置快照和所有进程退出码：

```bash
launch_test \
  install/warehouse_robot_tests/share/warehouse_robot_tests/launch_test/warehouse_unified_stack_launch.py
```

当前已完成 3 次独立 ROS 域连续启动冒烟；20 次连续启动仍作为扩展稳定性证据，
不能用这 3 次结果替代长期稳定性结论。

重复启动和长稳工具会输出凡猫测试学院品牌化 JSON 与每轮日志。重复启动工具
默认从 `ROS_DOMAIN_ID=180` 起为每轮分配独立通信域，并在轮次间冷却 2 秒；可用
`--domain-base` 和 `--cooldown-sec` 调整。以下为扩展稳定性命令，耗时较长，
0.4.0 软件发布记录未宣称已经完成 20 次/60 分钟验收：

```bash
python3 scripts/run_repeated_launch.py --count 20
python3 scripts/run_stability_gate.py --duration-min 60 --interval-sec 10
```

## 指标、报告与实训模式

`warehouse_metrics` 在任务终态记录任务 ID、场景、地图 ID/校验和、配置、耗时、
里程、安全事件和重试次数；未进入运动阶段的低电量、目标占用等拒单也会产生
可追溯指标，并发布 `/warehouse/mission_metrics`。导出当前会话报告：

```bash
ros2 service call /warehouse/export_report \
  warehouse_robot_interfaces/srv/ExportReport \
  "{output_dir: 'test_results/metrics'}"
```

列出凡猫测试学院实验（0.3 基线三项和 0.4.0 新增三项）：

```bash
ros2 run warehouse_robot_metrics training_control list
```

实训控制示例：

```bash
ros2 run warehouse_robot_metrics training_control start \
  --experiment EXP-LOC-001 --student FM-001 --batch 2026-08-A

ros2 run warehouse_robot_metrics training_control step \
  --evidence '{"localization_state_before":"INITIALIZING"}'

ros2 run warehouse_robot_metrics training_control step \
  --evidence '{"localization_state_after":"LOCALIZED"}'

ros2 run warehouse_robot_metrics training_control step \
  --evidence '{"map_id":"WAREHOUSE_V2"}'

ros2 run warehouse_robot_metrics training_control evaluate \
  --output-dir test_results/training
```

评分由已完成检查点和实验要求证据的覆盖率计算，结果输出带“凡猫测试学院”品牌
的 Markdown 与 JSON。操作台可选择并启动实验；命令行用于提交可审计的 JSON
检查点证据。

## Docker 图形界面

构建镜像：

```bash
cd examples/warehouse_robot_ws
docker build -f docker/Dockerfile -t warehouse-robot-course:nav2 .
```

运行 RViz2 和中文操作台：

```bash
./docker/run_gui.sh
```

脚本通过本机 X11/XWayland 显示窗口，退出时会撤销临时授予容器 root 用户的 X Server 访问权限。没有图形桌面或 `$DISPLAY` 为空时，请使用：

```bash
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py \
  rviz:=false panel:=false
```

## 数据记录

仓库包含 `bags/golden/localization_safety/` 固定回放数据：9.45 秒、1068 条消息，
覆盖地图、TF、里程计、激光、电量、定位、安全、任务和碰撞状态。对应版本、
场景、地图校验和、主题白名单及 bag SHA-256 记录在
`bags/golden/manifest.yaml`。

回放固定数据：

```bash
scripts/replay_golden_bag.sh
```

需要评审后替换基线时，可在导航与定位就绪后运行：

```bash
scripts/record_golden_bag.sh bags/golden/localization_safety-next
```

临时记录完整任务也可以直接使用：

```bash
ros2 bag record -o warehouse_mission \
  /map /odom /imu/data /scan /battery_state \
  /emergency_stop /bumper /cmd_vel_nav /cmd_vel \
  /warehouse/mission_state /warehouse/mission_status \
  /warehouse/localization_status /warehouse/safety_status \
  /warehouse/mission_metrics /simulation/scenario_state /diagnostics
```

bag 应与代码提交、参数、地图、场景、操作时间线和预期结果一起保存。固定 bag
只用于软件接口和算法回归，不应外推为实机传感器性能证据。

## 常见问题

### 任务立即被拒绝

依次检查：

```bash
ros2 action list -t
ros2 topic echo /battery_state --once
ros2 topic echo /odom --once
ros2 topic echo /map --once
ros2 topic echo /warehouse/localization_status --once
ros2 lifecycle get /bt_navigator
```

常见原因包括已有任务执行、低电量、地图/里程计/Nav2 未就绪、定位不健康、
安全停止，或任一目标不满足地图净空要求。结构化原因和稳定错误码直接查看
`/warehouse/mission_status`。

### Nav2 启动时短暂等待 TF

节点并行启动时，AMCL 和代价地图可能短暂等待 `odom → base_link`。仿真节点
开始发布里程计后，定位监控会每 1 秒重发获批初始位姿，直到 AMCL 返回位姿；
随后导航生命周期编排器顺序激活 Nav2 节点并发布
`/warehouse/navigation_ready=true`。若持续等待，应检查 `/odom`、`/scan`、
`/tf`、`/warehouse/localization_status` 以及编排器日志。

### 构建时出现 `PkgResourcesDeprecationWarning`

ROS 2 Humble 在 Ubuntu 22.04 上调用系统 `pkg_resources` 时，可能对某个 Debian
包版本字符输出“未来将不再支持”的警告。它不是本工程的编译错误；只要末尾是
`Summary: 13 packages finished` 且没有 `failed`，本次构建产物可正常使用。
不建议为消除该警告而修改系统 Python 包或 ROS 依赖。

### RViz 或操作台没有窗口

检查 `$DISPLAY`、PyQt5、RViz2 和 X Server 权限。服务器或 CI 环境应关闭窗口：

```bash
ros2 launch warehouse_robot_bringup warehouse_nav2.launch.py \
  rviz:=false panel:=false
```

### 激光看不到货架

确认 `/map` 已发布，并检查仿真参数：

```bash
ros2 param get /warehouse_simulation static_map_obstacles_enabled
ros2 topic echo /map --once
ros2 topic echo /scan --once
```

基础无界面模式不启动仓库地图发布节点，因此该模式的 `/scan` 主要用于故障和接口测试；Nav2 与可视化模式会发布地图并生成静态回波。

## 当前边界

本版本仍是确定性软件在环教学原型：

- 没有 Gazebo 接触、惯性、轮胎和传感器物理。
- 没有完整 URDF/Xacro、ros2_control 或真实差速驱动插件。
- `/scan` 是占据栅格和圆形障碍生成的确定性扫描，不等价于真实雷达噪声模型。
- 六种场景是确定性软件模型，尚没有人员行为预测、叉车优先权或多车交通管制。
- 当前使用已知的版本化地图和 AMCL，但仿真传感器无真实噪声、遮挡和轮滑模型。
- Nav2 核心节点已生命周期化，自定义任务、安全和故障节点尚未生命周期化。
- 已实现白名单传感器故障代理，但当前内容异常只提供 NaN，尚未覆盖所有不完整
  序列化数据；代理不是生产网络仿真器。
- CI 已生成覆盖率数据，但 80%/70% 阈值、20 次重复启动、50 次任务和 60 分钟
  长稳发布门禁尚未形成通过证据。
- 系统资源 Topic 当前监控诊断节点自身的 CPU 与峰值常驻内存，尚不是全节点
  资源聚合器。
- 导航恢复已实现无进展、清理代价地图和阶段重规划；后退/旋转恢复与定位自动
  重建流程仍由 Nav2 行为树或后续迭代承担。
- `gazebo` 与 `hardware` profile 仅完成 schema 和失败关闭校验，尚不能运行。
- 实训评分验证提交证据的完整性，不替代教师复核或实机安全签字。
- WMS Lite 已实现业务订单闭环，但尚未接入 WCS/Robot Gateway，不能驱动机器人；
  不包含 SLAM、真实底盘/HIL、多机器人或生产级调度。
- 当前结果不能替代真实硬件安全验收。

## 下一里程碑

0.5.0 发布后的下一里程碑是 `0.6.0` 单机器人业务执行闭环：

1. 增加 WCS/RCS 选车、订单队列、站点预留和任务状态机。
2. 增加 Robot Gateway，把业务位置解析为 ROS 2 任务并回传执行结果。
3. 打通 WMS → WCS → Robot Gateway → ROS 2 → WMS 单机器人业务闭环。
4. 继续补充 URDF/Xacro、Gazebo/ros2_control、长稳和实机工程证据。

## 相关文档

- [0.3.0 版本功能规划](../docs/仓储移动机器人0.3.0版本功能规划.md)
- [0.4.0 版本功能规划与交付状态](../docs/仓储移动机器人0.4.0版本功能规划.md)
- [0.5.0 版本定义](../docs/仓储移动机器人0.5.0版本功能规划.md)
- [0.5.0 架构决策记录](../docs/仓储移动机器人0.5.0架构决策记录.md)
- [0.6.0 版本功能规划](../docs/仓储移动机器人0.6.0版本功能规划.md)
- [0.5.0 服务与 Web Docker 部署手册](../docs/仓储移动机器人0.5.0服务与Web-Docker部署手册.md)
- [0.5.0 自动化验收记录](test_cases/0.5.0自动化验收记录.md)
- [0.5.0 开发验证记录](test_cases/0.5.0开发验证记录.md)
- [0.4.0 自动化验收记录](test_cases/0.4.0自动化验收记录.md)
- [0.4.0 开发验证记录](test_cases/0.4.0开发验证记录.md)
- [仓储移动机器人 PRD](../docs/仓储移动机器人PRD.md)
- [当前代码功能说明](../docs/当前代码功能说明.md)
- [开发文档](../docs/开发文档.md)
- [地图说明](maps/README.md)
- [版本更新规则](VERSIONING.md)
- [更新日志](CHANGELOG.md)
- [功能测试用例](test_cases/仓储移动机器人功能测试用例.xlsx)
- [实机功能测试用例](test_cases/仓储移动机器人实机功能测试用例.xlsx)

## 许可证

各 ROS 2 软件包当前声明使用 Apache-2.0 License。
