# 凡猫测试学院｜智能割草机测试实训平台

这是一个面向 ROS 2 和机器人测试教学的智能割草机仿真工作空间。当前版本是 `0.5.0`，提供 Nav2 全局规划与局部控制、可控动态障碍、阻塞恢复、三维多传感器 SIL/Gazebo、低电返充、离线中文语音播报、品牌化三维模型、Orion X7 硬件对标产品配置，可自动恢复的测试场景编排，以及定位漂移/跳变、障碍物无法识别、幻影障碍物、障碍物接触检测等异常场景故障注入能力。

产品需求见 [智能割草机仿真系统 PRD](../docs/智能割草机仿真系统PRD.md)，本次增量见 [0.4.4 版本功能规划](../docs/智能割草机0.4.4版本功能规划.md)。

完整命令行联调与故障注入见 [ROS 2 命令操作手册](ROS2命令操作手册.md)。

> 当前是教学仿真系统，不是生产级割草机控制器。真实视觉识别、完整 GNSS/视觉融合状态估计、HIL 和实机适配尚未交付。

## 当前能力

- ROS 2 Humble `ament_cmake` 接口包和 `ament_python` 功能包。
- Xacro 三维割草机模型，包含底盘、车轮、刀盘、相机、激光雷达和四路超声波坐标系。
- 公司 Logo 透明品牌资产，以及机身顶部和左右侧可开关的纯视觉品牌贴图。
- `RobotModel`、LaserScan、Camera 和四方向近障 Marker 的 RViz2 可视化。
- 确定性 SIL RGB 测试图案、二维激光和前/后/左/右超声波数据。
- 激光扇区与超声波最小距离融合，以及 `CLEAR/SLOW/STOP/STALE` 结构化状态和诊断。
- 行驶方向近障连续减速、停车、刀盘关闭、断流失效安全和障碍清除恢复。
- Gazebo 11 三维草坪、花坛、充电桩、障碍物、RGB 相机和基础激光雷达。
- 固定时间步差速运动学。
- 里程计、IMU、电池、刀盘状态、覆盖栅格和覆盖指标。
- 矩形草坪的确定性平行往复式路径规划。
- 可配置刀盘宽度、重叠率、安全边距和覆盖方向。
- `ExecuteMowingMission` 自主任务 Action 和轻量闭环路径跟随。
- Nav2 NavFn 全局规划、DWB 局部控制、静态/障碍/膨胀代价地图和双导航后端。
- 命名动态障碍的创建、移动、删除、重置及确定性运动。
- `NAVIGATING/AVOIDING/BLOCKED/REPLANNING/RECOVERING` 导航状态和有限恢复。
- 任务面板重规划、跳段控制，以及重规划、恢复、阻塞时长和漏段指标。
- 一个或多个圆形花坛禁区的轨迹切分、膨胀和栅格 A* 安全转场。
- 任务暂停、恢复、取消、无进展超时、有限路径段重试和安全中止。
- 低电返充、加速充电、返回中断位置和断点续作。
- 速度限幅、命令超时、急停、碰撞、抬起和倾倒联锁。
- 越界和充电状态联锁。
- 已割、漏割、重复覆盖、行驶距离、刀盘时间和能耗指标。
- 含软件版本、UTC 起止时间和累计耗电的 JSON、Markdown 任务报告，以及 JSON、Markdown、JUnit 场景证据。
- RViz2 草坪、禁入区、充电桩、三维割草机、安全状态和覆盖栅格可视化。
- 浅色中文任务管理面板，支持任务预设、创建、暂停、恢复、取消和实时状态观察。
- 测试注入标签页，支持覆盖规划、电量、确定性障碍、传感器断流、安全联锁和仿真复位。
- 安全联锁注入风险确认门控，以及统一的异步调用结果日志。
- 日志监控区记录可复现 ROS 2 CLI 指令和结果，并持久化到
  `/tmp/mower_panel_logs/mower_panel_*.log`。
- 自动测试场景支持临时障碍、四类传感器短时断流和近障感知双断流，具备倒计时、
  自动恢复、主动取消恢复和完整日志时间线。
- 离线中文 WAV 语音播报，覆盖任务、障碍、安全、低电和充电事件。
- 语音优先级、去重、冷却、紧急打断、静音、音量、测试与故障降级。
- 最近一次规划路径和机器人实际行驶轨迹可视化。
- `map → odom → base_link → chassis/sensors` 唯一所有权 TF 树。
- 仿真和安全状态重置 Service。
- 核心几何、覆盖、安全和可视化布局逻辑的 Python 单元测试。
- 定位故障注入（`/mower/faults/set_localization`）：漂移与阶跃跳变，`/odom`
  估计位姿与真实状态分离，`/mower/ground_truth` 发布真实位姿。
- 障碍感知故障注入（`/mower/faults/set_perception`）：动态障碍盲区、全部障碍
  盲区、幻影障碍物，真实位姿测距与 `/mower/contact` 接触检测。
- `scenarios/abnormal/` 异常场景库与新增场景事件（定位/感知故障、RTK、急停、
  碰撞、倾倒、安全复位），场景证据记录接触次数和行驶距离。
- `generic`、`orion_x7` 和 `orion_x7_research` 可切换硬件配置。
- Orion X7 对标尺寸、四轮外观、双刀盘、双目相机、RTK、20 V/10 Ah 电池
  属性、0.45 m/s 速度限制和硬件状态监控。

## Orion X7 硬件配置

产品对标模式：

```bash
ros2 launch mower_bringup mower_sil.launch.py mower_model:=orion_x7
```

研究增强模式保留激光和四路超声波：

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  mower_model:=orion_x7_research
```

关键状态和双目数据：

```bash
ros2 topic echo /mower/hardware_status
ros2 topic echo /mower/rtk/fix
ros2 topic hz /mower/camera/left/image_raw
ros2 topic hz /mower/camera/right/image_raw
ros2 topic echo /mower/proximity_status
```

RTK 信号注入：

```bash
ros2 service call /mower/sensors/set_rtk \
  std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/sensors/set_rtk \
  std_srvs/srv/SetBool "{data: true}"
```

`orion_x7` 中 `/mower/vision_scan` 是确定性双目深度代理，不代表真实相机算法；
`HardwareStatus.kinematic_approximation=true` 表明 AWD 和后轮转向尚使用平面运动学
近似。

任务管理面板的“硬件配置”标签页提供三个配置预设。面板会自动选中当前运行配置；
选择其他配置后可以复制完整启动命令。由于配置会改变URDF和传感器拓扑，必须
停止当前仿真并使用复制的命令重启，不支持运行时热切换。

## 工作空间结构

```text
lawn_mower_ws/
├── lawns/                       # 草坪资产
├── scenarios/                   # 测试场景
├── scripts/                     # 发布一致性检查
├── src/
│   ├── mower_interfaces         # ROS 2 接口
│   ├── mower_description        # Xacro 三维模型和传感器安装坐标系
│   ├── mower_sensors            # 确定性 SIL 相机、激光和超声波
│   ├── mower_perception         # 传感器新鲜度、近障融合和诊断
│   ├── mower_gazebo             # Gazebo 世界、模型插件和冒烟入口
│   ├── mower_simulation         # 二维 SIL 仿真
│   ├── mower_coverage_planner   # 覆盖路径规划
│   ├── mower_safety             # 速度和刀盘安全仲裁
│   ├── mower_mission            # 自主任务、路径跟随和返充续作
│   ├── mower_navigation         # Nav2 配置、静态地图与动态障碍管理
│   ├── mower_metrics            # 指标累计与任务报告
│   ├── mower_tests              # YAML 场景执行与三格式证据
│   ├── mower_visualization      # RViz2 数据和教学视图
│   ├── mower_voice              # 离线语音事件、调度、WAV/Log 后端
│   └── mower_bringup            # 配置与启动入口
├── test_cases/                  # 后续验收资产
└── VERSION
```

## 环境要求

- Ubuntu 22.04 LTS
- ROS 2 Humble Desktop
- Python 3.10
- 可选：Gazebo 11、`gazebo_ros_pkgs` 和 `gazebo_plugins`（三维模式）
- Nav2：`navigation2`、NavFn、DWB、Costmap 和 Lifecycle 组件

## 构建

```bash
cd examples/lawn_mower_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## 启动基础 SIL

```bash
ros2 launch mower_bringup mower_sil.launch.py
```

该命令默认打开 RViz2，并启动以下节点：

- `mower_simulation`
- `mower_robot_state_publisher`
- `mower_sensors`
- `mower_perception`
- `mower_coverage_planner`
- `mower_safety`
- `mower_mission`
- `mower_navigation_world`
- Nav2 Controller、Planner、Behavior、BT Navigator 和 Lifecycle Manager
- `mower_metrics`
- `mower_voice`
- `mower_visualization`
- `mower_rviz`
- `mower_task_panel`

任务管理面板会随启动命令自动打开。可以选择标准覆盖、快速演示或节能覆盖
预设，也可以调整草坪 ID、目标覆盖率、刀盘宽度、重叠率、边缘路径和低电返充
策略；面板中的取消按钮使用 ROS 2 Action 标准取消协议。“测试注入”标签页
直接调用 ROS 2 Service 或发布 Topic，不执行 Shell，可用于验证覆盖规划、电量、
障碍物、传感器断流和安全联锁。安全触发按钮必须先勾选风险确认。底部“日志
监控”按时间记录面板操作对应的 ROS 2 指令与执行结果，支持复制、自动滚动和
清空视图；完整会话仍保存在界面显示的日志文件路径中。

“测试注入”页顶部提供自动测试场景。选择预设和故障持续时间后，面板会执行
白名单内的注入操作并倒计时，到期自动发送恢复指令；提前点击“取消并恢复”或
关闭面板也会恢复场景涉及的传感器。场景运行期间手动传感器注入暂时锁定，安全
联锁仍保持独立的人工风险确认。所有场景阶段及底层ROS 2命令均进入日志监控。

无图形或 CI 环境使用 Log 语音后端：

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  rviz:=false panel:=false voice_backend:=log
```

`sensors:=false` 可显式进入 0.2.0 兼容模式；`camera:=false` 只关闭图像流，
激光、超声波和近障安全仍保持启用。

`voice:=false` 可完全关闭语音节点；桌面默认使用 `wav`，无声卡或 CI 推荐
`voice_backend:=log`。WAV 后端不可用时会自动降级为 Log，不影响任务与安全闭环。

查看状态：

```bash
ros2 topic echo /mower/coverage_status
ros2 topic echo /mower/safety_status
ros2 topic echo /mower/proximity_status
ros2 topic echo /mower/scan
ros2 topic echo /mower/ultrasonic/front
ros2 topic echo /odom
ros2 topic echo /mower/markers
ros2 topic echo /mower/voice/event
ros2 topic echo /mower/voice/status
ros2 topic echo /mower/navigation_status
ros2 topic echo /mower/dynamic_obstacles
ros2 topic echo /map
```

语音控制与测试：

```bash
ros2 service call /mower/voice/set_enabled std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/voice/set_enabled std_srvs/srv/SetBool "{data: true}"
ros2 service call /mower/voice/test std_srvs/srv/Trigger "{}"
ros2 service call /mower/voice/stop std_srvs/srv/Trigger "{}"
ros2 param set /mower_voice volume 0.6
```

任务管理面板中的“语音播报”区域提供同等的开启、静音、音量、测试和停止操作，
并显示当前后端、播放事件、队列数量和降级原因。

确定性故障和障碍注入：

```bash
ros2 service call /mower/sensors/set_obstacle std_srvs/srv/SetBool "{data: true}"
ros2 service call /mower/sensors/set_lidar std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/sensors/set_ultrasonic std_srvs/srv/SetBool "{data: false}"
ros2 service call /mower/sensors/set_camera std_srvs/srv/SetBool "{data: false}"
```

动态障碍管理：

```bash
ros2 service call /mower/obstacles/manage mower_interfaces/srv/ManageObstacle \
  "{command: spawn, obstacle_id: person_1, x: -2.0, y: -2.5, radius: 0.20, velocity_x: 0.0, velocity_y: 0.25}"

ros2 service call /mower/obstacles/manage mower_interfaces/srv/ManageObstacle \
  "{command: move, obstacle_id: person_1, x: -1.0, y: -1.5, radius: 0.20, velocity_x: 0.0, velocity_y: 0.0}"

ros2 service call /mower/obstacles/manage mower_interfaces/srv/ManageObstacle \
  "{command: remove, obstacle_id: person_1}"

ros2 service call /mower/obstacles/reset std_srvs/srv/Trigger "{}"
```

请求矩形草坪覆盖路径：

```bash
ros2 service call /mower/plan_coverage mower_interfaces/srv/PlanCoverage "{min_x: -4.0, min_y: -3.0, max_x: 4.0, max_y: 3.0, cutting_width: 0.42, overlap_ratio: 0.10, safety_margin: 0.25, sweep_angle: 0.0}"
```

服务成功后，最近一次路径会发布到 `/mower/coverage_plan` 并显示在 RViz2。RViz2 默认展示：

- 深绿色草坪和黄色作业边界。
- 红色花坛禁入区和蓝色充电桩。
- 割草机机身、朝向、刀盘范围和安全光环。
- 激光回波、四方向超声波距离颜色和 RGB 测试图像。
- 浅绿色已割栅格、蓝色规划路径和黄色实际轨迹。
- 覆盖率、电量、刀盘和安全状态文本。

## 执行自主割草任务

```bash
ros2 action send_goal \
  /mower/execute_mowing_mission \
  mower_interfaces/action/ExecuteMowingMission \
  "{lawn_id: simple_lawn_v1, target_coverage_ratio: 0.98, cutting_width: 0.42, overlap_ratio: 0.10, sweep_angle: 0.0, include_edge_pass: true, enable_recharge: true}" \
  --feedback
```

暂停和恢复：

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

取消任务使用 ROS 2 Action Cancel。无论完成、取消或中止，任务节点都会发送零速度、关闭刀盘并取消充电请求。

任务结束后报告默认写入：

```text
/tmp/mower_reports/<task_id>.json
/tmp/mower_reports/<task_id>.md
```

## 自动化场景

先启动无图形 SIL，再执行场景：

```bash
ros2 launch mower_bringup mower_sil.launch.py rviz:=false panel:=false

ros2 run mower_tests scenario_runner \
  --scenario scenarios/low_battery_resume.yaml \
  --output /tmp/mower_scenario_results
```

当前场景包括正常覆盖、花坛禁区、暂停恢复、任务取消、运行中低电续作、抬起中止、障碍停车恢复、动态障碍横穿和持久障碍重规划。场景执行器输出 JSON、Markdown 和 JUnit XML；时间线可注入传感器、电量、绝对或车前相对动态障碍，并校验状态、指标和语音事件证据。

障碍停车恢复场景：

```bash
ros2 run mower_tests scenario_runner \
  --scenario scenarios/obstacle_stop_and_resume.yaml \
  --output /tmp/mower_scenario_results
```

## Gazebo 三维模式

ROS 2 Humble 环境使用已安装的 Gazebo 11 Classic 与 `gazebo_ros` 插件：

```bash
ros2 launch mower_bringup mower_gazebo.launch.py \
  world:=simple_lawn rviz:=true panel:=true
```

无图形冒烟测试：

```bash
ros2 launch mower_bringup mower_gazebo.launch.py \
  world:=simple_lawn gui:=false rviz:=false panel:=false
```

Gazebo 发布 320×180、10 FPS 目标的 `/mower/camera/image_raw`、`/mower/camera/camera_info`，以及 `/mower/scan` 和 `/gazebo/odom`；支持节点把 Gazebo 里程计转换为标准 `/odom`，同时保留任务、覆盖、电池和报告能力。Gazebo 中的近障闭环使用激光四方向扇区；四路超声波 Gazebo 插件和 Fortress/`ros_gz` 适配属于后续 P1，不会静默回退到 SIL。无硬件加速的 headless 环境中，相机实际帧率取决于软件渲染性能。

手动控制原始速度和刀盘请求：

```bash
ros2 topic pub /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.0}}" -r 10
ros2 topic pub /mower/blade_command std_msgs/msg/Bool "{data: true}" -r 2
```

最终进入仿真器的是安全节点发布的 `/cmd_vel` 和 `/mower/blade_enabled`。

重置仿真：

```bash
ros2 service call /mower/reset_simulation std_srvs/srv/Trigger "{}"
```

## 测试

先检查工作空间和各 ROS 包版本一致：

```bash
python3 scripts/check_version.py
```

不依赖 ROS 环境的核心测试：

```bash
PYTHONPATH=src/mower_coverage_planner:src/mower_simulation:src/mower_safety:src/mower_sensors:src/mower_perception:src/mower_visualization:src/mower_mission:src/mower_metrics:src/mower_tests:src/mower_voice:src/mower_navigation \
python3 -m pytest \
  src/mower_coverage_planner/test \
  src/mower_simulation/test \
  src/mower_safety/test \
  src/mower_sensors/test \
  src/mower_perception/test \
  src/mower_visualization/test \
  src/mower_mission/test \
  src/mower_metrics/test \
  src/mower_tests/test \
  src/mower_voice/test \
  src/mower_navigation/test
```

如果仓储机器人示例正在同一台机器运行，请为割草机选择独立 ROS Domain，避免两个教学工程共用的 `/odom`、`/battery_state` 等标准 Topic 相互影响：

```bash
export ROS_DOMAIN_ID=77
```

ROS 2 环境中可执行：

```bash
colcon test --event-handlers console_direct+
colcon test-result --verbose
```

快速验证完整覆盖闭环时，可使用更小的确定性 CI 草坪：

```bash
ros2 launch mower_bringup mower_sil.launch.py \
  rviz:=false panel:=false \
  config:=$(pwd)/src/mower_bringup/config/mower_ci.yaml
```

## 版本边界

`0.4.4` 已完成 Orion X7 产品配置、双目与 RTK 接口、硬件状态、物理量电池
模型和可恢复测试场景编排。后续版本计划增加：

1. GNSS、IMU、轮速与视觉融合状态估计器和定位健康。
2. 视觉语义识别和动态轨迹预测。
3. 雨水、坡地、湿滑和更完整的传感器故障注入。
4. 任意多边形、复杂禁区、补割规划、测试配置保存和动态障碍编辑器。
5. Gazebo Fortress/`ros_gz`、Gazebo 超声波、HIL 和实机适配。
6. Piper 离线 TTS、多语言、多音色和动态音频设备恢复。
