# 智能割草机 ROS 2 命令操作手册

本文档适用于 `lawn_mower_ws` 0.5.0，面向开发、联调、演示和测试人员，集中整理项目可直接使用的 ROS 2 启动、Topic、Service、Action、参数、Nav2、故障注入、场景执行和诊断命令。

> 这是教学用 SIL/Gazebo 仿真系统，不是实机控制器。急停、碰撞、抬升、倾倒和刀盘命令均为仿真输入。执行安全注入前，应确认当前没有需要保留的任务，并准备在另一个终端解除输入和复位安全锁存。

## 1. 使用约定

除特别说明外：

- 所有命令都从 `examples/lawn_mower_ws` 目录执行；
- 每个新终端都要加载 ROS 2 和工作空间环境；
- 启动系统、发送任务、观察状态和故障注入建议分别使用不同终端；
- 示例使用 ROS 2 Humble；
- `orion_x7` 的割幅使用 `0.35 m`，`generic` 使用 `0.42 m`；
- `sweep_angle` 单位是弧度，不是角度；
- 百分比参数使用 `0.0～1.0`，例如 `0.19` 表示 19%。

建议为本项目设置独立 ROS Domain，避免和其他机器人项目的 `/odom`、`/map`、`/battery_state` 冲突：

```bash
export ROS_DOMAIN_ID=93
```

同一次联调的所有终端必须使用相同的 `ROS_DOMAIN_ID`。仅在本机通信时可以额外设置：

```bash
export ROS_LOCALHOST_ONLY=1
```

## 2. 环境准备与构建

### 2.1 首次安装依赖并构建

```bash
cd examples/lawn_mower_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

### 2.2 每个新终端加载环境

```bash
cd examples/lawn_mower_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=93
```

确认核心包和自定义接口可见：

```bash
ros2 pkg prefix mower_bringup
ros2 pkg prefix mower_interfaces
ros2 interface show mower_interfaces/action/ExecuteMowingMission
ros2 interface show mower_interfaces/msg/HardwareStatus
```

如果提示找不到包，通常是当前终端没有执行 `source install/setup.bash`，或者构建失败。

## 3. 启动系统

### 3.1 查看启动参数

```bash
ros2 launch mower_bringup mower_sil.launch.py --show-args
ros2 launch mower_bringup mower_gazebo.launch.py --show-args
```

SIL 主要参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `mower_model` | `generic` | `generic`、`orion_x7` 或 `orion_x7_research` |
| `rviz` | `true` | 是否启动 RViz2 |
| `panel` | `true` | 是否启动中文任务面板 |
| `sensors` | `true` | 是否启动 SIL 传感器和近障感知 |
| `camera` | `true` | 是否发布 SIL 图像 |
| `voice` | `true` | 是否启动语音节点 |
| `voice_backend` | `wav` | `wav` 或 `log` |
| `navigation` | `true` | 是否启动地图与动态障碍管理器 |
| `navigation_backend` | `nav2` | `nav2` 或 `deterministic` |
| `config` | `mower_sil.yaml` | 自定义公共参数文件的绝对路径 |

### 3.2 启动默认通用 SIL

```bash
ros2 launch mower_bringup mower_sil.launch.py
```

默认启动 RViz2、任务面板、传感器、Nav2 和 WAV 语音。

### 3.3 启动 Orion X7 产品模式

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  mower_model:=orion_x7
```

该模式使用双目图像、RTK 和 `/mower/vision_scan` 深度代理；默认不声明激光雷达和超声波硬件。

### 3.4 启动 Orion X7 研究增强模式

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  mower_model:=orion_x7_research
```

研究模式在 X7 底盘、双目和 RTK 基础上，增加二维激光和前后左右四路超声波。

### 3.5 无图形/远程/CI 启动

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  rviz:=false \
  panel:=false \
  voice_backend:=log
```

完全关闭语音：

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  rviz:=false panel:=false voice:=false
```

### 3.6 使用确定性导航后端

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  navigation_backend:=deterministic
```

该模式不启动 Nav2 Server，任务节点使用内置“先旋转、再直行”路径跟随器，适合快速测试和 CI。

### 3.7 最小二维仿真

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  rviz:=false \
  panel:=false \
  sensors:=false \
  voice:=false \
  navigation:=false \
  navigation_backend:=deterministic
```

关闭 `sensors` 后，近障安全也会随启动参数关闭；该模式不能验证传感器断流和近障停车。

### 3.8 使用自定义参数文件

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  config:=/absolute/path/to/custom_mower.yaml \
  mower_model:=orion_x7
```

参数加载顺序为公共 `config` 在前、产品配置在后，因此产品配置中同名参数会覆盖公共文件。改变 `mower_model` 会改变 URDF 和传感器拓扑，必须停止后重新启动，不支持热切换。

## 4. ROS 图和健康检查

### 4.1 列出节点、Topic、Service 和 Action

```bash
ros2 node list | sort
ros2 topic list -t | sort
ros2 service list -t | sort
ros2 action list -t | sort
```

查看单个节点的发布、订阅、Service 和 Action：

```bash
ros2 node info /mower_mission
ros2 node info /mower_safety
ros2 node info /mower_simulation
ros2 node info /mower_sensors
ros2 node info /mower_perception
```

### 4.2 检查接口类型

```bash
ros2 topic type /mower/mission_status
ros2 service type /mower/control_mission
ros2 action list -t | grep /mower/execute_mowing_mission

ros2 interface show mower_interfaces/msg/MissionStatus
ros2 interface show mower_interfaces/srv/ControlMission
ros2 interface show mower_interfaces/action/ExecuteMowingMission
```

### 4.3 ROS 诊断和图形化拓扑

```bash
ros2 doctor --report
rqt_graph
```

持续观察诊断：

```bash
ros2 topic echo /diagnostics
```

## 5. 主要 Topic 速查

### 5.1 状态与任务 Topic

| Topic | 类型 | 说明 |
| --- | --- | --- |
| `/mower/hardware_status` | `mower_interfaces/msg/HardwareStatus` | 产品、尺寸、驱动、电池和传感器能力 |
| `/mower/mission_status` | `mower_interfaces/msg/MissionStatus` | 任务状态、进度、电量和导航统计 |
| `/mower/navigation_status` | `mower_interfaces/msg/NavigationStatus` | 导航、阻塞、重规划和恢复状态 |
| `/mower/safety_status` | `mower_interfaces/msg/SafetyStatus` | 安全输入、锁存和最终刀盘状态 |
| `/mower/proximity_status` | `mower_interfaces/msg/ProximityStatus` | `CLEAR/SLOW/STOP/STALE` 和四方向距离 |
| `/mower/coverage_status` | `mower_interfaces/msg/CoverageStatus` | 覆盖、漏割和重复覆盖比例 |
| `/mower/mission_metrics` | `mower_interfaces/msg/MissionMetrics` | 距离、刀盘时间、能耗和报告路径 |
| `/battery_state` | `sensor_msgs/msg/BatteryState` | 电量、电压、电流和充电状态 |
| `/odom` | `nav_msgs/msg/Odometry` | 机器人位姿和速度 |
| `/imu/data` | `sensor_msgs/msg/Imu` | IMU 姿态和角速度 |
| `/mower/rtk/fix` | `sensor_msgs/msg/NavSatFix` | X7 RTK 定位状态 |
| `/mower/charging` | `std_msgs/msg/Bool` | 是否正在充电 |
| `/mower/out_of_bounds` | `std_msgs/msg/Bool` | 是否越界 |

常用观察命令：

```bash
ros2 topic echo /mower/hardware_status --once
ros2 topic echo /mower/mission_status
ros2 topic echo /mower/navigation_status
ros2 topic echo /mower/safety_status
ros2 topic echo /mower/proximity_status
ros2 topic echo /mower/coverage_status
ros2 topic echo /mower/mission_metrics --once
ros2 topic echo /battery_state
ros2 topic echo /odom
```

对 Transient Local 状态显式使用匹配 QoS：

```bash
ros2 topic echo /mower/hardware_status --once \
  --qos-durability transient_local \
  --qos-reliability reliable
```

### 5.2 路径、地图与可视化 Topic

| Topic | 类型 | 说明 |
| --- | --- | --- |
| `/map` | `nav_msgs/msg/OccupancyGrid` | 草坪静态地图 |
| `/mower/coverage_plan` | `nav_msgs/msg/Path` | `/mower/plan_coverage` 最近生成的路径 |
| `/mower/mission_plan` | `nav_msgs/msg/Path` | 当前任务完整路径 |
| `/mower/current_goal` | `geometry_msgs/msg/PointStamped` | 当前路径目标点 |
| `/mower/coverage_grid` | `nav_msgs/msg/OccupancyGrid` | 已割覆盖栅格 |
| `/mower/dynamic_obstacles` | `mower_interfaces/msg/DynamicObstacleArray` | 动态障碍集合 |
| `/mower/markers` | `visualization_msgs/msg/MarkerArray` | RViz2 教学标记 |
| `/mower/traveled_path` | `nav_msgs/msg/Path` | 实际行驶轨迹 |
| `/tf`、`/tf_static` | `tf2_msgs/msg/TFMessage` | 坐标变换 |

```bash
ros2 topic echo /mower/mission_plan --once
ros2 topic echo /mower/current_goal
ros2 topic echo /mower/dynamic_obstacles --once
ros2 topic echo /map --once
```

### 5.3 控制链 Topic

| Topic | 类型 | 方向 |
| --- | --- | --- |
| `/cmd_vel_nav` | `geometry_msgs/msg/Twist` | 任务/Nav2 → 安全节点的速度请求 |
| `/mower/blade_command` | `std_msgs/msg/Bool` | 任务 → 安全节点的刀盘请求 |
| `/mower/charging_command` | `std_msgs/msg/Bool` | 任务 → 充电仿真的请求 |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 安全节点 → 仿真器的最终速度 |
| `/mower/blade_enabled` | `std_msgs/msg/Bool` | 安全节点 → 仿真器的最终刀盘状态 |

通常只向 `/cmd_vel_nav` 和 `/mower/blade_command` 发送请求。不要绕过安全节点向 `/cmd_vel` 或 `/mower/blade_enabled` 发布控制。

### 5.4 传感器 Topic

通用兼容图像：

```bash
ros2 topic hz /mower/camera/image_raw
ros2 topic echo /mower/camera/camera_info --once
```

`orion_x7` 和 `orion_x7_research` 双目：

```bash
ros2 topic hz /mower/camera/left/image_raw
ros2 topic hz /mower/camera/right/image_raw
ros2 topic echo /mower/camera/left/camera_info --once
ros2 topic echo /mower/camera/right/camera_info --once
ros2 topic hz /mower/vision_scan
```

`generic` 和 `orion_x7_research` 激光/超声波：

```bash
ros2 topic hz /mower/scan
ros2 topic echo /mower/ultrasonic/front
ros2 topic echo /mower/ultrasonic/rear
ros2 topic echo /mower/ultrasonic/left
ros2 topic echo /mower/ultrasonic/right
```

`orion_x7` 中 `/mower/scan` 和 `/mower/ultrasonic/*` 名称可能因为 Publisher 已创建而出现在 Topic 列表中，但默认不会发布数据。产品模式应观察 `/mower/vision_scan`。

### 5.5 语音 Topic

```bash
ros2 topic echo /mower/voice/event
ros2 topic echo /mower/voice/status
```

## 6. 主要 Action 和 Service 速查

### 6.1 Action

| Action | 类型 | 用途 |
| --- | --- | --- |
| `/mower/execute_mowing_mission` | `mower_interfaces/action/ExecuteMowingMission` | 创建并执行割草任务 |
| `/compute_path_to_pose` | `nav2_msgs/action/ComputePathToPose` | Nav2 路径规划，任务节点内部使用 |
| `/follow_path` | `nav2_msgs/action/FollowPath` | Nav2 路径跟随，任务节点内部使用 |
| `/navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | Nav2 BT Navigator 标准接口 |
| `/navigate_through_poses` | `nav2_msgs/action/NavigateThroughPoses` | Nav2 多点导航接口 |
| `/spin`、`/backup`、`/wait` | `nav2_msgs/action/*` | Nav2 恢复行为 |

业务操作优先使用 `/mower/execute_mowing_mission`，不要绕过任务节点直接驱动 Nav2。

### 6.2 业务 Service

| Service | 类型 | 用途 |
| --- | --- | --- |
| `/mower/control_mission` | `mower_interfaces/srv/ControlMission` | `pause/resume/replan/skip` |
| `/mower/plan_coverage` | `mower_interfaces/srv/PlanCoverage` | 生成矩形覆盖路径 |
| `/mower/set_battery` | `mower_interfaces/srv/SetBattery` | 设置仿真电量 |
| `/mower/obstacles/manage` | `mower_interfaces/srv/ManageObstacle` | 创建、移动、删除动态障碍 |
| `/mower/obstacles/reset` | `std_srvs/srv/Trigger` | 重置动态障碍 |
| `/mower/reset_simulation` | `std_srvs/srv/Trigger` | 重置二维仿真 |
| `/mower/reset_safety` | `std_srvs/srv/Trigger` | 清除安全锁存 |

### 6.3 传感器和语音 Service

| Service | 类型 | 用途 |
| --- | --- | --- |
| `/mower/sensors/set_obstacle` | `std_srvs/srv/SetBool` | 确定性近障开关 |
| `/mower/sensors/set_lidar` | `std_srvs/srv/SetBool` | SIL 激光开关 |
| `/mower/sensors/set_ultrasonic` | `std_srvs/srv/SetBool` | SIL 超声波开关 |
| `/mower/sensors/set_camera` | `std_srvs/srv/SetBool` | SIL 图像流开关 |
| `/mower/sensors/set_rtk` | `std_srvs/srv/SetBool` | X7 RTK Fixed/No Fix 注入 |
| `/mower/voice/set_enabled` | `std_srvs/srv/SetBool` | 语音总开关 |
| `/mower/voice/test` | `std_srvs/srv/Trigger` | 测试语音 |
| `/mower/voice/stop` | `std_srvs/srv/Trigger` | 停止当前语音 |

## 7. 覆盖路径规划

### 7.1 通用割草机规划

```bash
ros2 service call /mower/plan_coverage \
  mower_interfaces/srv/PlanCoverage \
  "{min_x: -4.0, min_y: -3.0, max_x: 4.0, max_y: 3.0, cutting_width: 0.42, overlap_ratio: 0.10, safety_margin: 0.50, sweep_angle: 0.0}"
```

### 7.2 Orion X7 规划

```bash
ros2 service call /mower/plan_coverage \
  mower_interfaces/srv/PlanCoverage \
  "{min_x: -4.0, min_y: -3.0, max_x: 4.0, max_y: 3.0, cutting_width: 0.35, overlap_ratio: 0.10, safety_margin: 0.50, sweep_angle: 0.0}"
```

返回值包含路径、航带数量和预计距离。观察最近规划结果：

```bash
ros2 topic echo /mower/coverage_plan --once \
  --qos-durability transient_local \
  --qos-reliability reliable
```

常见扫描角：

| 方向 | `sweep_angle` |
| --- | ---: |
| 水平 | `0.0` |
| 45° | `0.785398` |
| 垂直 | `1.570796` |

## 8. 自主割草任务

### 8.1 启动 X7 割草任务

在一个终端启动 `orion_x7`，另一个终端发送：

```bash
ros2 action send_goal \
  /mower/execute_mowing_mission \
  mower_interfaces/action/ExecuteMowingMission \
  "{lawn_id: simple_lawn_v1, target_coverage_ratio: 0.20, cutting_width: 0.35, overlap_ratio: 0.10, sweep_angle: 0.0, include_edge_pass: true, enable_recharge: true}" \
  --feedback
```

演示时建议先使用 `0.05～0.20` 的目标覆盖率，完整 `0.98` 任务耗时更长。

### 8.2 启动 generic 割草任务

```bash
ros2 action send_goal \
  /mower/execute_mowing_mission \
  mower_interfaces/action/ExecuteMowingMission \
  "{lawn_id: simple_lawn_v1, target_coverage_ratio: 0.20, cutting_width: 0.42, overlap_ratio: 0.10, sweep_angle: 0.0, include_edge_pass: true, enable_recharge: true}" \
  --feedback
```

### 8.3 观察任务执行

```bash
ros2 topic echo /mower/mission_status
ros2 topic echo /mower/navigation_status
ros2 topic echo /mower/current_goal
ros2 topic echo /mower/safety_status
ros2 topic echo /mower/coverage_status
ros2 topic echo /battery_state
```

主要任务状态包括：

```text
PLANNING
MOWING
PAUSED
BLOCKED
AVOIDING
REPLANNING
RECOVERING
RETURNING_TO_DOCK
CHARGING
RESUMING
FINAL_RETURN
COMPLETED / CANCELED / ABORTED
```

### 8.4 暂停、恢复、重规划和跳段

```bash
ros2 service call /mower/control_mission \
  mower_interfaces/srv/ControlMission "{command: pause}"

ros2 service call /mower/control_mission \
  mower_interfaces/srv/ControlMission "{command: resume}"

ros2 service call /mower/control_mission \
  mower_interfaces/srv/ControlMission "{command: replan}"

ros2 service call /mower/control_mission \
  mower_interfaces/srv/ControlMission "{command: skip}"
```

`replan` 只支持 `navigation_backend:=nav2`。`skip` 会放弃当前阻塞路径段，并计入 `skipped_segment_count`。

### 8.5 取消任务

任务面板的“取消任务”按钮使用标准 Action Cancel。ROS 2 Humble 的 `ros2 action` CLI 没有独立的通用 `cancel` 子命令；对 `ros2 action send_goal` 执行 `Ctrl-C` 只会终止本地 CLI，不能当作可靠的任务取消操作。

需要脚本化取消时，应使用 `rclpy.action.ActionClient` 保存 Goal Handle，并调用 `cancel_goal_async()`。无论完成、取消或中止，任务节点都会发送零速度、关闭刀盘并取消充电请求。

## 9. 手动控制底盘和刀盘

确保没有自主任务正在发布控制命令，然后持续发送速度请求：

```bash
ros2 topic pub /cmd_vel_nav geometry_msgs/msg/Twist \
  "{linear: {x: 0.20}, angular: {z: 0.0}}" -r 10
```

该命令会持续占用终端；结束手动行驶时先按 `Ctrl-C` 停止持续 Publisher，再发送下面的零速度命令。

原地左转：

```bash
ros2 topic pub /cmd_vel_nav geometry_msgs/msg/Twist \
  "{linear: {x: 0.0}, angular: {z: 0.50}}" -r 10
```

开启刀盘请求：

```bash
ros2 topic pub /mower/blade_command std_msgs/msg/Bool \
  "{data: true}" -r 2
```

停止底盘并关闭刀盘：

```bash
ros2 topic pub --once /cmd_vel_nav geometry_msgs/msg/Twist \
  "{linear: {x: 0.0}, angular: {z: 0.0}}"

ros2 topic pub --once /mower/blade_command std_msgs/msg/Bool \
  "{data: false}"
```

检查安全仲裁后的实际输出：

```bash
ros2 topic echo /cmd_vel
ros2 topic echo /mower/blade_enabled
ros2 topic echo /mower/safety_status
```

安全节点命令超时为 0.5 秒，因此手动运动命令必须持续发布。停止发布后系统会失效安全停车并关闭刀盘。

## 10. 电池、返充和充电

### 10.1 设置电量

```bash
ros2 service call /mower/set_battery \
  mower_interfaces/srv/SetBattery \
  "{percentage: 0.35}"
```

运行中注入 19% 低电：

```bash
ros2 service call /mower/set_battery \
  mower_interfaces/srv/SetBattery \
  "{percentage: 0.19}"
```

恢复满电：

```bash
ros2 service call /mower/set_battery \
  mower_interfaces/srv/SetBattery \
  "{percentage: 1.0}"
```

### 10.2 观察自动返充

任务 Goal 必须设置 `enable_recharge: true`。另开终端观察：

```bash
ros2 topic echo /mower/mission_status
ros2 topic echo /mower/charging
ros2 topic echo /battery_state
ros2 topic echo /mower/voice/event
```

预期状态：

```text
MOWING
→ RETURNING_TO_DOCK
→ CHARGING
→ RESUMING
→ MOWING
```

默认阈值：新任务最低 30%，20% 触发返充，5% 触发严重低电停车，80% 恢复作业。

### 10.3 X7 返充限制

`orion_x7` 使用 20 V、10 Ah、5 A 物理量电池模型。从 20% 充到 80% 理论约需 4320 秒，但任务公共参数的 `charging_timeout_sec` 为 90 秒。因此 X7 默认配置能执行返航并进入充电，却会在达到 80% 前超时中止。通用/CI 加速充电场景不受该物理时间限制。

正常任务完成时系统会执行 `FINAL_RETURN` 回到充电桩，但当前实现会结束任务并撤销充电请求，不会继续保持充电。

## 11. 传感器、近障和 RTK 操作

### 11.1 确定性近障

生成近距离障碍：

```bash
ros2 service call /mower/sensors/set_obstacle \
  std_srvs/srv/SetBool "{data: true}"
```

清除障碍：

```bash
ros2 service call /mower/sensors/set_obstacle \
  std_srvs/srv/SetBool "{data: false}"
```

观察效果：

```bash
ros2 topic echo /mower/proximity_status
ros2 topic echo /mower/safety_status
ros2 topic echo /cmd_vel
```

近障状态通常按 `CLEAR → SLOW → STOP` 变化。`STOP` 时安全节点输出零速度并关闭刀盘；清除非锁存近障后可以自动恢复。

### 11.2 激光雷达断流和恢复

仅推荐在 `generic` 或 `orion_x7_research` 使用：

```bash
ros2 service call /mower/sensors/set_lidar \
  std_srvs/srv/SetBool "{data: false}"

ros2 service call /mower/sensors/set_lidar \
  std_srvs/srv/SetBool "{data: true}"
```

### 11.3 超声波断流和恢复

仅推荐在 `generic` 或 `orion_x7_research` 使用：

```bash
ros2 service call /mower/sensors/set_ultrasonic \
  std_srvs/srv/SetBool "{data: false}"

ros2 service call /mower/sensors/set_ultrasonic \
  std_srvs/srv/SetBool "{data: true}"
```

在通用/研究模式中同时关闭激光和超声波：

```bash
ros2 service call /mower/sensors/set_lidar \
  std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/sensors/set_ultrasonic \
  std_srvs/srv/SetBool "{data: false}"
```

近障状态应进入 `STALE`，安全节点失效安全停车。测试后必须恢复两个数据源。

### 11.4 相机断流和恢复

```bash
ros2 service call /mower/sensors/set_camera \
  std_srvs/srv/SetBool "{data: false}"

ros2 service call /mower/sensors/set_camera \
  std_srvs/srv/SetBool "{data: true}"
```

当前 `set_camera` 只关闭图像流。`orion_x7` 的 `/mower/vision_scan` 由独立确定性几何代理生成，关闭图像不会令该深度代理断流，因此不能用此命令验证 X7 近障视觉失效安全。

### 11.5 RTK 失锁和恢复

适用于 `orion_x7` 和 `orion_x7_research`：

```bash
ros2 service call /mower/sensors/set_rtk \
  std_srvs/srv/SetBool "{data: false}"

ros2 topic echo /mower/rtk/fix --once

ros2 service call /mower/sensors/set_rtk \
  std_srvs/srv/SetBool "{data: true}"
```

当前 RTK 是状态与故障注入接口，任务导航仍主要使用 `/odom`；RTK 失锁不会自动触发生产级定位降级或停车。

## 12. 动态障碍管理

### 12.1 创建静止障碍

```bash
ros2 service call /mower/obstacles/manage \
  mower_interfaces/srv/ManageObstacle \
  "{command: spawn, obstacle_id: rock_1, x: -2.0, y: -2.0, radius: 0.25, velocity_x: 0.0, velocity_y: 0.0}"
```

### 12.2 创建移动障碍

```bash
ros2 service call /mower/obstacles/manage \
  mower_interfaces/srv/ManageObstacle \
  "{command: spawn, obstacle_id: person_1, x: -2.0, y: -2.5, radius: 0.20, velocity_x: 0.0, velocity_y: 0.25}"
```

### 12.3 移动或改变障碍速度

```bash
ros2 service call /mower/obstacles/manage \
  mower_interfaces/srv/ManageObstacle \
  "{command: move, obstacle_id: person_1, x: -1.0, y: -1.5, radius: 0.20, velocity_x: 0.20, velocity_y: 0.0}"
```

### 12.4 删除和重置

```bash
ros2 service call /mower/obstacles/manage \
  mower_interfaces/srv/ManageObstacle \
  "{command: remove, obstacle_id: person_1}"

ros2 service call /mower/obstacles/reset \
  std_srvs/srv/Trigger "{}"
```

观察障碍和导航状态：

```bash
ros2 topic echo /mower/dynamic_obstacles
ros2 topic echo /mower/navigation_status
ros2 topic echo /mower/proximity_status
```

## 13. 安全联锁注入

安全输入具有锁存语义。正确测试顺序是：触发输入、观察停车、解除输入、调用 `/mower/reset_safety`。

### 13.1 急停

```bash
ros2 topic pub --once /emergency_stop \
  std_msgs/msg/Bool "{data: true}"

ros2 topic echo /mower/safety_status --once

ros2 topic pub --once /emergency_stop \
  std_msgs/msg/Bool "{data: false}"

ros2 service call /mower/reset_safety \
  std_srvs/srv/Trigger "{}"
```

### 13.2 碰撞开关

```bash
ros2 topic pub --once /bumper \
  std_msgs/msg/Bool "{data: true}"

ros2 topic pub --once /bumper \
  std_msgs/msg/Bool "{data: false}"

ros2 service call /mower/reset_safety \
  std_srvs/srv/Trigger "{}"
```

### 13.3 抬升

```bash
ros2 topic pub --once /mower/lifted \
  std_msgs/msg/Bool "{data: true}"

ros2 topic pub --once /mower/lifted \
  std_msgs/msg/Bool "{data: false}"

ros2 service call /mower/reset_safety \
  std_srvs/srv/Trigger "{}"
```

### 13.4 倾倒

```bash
ros2 topic pub --once /mower/tilted \
  std_msgs/msg/Bool "{data: true}"

ros2 topic pub --once /mower/tilted \
  std_msgs/msg/Bool "{data: false}"

ros2 service call /mower/reset_safety \
  std_srvs/srv/Trigger "{}"
```

如果输入仍然是 `true`，安全复位应该失败。先确认所有危险输入都解除：

```bash
ros2 topic echo /mower/safety_status --once
```

### 13.5 定位故障注入

`/mower/faults/set_localization` 只改变发布的 `/odom` 估计位姿，仿真器内部真实状态、
覆盖统计和 RTK 保持真实；`/mower/ground_truth` 发布真实位姿，`/mower/localization_fault_status`
（Transient Local）发布当前故障状态。

```bash
# 注入 0.10 m/s 的横向定位漂移
ros2 service call /mower/faults/set_localization \
  mower_interfaces/srv/SetLocalizationFault \
  "{mode: drift, drift_x: 0.0, drift_y: 0.10, drift_yaw: 0.0}"

# 注入定位阶跃跳变
ros2 service call /mower/faults/set_localization \
  mower_interfaces/srv/SetLocalizationFault \
  "{mode: jump, jump_x: 1.5, jump_y: 1.2, jump_yaw: 0.6}"

# 查看与清除
ros2 topic echo /mower/localization_fault_status --once \
  --qos-durability transient_local --qos-reliability reliable
ros2 service call /mower/faults/set_localization \
  mower_interfaces/srv/SetLocalizationFault "{mode: none}"
```

`ros2 topic echo /odom` 与 `ros2 topic echo /mower/ground_truth` 的差值即当前定位误差。

### 13.6 障碍感知故障注入

`/mower/faults/set_perception` 支持 `none`、`blind_dynamic`（忽略动态障碍）、
`blind_all`（所有障碍物均无法识别）和 `phantom`（叠加幻影障碍物）。
状态 Topic：`/mower/perception_fault_status`（Transient Local）。

```bash
# 动态障碍识别失效
ros2 service call /mower/faults/set_perception \
  mower_interfaces/srv/SetPerceptionFault "{mode: blind_dynamic}"

# 所有障碍物无法识别
ros2 service call /mower/faults/set_perception \
  mower_interfaces/srv/SetPerceptionFault "{mode: blind_all}"

# 注入幻影障碍物（位于 (1.2, 0.8)，半径 0.25 m）
ros2 service call /mower/faults/set_perception \
  mower_interfaces/srv/SetPerceptionFault \
  "{mode: phantom, phantom_x: 1.2, phantom_y: 0.8, phantom_radius: 0.25}"

# 清除
ros2 service call /mower/faults/set_perception \
  mower_interfaces/srv/SetPerceptionFault "{mode: none}"
```

机器人与动态障碍物发生物理接触时 `/mower/contact` 发布 `true`，用于异常场景证据统计。

### 13.7 异常场景仿真

`scenarios/abnormal/` 提供以下异常场景：

- `localization_drift_mowing.yaml`：作业中定位横向漂移
- `localization_yaw_drift.yaml`：作业中航向角漂移
- `localization_jump.yaml`：作业中定位阶跃跳变
- `obstacle_blind_dynamic.yaml`：动态障碍识别失效并发生接触
- `obstacle_blind_all.yaml`：全部障碍物无法识别并发生接触
- `phantom_obstacle.yaml`：幻影障碍物误检导致停车，清除后恢复
- `estop_during_mowing.yaml`、`bumper_during_mowing.yaml`、`tilted_during_mowing.yaml`：安全联锁中止
- `rtk_dropout_orion_x7.yaml`：Orion X7 配置下的 RTK 失锁（需 `mower_model:=orion_x7`）

运行方式与普通场景相同：

```bash
ros2 run mower_tests scenario_runner \
  --scenario scenarios/abnormal/localization_drift_mowing.yaml \
  --output /tmp/mower_scenario_results
```

## 14. 语音操作

查看状态和播放测试语音：

```bash
ros2 topic echo /mower/voice/status --once
ros2 service call /mower/voice/test std_srvs/srv/Trigger "{}"
```

关闭和恢复语音：

```bash
ros2 service call /mower/voice/set_enabled \
  std_srvs/srv/SetBool "{data: false}"

ros2 service call /mower/voice/set_enabled \
  std_srvs/srv/SetBool "{data: true}"
```

停止当前播放：

```bash
ros2 service call /mower/voice/stop \
  std_srvs/srv/Trigger "{}"
```

调整和读取音量：

```bash
ros2 param set /mower_voice volume 0.60
ros2 param get /mower_voice volume
```

音量合法范围是 `0.0～1.0`。远程、容器或 CI 环境建议在启动时使用 `voice_backend:=log`。

## 15. Nav2 操作和诊断

### 15.1 查看 Lifecycle 状态

```bash
ros2 lifecycle get /controller_server
ros2 lifecycle get /planner_server
ros2 lifecycle get /behavior_server
ros2 lifecycle get /bt_navigator
```

正常应为 `active`。

### 15.2 查看 Nav2 Action

```bash
ros2 action info /compute_path_to_pose
ros2 action info /follow_path
ros2 action info /navigate_to_pose
```

### 15.3 观察 Costmap

```bash
ros2 topic echo /local_costmap/costmap --once
ros2 topic echo /global_costmap/costmap --once
```

清空代价地图：

```bash
ros2 service call \
  /local_costmap/clear_entirely_local_costmap \
  nav2_msgs/srv/ClearEntireCostmap "{}"

ros2 service call \
  /global_costmap/clear_entirely_global_costmap \
  nav2_msgs/srv/ClearEntireCostmap "{}"
```

任务节点在阻塞重规划时也会自动调用这两个 Service。

### 15.4 X7 Nav2 感知限制

SIL `orion_x7` 近障节点订阅 `/mower/vision_scan`，但当前 `nav2_params.yaml` 的局部和全局 Costmap 障碍层仍订阅 `/mower/scan`。因此 X7 的任务级近障安全可以工作，但 Nav2 Costmap 默认得不到双目深度代理的动态障碍数据。

在修正配置前，`orion_x7_research` 更适合完整 Nav2 激光障碍实验。

## 16. TF 和坐标系检查

检查 `map → odom → base_link`：

```bash
ros2 run tf2_ros tf2_echo map base_link
ros2 run tf2_ros tf2_echo odom base_link
```

检查 X7 传感器坐标系：

```bash
ros2 run tf2_ros tf2_echo base_link camera_left_optical_frame
ros2 run tf2_ros tf2_echo base_link camera_right_optical_frame
ros2 run tf2_ros tf2_echo base_link rtk_antenna_link
```

生成 TF 树：

```bash
ros2 run tf2_tools view_frames
```

命令会在当前目录生成 `frames.pdf`。`generic` 和 `orion_x7_research` 还可以检查 `lidar_link` 及四个 `ultrasonic_*_link`。

## 17. Gazebo 三维模式

### 17.1 启动 Gazebo 11

```bash
ros2 launch mower_bringup mower_gazebo.launch.py \
  world:=simple_lawn \
  mower_model:=generic \
  gui:=true \
  rviz:=true \
  panel:=true
```

### 17.2 无界面冒烟测试

```bash
ros2 launch mower_bringup mower_gazebo.launch.py \
  world:=simple_lawn \
  gui:=false \
  rviz:=false \
  panel:=false \
  voice_backend:=log
```

### 17.3 Gazebo 数据检查

```bash
ros2 topic echo /gazebo/odom --once
ros2 topic echo /odom --once
ros2 topic hz /mower/camera/image_raw
ros2 topic hz /mower/scan
ros2 topic echo /mower/proximity_status
```

Gazebo 使用 `/gazebo/odom` 作为外部里程计，支持节点转换并发布标准 `/odom`。

当前 Gazebo 模式主要验证 RGB 相机、基础激光和底盘运动。四路超声波高保真插件、`ros_gz`/Fortress 和完整 X7 双目物理链路尚未交付。X7 Gazebo 的感知参数加载也与 SIL 不完全一致，完整 X7 ROS 接口联调优先使用 SIL。

## 18. 自动化场景

### 18.1 查看已有场景

```bash
find scenarios -maxdepth 1 -name '*.yaml' -print | sort
```

主要场景包括：

- `baseline_mowing.yaml`
- `pause_and_resume.yaml`
- `cancel_mission.yaml`
- `low_battery_resume.yaml`
- `lifted_during_mowing.yaml`
- `obstacle_stop_and_resume.yaml`
- `lidar_dropout_stop.yaml`
- `flower_bed_exclusion.yaml`
- `temporary_dynamic_obstacle.yaml`
- `dynamic_obstacle_crossing.yaml`
- `persistent_obstacle_replan.yaml`

### 18.2 运行单个场景

先启动适合自动化的 SIL：

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  mower_model:=generic \
  navigation_backend:=nav2 \
  rviz:=false \
  panel:=false \
  voice_backend:=log
```

如果只运行不依赖 Nav2 重规划的基础场景，可以改用 `navigation_backend:=deterministic` 加快执行；`persistent_obstacle_replan` 等场景需要 Nav2。

另一个终端运行：

```bash
ros2 run mower_tests scenario_runner \
  --scenario scenarios/obstacle_stop_and_resume.yaml \
  --output /tmp/mower_scenario_results
```

低电返充：

```bash
ros2 run mower_tests scenario_runner \
  --scenario scenarios/low_battery_resume.yaml \
  --output /tmp/mower_scenario_results
```

### 18.3 运行全部场景

```bash
for scenario_file in scenarios/*.yaml; do
  echo "Running ${scenario_file}"
  ros2 run mower_tests scenario_runner \
    --scenario "${scenario_file}" \
    --output /tmp/mower_scenario_results || break
done
```

场景会生成 JSON、Markdown 和 JUnit XML 证据。运行前确保没有手工任务，场景之间如有失败，应先清理安全输入、动态障碍和仿真状态。

## 19. 任务报告、日志和 rosbag

### 19.1 任务报告

```bash
ls -lt /tmp/mower_reports
```

报告路径也会出现在 Action Result 和 `/mower/mission_metrics` 中：

```text
/tmp/mower_reports/<task_id>.json
/tmp/mower_reports/<task_id>.md
```

### 19.2 场景证据

```bash
ls -lt /tmp/mower_scenario_results
```

每个场景通常包含：

```text
<scenario_id>.json
<scenario_id>.md
<scenario_id>.xml
```

### 19.3 面板审计日志

```bash
ls -lt /tmp/mower_panel_logs
```

0.4.4 任务面板的自动测试场景、手动注入、Action 和 Service 结果都会写入会话日志。面板中的“清空视图”不会删除磁盘日志。

### 19.4 录制关键 Topic

```bash
ros2 bag record \
  -o /tmp/mower_bag \
  /mower/mission_status \
  /mower/navigation_status \
  /mower/safety_status \
  /mower/proximity_status \
  /mower/coverage_status \
  /battery_state \
  /odom \
  /cmd_vel_nav \
  /cmd_vel \
  /mower/blade_command \
  /mower/blade_enabled
```

回放前停止正常仿真，避免同名 Topic 同时存在真实 Publisher：

```bash
ros2 bag info /tmp/mower_bag
ros2 bag play /tmp/mower_bag
```

图像和 LaserScan 数据量较大，只在需要时加入 rosbag。

## 20. 参数检查

列出、读取和导出参数：

```bash
ros2 param list /mower_mission
ros2 param get /mower_mission return_battery
ros2 param get /mower_mission resume_battery
ros2 param get /mower_safety max_linear_speed
ros2 param get /mower_perception scan_topic
ros2 param dump /mower_mission
```

检查 X7 配置是否生效：

```bash
ros2 param get /mower_simulation product_profile
ros2 param get /mower_simulation maximum_speed_mps
ros2 param get /mower_sensors stereo_enabled
ros2 param get /mower_sensors lidar_enabled
ros2 param get /mower_perception scan_topic
```

预期结果包括：

```text
product_profile = orion_x7
maximum_speed_mps = 0.45
stereo_enabled = true
lidar_enabled = false
scan_topic = /mower/vision_scan
```

除语音音量等明确支持的运行时参数外，很多节点只在启动时读取参数。即使 `ros2 param set` 返回成功，也不代表缓存的内部对象会立即重建；产品配置和传感器拓扑应通过重启生效。

## 21. 重置与安全清理

### 21.1 标准清理顺序

```bash
ros2 topic pub --once /emergency_stop std_msgs/msg/Bool "{data: false}"
ros2 topic pub --once /bumper std_msgs/msg/Bool "{data: false}"
ros2 topic pub --once /mower/lifted std_msgs/msg/Bool "{data: false}"
ros2 topic pub --once /mower/tilted std_msgs/msg/Bool "{data: false}"

ros2 service call /mower/sensors/set_obstacle \
  std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/obstacles/reset \
  std_srvs/srv/Trigger "{}"
ros2 service call /mower/reset_safety \
  std_srvs/srv/Trigger "{}"
ros2 service call /mower/reset_simulation \
  std_srvs/srv/Trigger "{}"
```

如果测试中关闭了传感器，还要按当前硬件配置选择性恢复。下面命令不要不加区分地全部执行：

```bash
ros2 service call /mower/sensors/set_camera \
  std_srvs/srv/SetBool "{data: true}"
ros2 service call /mower/sensors/set_lidar \
  std_srvs/srv/SetBool "{data: true}"
ros2 service call /mower/sensors/set_ultrasonic \
  std_srvs/srv/SetBool "{data: true}"
ros2 service call /mower/sensors/set_rtk \
  std_srvs/srv/SetBool "{data: true}"
```

不要在 `orion_x7` 产品模式中把激光和超声波恢复为 `true`；该模式 URDF 没有对应传感器 Link。只有恢复本次测试实际关闭的数据源。

### 21.2 停止系统

在运行 Launch 的终端按 `Ctrl-C`，等待节点干净退出。不要用不限定目标的 `pkill` 或 `killall`，否则可能终止同机其他 ROS 项目。

## 22. 构建与回归测试

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
python3 scripts/check_version.py
colcon test --event-handlers console_direct+
colcon test-result --verbose
```

只查看失败测试：

```bash
colcon test-result --all --verbose
```

## 23. 常见问题

### 23.1 找不到包、接口或 Service

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 daemon stop
ros2 daemon start
ros2 node list
ros2 service list -t | sort
```

确认所有终端的 `ROS_DOMAIN_ID` 和 `ROS_LOCALHOST_ONLY` 一致。

### 23.2 Topic 存在但没有数据

```bash
ros2 topic info /mower/scan --verbose
ros2 topic hz /mower/scan
```

常见原因：

- `orion_x7` 默认禁用激光和超声波；
- 传感器被故障注入关闭；
- 启动时使用了 `sensors:=false` 或 `camera:=false`；
- Publisher 已创建，所以 Topic 名称存在，但节点根据配置不发布消息；
- QoS 不匹配；
- Gazebo 插件没有成功加载。

### 23.3 任务 Goal 被拒绝

检查：

```bash
ros2 topic echo /mower/mission_status --once
ros2 topic echo /mower/safety_status --once
ros2 topic echo /battery_state --once
```

可能原因：已有任务、电量低于 30%、安全状态锁存，或目标覆盖率不在 `(0, 1]`。

### 23.4 任务不运动

```bash
ros2 topic hz /cmd_vel_nav
ros2 topic echo /cmd_vel
ros2 topic echo /mower/safety_status
ros2 topic echo /mower/proximity_status
ros2 lifecycle get /controller_server
```

重点检查 `command_timeout`、`proximity_stale`、`obstacle_stop`、`critical_battery`、`charging`、`out_of_bounds` 和 Nav2 Lifecycle 状态。

### 23.5 刀盘请求为 true 但没有启用

```bash
ros2 topic echo /mower/blade_command
ros2 topic echo /mower/blade_enabled
ros2 topic echo /mower/safety_status
```

`blade_command` 是上游请求，`blade_enabled` 才是经过安全仲裁后的最终状态。充电、越界、急停、碰撞、抬升、倾倒、严重低电、命令超时和近障停车都会禁止刀盘。

### 23.6 WAV 没有声音

```bash
ros2 topic echo /mower/voice/status --once
ros2 service call /mower/voice/test std_srvs/srv/Trigger "{}"
```

无声卡或远程环境改用：

```bash
ros2 launch mower_bringup mower_sil.launch.py voice_backend:=log
```

### 23.7 Nav2 一直等待 `/mower/scan`

`orion_x7` 产品模式发布 `/mower/vision_scan`，而当前 Nav2 Costmap 使用 `/mower/scan`。可以切换到 `orion_x7_research` 完成激光实验，或者修改 Nav2 参数，将两个 Costmap 障碍层的数据源配置为 `/mower/vision_scan` 后重新启动。

### 23.8 X7 自动返充超时

这是物理量充电模型和 90 秒任务超时之间的已知参数不匹配。不要把该结果误判为返航路径失败；观察 `/mower/mission_status` 中是否已经完成 `RETURNING_TO_DOCK → CHARGING`。完整修复应增加 SIL 充电时间倍率或使用独立的 X7 测试参数文件。

## 24. 推荐联调流程

一次完整的 X7 SIL 联调建议按以下顺序执行：

1. 启动 `mower_model:=orion_x7`；
2. 检查节点、Service 和 Action；
3. 确认 `/mower/hardware_status`、RTK、双目图像和 `/mower/vision_scan`；
4. 请求一次 35 cm 割幅覆盖规划；
5. 发送 5%～20% 目标覆盖率的任务；
6. 观察任务、导航、安全、近障、电池和覆盖状态；
7. 测试暂停与恢复；
8. 注入并清除确定性障碍；
9. 分别验证 RTK 失锁、图像断流和安全联锁；
10. 解除所有输入并复位安全和仿真；
11. 检查任务报告、面板日志和场景证据；
12. 最后运行构建与回归测试。

项目已有的版本验证记录和历史专项手册位于 [`test_cases/`](test_cases/)，接口定义位于 [`src/mower_interfaces/`](src/mower_interfaces/)。当代码接口发生变化时，应以接口文件和当前 Launch 文件为准，并同步更新本文档。
