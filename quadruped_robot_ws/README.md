# 凡猫测试学院｜四足机器人仿真测试实训平台

`quadruped_robot_ws` 是面向 ROS 2 机器人测试教学的四足机器人仿真项目。当前版本为
`0.8.0`，同时提供确定性软件在环（SIL）快速回归和 Gazebo Classic 11 接触动力学
实验环境，重点验证动态能耗、续航投影、传感器质量、故障恢复和安全联锁闭环。

> 本项目是可复现的教学测试模型，不代表商业四足机器人、真实接触动力学、实机性能或
> 功能安全认证。Excel 测试用例中的典型门限不会被当作具体产品规格。

## 0.8.0 新增能力

- 新增基于 12 关节速度/力矩（无力矩时使用速度代理）的动态功率估算，并计入电子负载、
  驱动效率、能量回收、内阻压降和热效应。
- 新增 `EnergyMetrics`，持续发布瞬时/平均/峰值功率、累计电量、等效/实际运行时间与
  里程、Wh/km、预计剩余时间和预计剩余里程。
- 支持真实时间和 `time_scale` 加速续航测试；默认行走工况为 20 倍、待机工况为 50 倍。
- 提供标准 Walk、平地 Trot、待机、高负载 Trot、坡道 Walk、低温电池和老化电池
  7 套参数；支持运行时切换与重新开始计量。
- Gazebo/RViz 启动链路默认启用动态续航模型，RViz 在机器人上方显示 SOC、功率、
  Wh/km 和预计剩余时间。
- 新增有边界的续航任务工具，自动执行安全门检查、STAND、WALK/TROT、计量和 STAND 收尾。
- 动态 SOC 继续接入原有低电量分级限速、返航和 BMS 安全停车闭环。
- 新增 7 个 0.8.0 续航场景，自动场景总数由 120 扩展至 127。

## 保留的 0.7.3 能力

- 新增 `LIE_DOWN` 状态和 1 秒平滑趴下轨迹，覆盖完整 12 关节命令集。
- 线速度/角速度命令先执行 `±0.50 m/s`、`±1.00 rad/s` 限幅，再按
  `0.60 m/s²`、`1.50 rad/s²` 斜坡输出，超速请求会接受并明确返回实际限幅值。
- 修正负线速度只改变数值、不反转腿部扫掠方向的问题，支持可观察的后退步态。
- Walk 支撑占空比提升至 `0.80`，保证单腿支撑占空比不低于 `0.75`，三腿支撑时间
  占比不低于 `90%`。
- 控制节点跟随运行中急停进入 `SAFE_STOP`；安全复位后还必须调用
  `/quadruped/control/recover` 回到 `STAND`，旧运动命令不会自动恢复。
- 新增 6 个 0.7.3 发布场景，自动场景总数由 114 扩展至 120。

## 保留的 0.7.2 能力

- 修正前向深度相机的标准光学坐标系，点云 Header 使用
  `front_depth_camera_optical_frame`，修复 RViz 中点云方向错误和大块紫色顶棚问题。
- 控制服务和 HMI 主动运动请求接入安全状态门禁；未收到安全状态或安全门非 READY 时，
  `WALK/TROT` 明确返回拒绝，不再出现“命令已接受但机器人不动作”。
- `angular_z` 映射为左右腿髋屈伸差分幅值，可在 RViz/Gazebo 中观察左右转向动作。
- 新增 `terrain_teleport.py`，用统一 ROS 2 命令把机器人放到低摩擦、软地、15°坡道和
  标准楼梯入口，并输出建议速度和姿态门限。
- Gazebo Launch 新增 `spawn_x/y/z/yaw` 和 `gazebo_unstable_deg` 参数；坡道实验默认使用
  25°失稳门限，避免 15°坡面与通用 SIL 15°门限发生边界冲突。
- Gazebo 硬件与控制节点从一致的 STAND 姿态上线，降低物理解冻瞬间的跳跃和倾倒风险。
- 新增 7 个 0.7.2 发布场景，自动场景总数由 107 扩展至 114。

## 保留的 0.7.1 能力

- Gazebo 与 RViz 进入同一个 Launch，默认一次启动两个可视化窗口并统一使用仿真时间。
- 将 Gazebo ground-truth 里程计转换为 `world → base_footprint` 动态 TF，修复 RViz
  无法在世界坐标中跟踪机器人的问题。
- 自动解析当前 Gazebo SDF World，将硬质平地、低摩擦通道、软地、15° 坡道和楼梯
  发布为 RViz Marker，避免维护第二份手工地形坐标。
- RViz 默认显示完整实验地形、机器人模型、前向深度点云、ground-truth 里程计和行走轨迹。
- Gazebo 运行时参数由旧的 `quadruped_0_3_0.yaml` 修复为当前 `quadruped_0_7_1.yaml`。
- Python/Shell 可执行文件固定使用 LF，支持从 Windows checkout 直接在 WSL2 中构建和启动。

## 保留的 0.7.0 能力

- 新增 `quadruped_sensor_health`，统一发布 IMU、编码器、接触检测和状态估计质量指标。
- 增加 `/quadruped/sensor_health/set_profile` 和 `/quadruped/sensor_health/reset` 服务。
- IMU 冻结、编码器卡死、接触误报/漏报、估计 NaN 或超时会触发锁存 `SAFE_STOP`。
- IMU 野值和估计跳变由残差门拒绝，状态降级但保持安全运行；编码器卡死和 NaN 故障要求显式重新初始化。
- 增加 9 类传感器/估计器故障和 20 个自动场景，总场景数由 87 扩展至 107。

## 保留的 0.6.0 能力

- 新增 `quadruped_hmi`，统一 REMOTE/APP 指令映射、连接门禁、状态指示和日志质量诊断。
- 操作员指令经 `/quadruped/hmi/send_command` 进入控制状态机，急停直接接入锁存安全门。
- HMI 根据机器人、安全、电源和通信状态发布蓝/绿/黄/红指示与蜂鸣状态。
- 新增 `quadruped_reliability`，诊断长稳运行、内存/句柄、CPU、重启、看门狗、存储和回归质量。
- 主控进程失效触发 `SAFE_STOP`；存储写满停止日志但保持核心运行，并阻止版本发布。
- 增加 6 类可靠性故障注入和 13 个自动场景，总场景数由 74 扩展至 87。
- 修复安全锁存原因可能被后续姿态告警覆盖的问题。

## 保留的 0.5.0 能力

- 新增 `quadruped_power`，发布 SOC、功耗、续航/里程估算、充电状态与 BMS 保护状态。
- 低电量分级触发 60%/30% 运动限速和返航请求；欠压、过流、过温或耗尽触发停车。
- 新增 `quadruped_communication`，诊断 CAN 负载/错误、主机与遥控链路、丢包、时延和时间同步。
- 主机或遥控链路超时、CAN bus-off、不可拒绝的畸形输入接入锁存 `SAFE_STOP`。
- 新增独立远程急停服务和控制看门狗故障注入，恢复后必须显式复位。
- 增加电源与通信 Profile 服务，以及 11 类相关故障注入（含控制看门狗）。
- 新增 18 个自动场景，自动场景总数由 56 扩展至 74。

## 保留的 0.4.0 能力

- 控制周期 P99/Max、主机时延、MPC 求解预算和失败兜底诊断。
- 地面反力误差、摩擦锥利用率、力矩跟踪、饱和占比和模式切换平滑性 Oracle。
- RL 策略动作边界限幅，不允许越界动作直接进入执行链路。
- 新增 `quadruped_actuator`，模拟力矩标定、软限位、温升、降额、过流和总线保护。
- 控制或执行器不安全状态接入锁存 `SAFE_STOP`，恢复后必须显式复位。
- 增加控制与执行器 Profile 服务，以及 8 类相关故障注入。
- 新增 17 个自动场景，自动场景总数由 39 扩展至 56。

## 保留的 0.3.0 能力

- 确定性局部高程图、有效掩码、地形分类和量化感知状态。
- `NOMINAL / DEGRADED / STALE / UNSAFE` 新鲜度与质量闭环。
- 未知区域安全避让的四足落足点候选规划。
- 可通过 ROS 2 Service 配置地形、光照、材质、遮挡和同步误差。
- 感知断流、地图冻结和相机遮挡故障注入；陈旧或不安全感知触发锁存停车。
- Gazebo 前向深度图、相机参数和点云接口。
- 39 个自动场景，其中 12 个为感知与规划耦合场景。

## 保留的 0.2.0 能力

- Gazebo Classic 11、`gazebo_ros2_control` 和 12 关节轨迹控制器。
- 硬质平地、低摩擦通道、软地、15°坡道和 12 cm 标准楼梯地形实验室。
- Gazebo IMU、四足接触聚合、关节状态和地面真值里程计。
- 安全关节命令到 `joint_trajectory_controller` 的运行时桥接。
- 可执行地形能力 Oracle：坡度、摩擦、台阶、负载、柔软度和侧向外力边界。
- 27 个地形、抗扰、运动与安全自动场景。

## 保留的 0.1.0 能力

- 自有 12 关节模型：每条腿包含髋外展、髋屈伸和膝关节。
- `IDLE → STAND → WALK/TROT → STAND → IDLE` 合法状态迁移和非法迁移拒绝。
- Walk 与 Trot 确定性相位、四足接触、关节轨迹、里程计和 TF。
- IMU 姿态、四足接触与数据新鲜度状态估计。
- 完整关节集、有限值、关节限位和运动速度安全校验。
- 失稳、传感器断流、足端接触异常和命令超时的锁存安全停止。
- IMU 横滚/俯仰、IMU 断流和足端接触丢失故障注入。
- 15 个自动场景，输出 JSON、JUnit XML 和 Markdown 同源证据。

## 软件包结构

```text
src/
├── quadruped_interfaces       # 状态、接触、步态、故障和服务接口
├── quadruped_description      # 12 关节 Xacro 与 RViz
├── quadruped_simulation       # 确定性关节、IMU、接触、里程计 SIL
├── quadruped_control          # 状态机、运动控制与控制性能诊断
├── quadruped_actuator         # 力矩、温升、限位、通信与保护模型
├── quadruped_power            # SOC、续航、低电量与 BMS 保护模型
├── quadruped_communication    # CAN、主机/遥控链路与输入完整性模型
├── quadruped_hmi              # 操作员指令、APP、状态指示与日志追溯
├── quadruped_reliability      # 长稳、资源、进程、存储与发布可靠性
├── quadruped_sensor_health    # IMU、编码器、接触与估计器质量诊断
├── quadruped_gait             # Walk/Trot 规划与轨迹
├── quadruped_state_estimation # 姿态、接触和本体新鲜度判定
├── quadruped_perception       # 高程图、感知质量、分类与落足点候选
├── quadruped_safety           # 命令安全仲裁与锁存停止
├── quadruped_fault_injection  # 确定性故障服务
├── quadruped_gazebo           # Gazebo、ros2_control、地形和运行时桥
├── quadruped_bringup          # 统一配置与启动
└── quadruped_tests            # 场景执行、预检和报告
```

## 构建与测试

```bash
cd examples/quadruped_robot_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
./scripts/run_0_8_0_tests.sh
```

## 启动

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch quadruped_bringup quadruped.launch.py
```

CI 或无界面运行：

```bash
ros2 launch quadruped_bringup quadruped.launch.py rviz:=false
```

Gazebo + RViz 联动地形实验室（默认）：

```bash
ros2 launch quadruped_gazebo quadruped_gazebo.launch.py gui:=true
```

仅使用 RViz、关闭 Gazebo 图形客户端：

```bash
ros2 launch quadruped_gazebo quadruped_gazebo.launch.py gui:=false
```

仅使用 Gazebo 图形客户端：

```bash
ros2 launch quadruped_gazebo quadruped_gazebo.launch.py gui:=true rviz:=false
```

CI 或完全无界面运行：

```bash
ros2 launch quadruped_gazebo quadruped_gazebo.launch.py gui:=false rviz:=false
```

可使用自定义 RViz 配置：

```bash
ros2 launch quadruped_gazebo quadruped_gazebo.launch.py \
  rviz_config:=/absolute/path/to/custom.rviz
```

Gazebo 使用“暂停生成 → 控制器加载 → 自动解冻”的离线可复现启动顺序，默认以
`STAND` 承载姿态上线。Gazebo 发布门禁验证稳定生成、四足接触、IMU、里程计、
深度传感器、关节状态、控制器激活和安全门为 `READY`；量化感知与动态地形通行结论
来自下述确定性场景回归。RViz 的 Fixed Frame 为 `world`，视角跟随
`base_footprint`；以下联动数据默认启用：

| RViz 显示 | ROS 2 数据源 |
| --- | --- |
| Gazebo 完整静态地形 | `/quadruped/gazebo/terrain_markers` |
| 机器人姿态与关节 | `/tf`、`/tf_static`、`/joint_states` |
| 前向深度点云 | `/quadruped/front_depth_camera/points` |
| 地面真值位姿 | `/quadruped/odom` |
| 行走轨迹 | `/quadruped/gazebo/path` |
| SOC 与续航状态条 | `/quadruped/energy_markers` |

地形 Marker 由当前 `world` 参数指定的 SDF 文件自动解析，位置、旋转、尺寸和颜色与
Gazebo World 共用同一来源。它用于 RViz 场景表达，不参与 Gazebo 碰撞或动力学计算。
完整的续航工况、ROS 2 命令、判定标准和故障排查见
[0.8.0 功能验证命令手册](test_cases/0.8.0功能验证命令手册.md)。
测试人员首次执行七种续航工况时，使用
[七种续航工况逐步测试操作手册](test_cases/0.8.0七种续航工况逐步测试操作手册.md)，
其中包含终端分工、逐步命令、录包与异常处理。

切换地形入口示例：

```bash
ros2 run quadruped_gazebo terrain_teleport.py --terrain slope_up
```

支持 `low_friction`、`soft_ground`、`slope_up` 和 `stairs_up`；执行后应等待接触稳定、
确认 `/quadruped/safety_state` 为 READY，再按手册顺序发送 `STAND/WALK`。

## 状态控制

```bash
ros2 service call /quadruped/control/set_state \
  quadruped_interfaces/srv/SetState \
  "{target_state: 'STAND', linear_x: 0.0, angular_z: 0.0}"

ros2 service call /quadruped/control/set_state \
  quadruped_interfaces/srv/SetState \
  "{target_state: 'TROT', linear_x: 0.3, angular_z: 0.0}"
```

运动结束后先请求 `STAND`，再请求 `IDLE`。可观察：

```bash
ros2 topic echo /quadruped/robot_state
ros2 topic echo /quadruped/estimation_state
ros2 topic echo /quadruped/safety_state
ros2 topic echo /quadruped/foot_contacts
ros2 topic echo /quadruped/odom
ros2 topic echo /quadruped/perception_state
ros2 topic echo /quadruped/elevation_map --once
ros2 topic echo /quadruped/foothold_plan --once
ros2 topic echo /quadruped/control_metrics --once
ros2 topic echo /quadruped/actuator_state --once
ros2 topic echo /quadruped/power_state --once
ros2 topic echo /quadruped/communication_state --once
ros2 topic echo /quadruped/hmi_state --once
ros2 topic echo /quadruped/reliability_state --once
ros2 topic echo /quadruped/sensor_health_state --once
```

## 传感器健康与估计器韧性

```bash
ros2 topic echo /quadruped/sensor_health_state --once

ros2 service call /quadruped/faults/inject \
  quadruped_interfaces/srv/InjectFault \
  "{fault_type: 'imu_freeze', value: 0.0, duration: 2.0}"

ros2 service call /quadruped/sensor_health/reset std_srvs/srv/Trigger "{}"
ros2 service call /quadruped/safety/reset std_srvs/srv/Trigger "{}"
ros2 service call /quadruped/control/recover std_srvs/srv/Trigger "{}"
```

全部质量 Profile、故障恢复和 20 个场景命令见
[0.7.0 功能验证命令手册](test_cases/0.7.0功能验证命令手册.md)。

## 操作员指令与运行可靠性

```bash
ros2 service call /quadruped/hmi/send_command \
  quadruped_interfaces/srv/SendOperatorCommand \
  "{source: 'REMOTE', command: 'STAND', linear_x: 0.0, angular_z: 0.0}"

ros2 service call /quadruped/hmi/send_command \
  quadruped_interfaces/srv/SendOperatorCommand \
  "{source: 'REMOTE', command: 'TROT', linear_x: 0.3, angular_z: 0.1}"

ros2 topic echo /quadruped/hmi_state --once
ros2 topic echo /quadruped/reliability_state --once
```

完整的 APP 重连、接口并发、日志追溯、资源泄漏、存储写满和进程崩溃命令见
[0.6.0 功能验证命令手册](test_cases/0.6.0功能验证命令手册.md)。

## 电源与通信 Profile

启动标准动态续航环境并执行 60 秒 Walk（默认等效 20 分钟）：

```bash
ros2 launch quadruped_power endurance.launch.py profile:=standard_walk

# 新终端执行
ros2 run quadruped_power endurance_mission \
  --gait WALK --speed 0.20 --actual-seconds 60

ros2 topic echo /quadruped/energy_metrics --once
ros2 topic echo /quadruped/power_state --once
```

`profile` 可选 `standard_walk`、`flat_trot`、`standby`、`high_load_trot`、
`slope_walk`、`cold_battery` 和 `aged_battery`。人工验证前可清零本次积分：

```bash
ros2 service call /quadruped/power/reset_endurance std_srvs/srv/Trigger "{}"
```

模拟低电量并验证运动限速：

```bash
ros2 service call /quadruped/power/set_profile \
  quadruped_interfaces/srv/SetPowerProfile \
  "{soc_percent: 18.0, reference_soc_percent: 18.0, capacity_wh: 500.0, voltage_v: 48.0, current_a: 8.0, temperature_c: 30.0, load_power_w: 200.0, speed_mps: 0.5, charging: false}"

ros2 topic echo /quadruped/power_state --once
```

模拟主机命令链路超时：

```bash
ros2 service call /quadruped/communication/set_profile \
  quadruped_interfaces/srv/SetCommunicationProfile \
  "{can_load_ratio: 0.55, can_peak_load_ratio: 0.68, can_error_count_growth: 0, can_bus_off_count: 0, api_latency_ms: 45.0, packet_loss_ratio: 0.001, command_age_seconds: 0.8, remote_control_age_seconds: 0.1, sync_error_ms: 4.0, malformed_input_rejected: true}"

ros2 topic echo /quadruped/communication_state --once
ros2 topic echo /quadruped/safety_state --once
```

完整命令、恢复步骤和判定见
[0.5.0 功能验证命令手册](test_cases/0.5.0功能验证命令手册.md)。

## 控制与执行器 Profile

```bash
ros2 service call /quadruped/control/set_profile \
  quadruped_interfaces/srv/SetControlProfile \
  "{loop_period_ms: 2.0, loop_jitter_ms: 0.08, host_latency_us: 18.0, mpc_solve_time_ms: 3.0, mpc_period_ms: 5.0, mpc_feasible: true, vertical_force_error_ratio: 0.04, friction_utilization: 0.78, torque_tracking_error_ratio: 0.06, saturation_ratio: 0.04, continuous_saturation_ms: 90.0, mode_switch_torque_slew_nm_s: 120.0, policy_action: 0.7}"

ros2 service call /quadruped/actuator/set_profile \
  quadruped_interfaces/srv/SetActuatorProfile \
  "{commanded_torque_nm: 24.0, torque_calibration_error_ratio: 0.04, requested_position_rad: 0.0, load_ratio: 0.5, motor_current_a: 8.0, initial_temperature_c: 25.0, ambient_temperature_c: 25.0, elapsed_seconds: 60.0, command_latency_ms: 1.2, feedback_drop_rate: 0.00005, bus_connected: true}"
```

完整命令和判定见
[0.4.0 功能验证命令手册](test_cases/0.4.0功能验证命令手册.md)。

## 感知 Profile

```bash
ros2 service call /quadruped/perception/set_profile \
  quadruped_interfaces/srv/SetPerceptionProfile \
  "{terrain_profile: 'step', step_height_m: 0.12, obstacle_x_m: 0.55, light_lux: 500.0, reflectivity: 0.5, occlusion_ratio: 0.0, sync_error_ms: 2.0}"
```

完整 `TC-PERC-001～010` 命令和判定见
[0.3.0 功能验证命令手册](test_cases/0.3.0功能验证命令手册.md)。

## 故障注入

```bash
ros2 service call /quadruped/faults/inject \
  quadruped_interfaces/srv/InjectFault \
  "{fault_type: 'imu_roll_deg', value: 18.0, duration: 2.0}"
```

故障恢复且状态估计回到 `STABLE` 后显式复位：

```bash
ros2 service call /quadruped/safety/reset std_srvs/srv/Trigger "{}"
```

## 自动场景

```bash
ros2 run quadruped_tests scenario_runner \
  --scenario walk_forward \
  --scenario-directory scenarios \
  --output-directory results/0.8.0
```

不传 `--scenario` 时执行全部 127 个场景。

## 已知限制

- SIL 地形与感知模型是保守的可执行规格，不是 Gazebo 或实机测量结果。
- Gazebo 提供接触动力学、深度传感器与关节控制基础，不宣称形成生产级动态步态控制器。
- Gazebo 动态 STAND/Walk/Trot 的承载增益与步态稳定性尚未纳入 0.8.0 发布门禁；
  需要在后续版本按具体机型质量、惯量和执行器参数继续整定。
- 安全停止不模拟真实制动器、柔顺倒地和完整跌倒恢复。
- 0.8.0 动态能耗是教学级估算模型；没有关节力矩反馈时使用速度代理，因此不能替代
  实机功率分析仪、电池台架或标定后的电机效率图。
- 电量、续航、通信负载、时延和同步指标均为仿真/确定性 Oracle，不是实机 BMS/CAN 测量。
- 不验证电压纹波、充放电效率、电芯均衡、CAN 物理层、EMC、IP 防护或物理急停。
- HMI/可靠性结果是确定性软件 Oracle，不代表实体遥控距离、真实 APP、8 小时实跑或耐久台架。
- 传感器健康结果是确定性质量 Oracle，不代表温箱、力板、动捕、振动台或真实传感器标定数据。
- 参数文件中的门限是教学基线，接入具体机型前必须由规格书替换并评审。
- 控制性能与执行器指标是确定性测试 Oracle，不等同于真实 1 kHz 控制器、驱动器或热模型实测。
- RViz 地形是 Gazebo 静态 SDF box visual 的镜像；复杂 mesh、动态模型、光照和材质着色
  仍以 Gazebo 渲染结果为准。
- `angular_z` 当前实现为左右腿关节幅值差分，不是闭环偏航控制；楼梯和坡道入口可复现，
  但本版本不承诺生产级自主通过能力。
