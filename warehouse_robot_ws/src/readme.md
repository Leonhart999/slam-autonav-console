当前 `src` 下共有 13 个 ROS 2 软件包，版本均为 `0.5.0`。可以按以下层次理解：

```text
接口定义
  └─ warehouse_robot_interfaces

启动与配置
  └─ warehouse_robot_bringup

运行环境
  ├─ warehouse_robot_simulation
  ├─ warehouse_robot_hardware
  ├─ warehouse_robot_localization
  ├─ warehouse_robot_fault_injection
  └─ warehouse_robot_transport_faults

机器人核心业务
  ├─ warehouse_robot_safety
  └─ warehouse_robot_mission

监控与交互
  ├─ warehouse_robot_metrics
  ├─ warehouse_robot_diagnostics
  └─ warehouse_robot_visualization

自动化测试
  └─ warehouse_robot_tests
```

## 各软件包功能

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

### 1. warehouse_robot_interfaces

目录：[warehouse_robot_interfaces](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_interfaces)

它是系统的公共接口层，本身不启动 ROS 节点。

主要定义：

- Action
  - `ExecuteMission`：执行取货、投递、返充任务
  - `RunScenario`：执行自动化测试场景
- Message
  - 任务状态、恢复状态
  - 安全状态、硬件状态、定位状态
  - 故障和通信故障状态
  - 任务指标、系统指标
  - 配置快照和实训状态
- Service
  - 故障应用和清除
  - 任务暂停、恢复、取消
  - 安全与硬件复位
  - 场景切换
  - 报告导出和配置快照
  - 实训控制

其他软件包通过这个包保持接口一致。

### 2. warehouse_robot_bringup

目录：[warehouse_robot_bringup](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_bringup)

负责把其他软件包组装成一个完整系统。

主要内容：

- `config/mvp.yaml`：基础仿真、安全和任务参数
- `config/nav2.yaml`：Nav2 规划器、控制器和代价地图参数
- `maps/warehouse_v2`：版本化仓库地图和元数据
- `warehouse_mvp.launch.py`：基础无界面模式
- `warehouse_visual.launch.py`：基础控制加可视化
- `warehouse_nav2.launch.py`：Nav2 自动规划和动态避障
- `warehouse_robot.launch.py`：0.4 统一启动入口
- `lifecycle_orchestrator.py`：自定义节点启动状态协调

统一启动入口支持：

```text
mode=sil
mode=gazebo
mode=hardware
```

当前实际可运行的是 `sil`，Gazebo 和实机模式已经定义 profile，但适配器尚未完成。

### 3. warehouse_robot_simulation

目录：[warehouse_robot_simulation](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_simulation)

主要节点：

```text
simulation_node
```

负责确定性软件在环仿真：

- 差速机器人前进、后退、旋转和转弯
- 发布 `/odom`
- 发布 `/imu/data`
- 发布 `/scan`
- 发布 `/battery_state`
- 发布急停和碰撞条状态
- 模拟动态障碍物
- 模拟行人、叉车等仓库角色
- 将静态地图障碍投影到激光雷达
- 统计碰撞次数
- 支持场景切换和仿真复位

其中：

- `geometry.py`：激光射线、圆形障碍和栅格地图计算
- `scenario.py`：仓库场景和动态角色运动模型
- `simulation_node.py`：ROS 2 仿真节点

### 4. warehouse_robot_hardware

目录：[warehouse_robot_hardware](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_hardware)

主要节点和工具：

```text
hardware_status_node
validate_hardware_profile
```

负责定义并检查不同运行环境：

- `sil.yaml`：软件在环模式
- `gazebo.yaml`：Gazebo 模式
- `hardware_reference.yaml`：实机参考模式
- 校验 profile 文件结构
- 检查该运行模式当前是否可用
- 检查 `/scan`、`/odom`、电池、急停和碰撞条是否持续更新
- 发布 `/warehouse/hardware_status`
- 向 `/diagnostics` 发布硬件健康状态
- 提供硬件健康历史复位服务

这个包相当于仿真和未来实机之间的适配边界。

### 5. warehouse_robot_localization

目录：[warehouse_robot_localization](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_localization)

主要节点：

```text
localization_monitor
```

负责定位健康监控：

- 订阅 AMCL 位姿
- 检查位姿时间是否过期或来自未来
- 检查位置和航向协方差
- 区分未初始化、初始化中、已定位和定位不可信状态
- 自动发布初始位姿
- 在 AMCL 尚未确认时定时重发初始位姿
- 记录地图 ID 和地图校验和
- 发布 `/warehouse/localization_status`
- 发布定位诊断信息
- 提供定位状态复位能力

它不负责路径规划，主要回答“机器人现在是否具备可信定位”。

### 6. warehouse_robot_fault_injection

目录：[warehouse_robot_fault_injection](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_fault_injection)

主要节点：

```text
fault_injector_node
```

支持五类业务或传感器故障：

- `battery_low`：强制低电量
- `front_obstacle`：机器人正前方出现障碍
- `imu_drift`：IMU 角速度漂移
- `odom_jump`：里程计位置跳变
- `scan_dropout`：激光雷达停止发布

功能包括：

- 通过 Service 应用或清除故障
- 支持固定持续时间
- 支持保持到人工清除
- 同时只保留一个活动故障
- 使用 transient local QoS 发布当前故障状态

### 7. warehouse_robot_transport_faults

目录：[warehouse_robot_transport_faults](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_transport_faults)

主要节点和工具：

```text
transport_fault_node
transport_fault_control
```

它与普通故障注入不同，专门模拟 ROS 消息传输异常。

支持：

- 固定延迟
- 随机抖动
- 概率丢包
- 连续丢包
- 重复消息
- 消息乱序
- 消息冻结
- 未来时间戳
- 过去时间戳
- NaN 等非法值

它从原始 Topic 接收数据，处理后再发布到标准 Topic：

```text
/warehouse/raw/scan → 故障代理 → /scan
/warehouse/raw/odom → 故障代理 → /odom
```

同时记录接收数、转发数、丢弃数和重复数，便于测试审计。

### 8. warehouse_robot_safety

目录：[warehouse_robot_safety](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_safety)

主要节点：

```text
safety_node
```

它位于导航速度和底盘之间：

```text
/cmd_vel_nav
      ↓
safety_supervisor
      ↓
/cmd_vel
```

主要功能：

- 最大线速度和角速度限幅
- 导航命令超时自动停车
- 急停触发停车并锁存
- 碰撞条触发停车并锁存
- 检查雷达、里程计、电池和定位数据是否过期
- 拒绝未来时间戳
- 拒绝 NaN、空雷达和非法电量
- 外部输入异常时安全停车
- 输入恢复并人工复位后恢复运行
- 发布 `/warehouse/safety_status`
- 发布 `/diagnostics`
- 提供 `/safety/reset`

这个包拥有底盘速度的最终决定权。

### 9. warehouse_robot_mission

目录：[warehouse_robot_mission](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_mission)

包含两个任务节点：

```text
mission_node
nav2_mission_node
```

`mission_node`：

- 使用简单路径点控制器
- 不依赖 Nav2
- 适合基础教学和组件测试

`nav2_mission_node`：

- 将取货点、投递点和充电点转换为 Nav2 目标
- 按顺序执行：
  `GO_PICKUP → GO_DROPOFF → RETURN_CHARGER`
- 检查地图、定位、硬件和电量是否就绪
- 检查目标是否越界、被占据或净空不足
- 支持单任务并发保护
- 支持暂停、恢复和取消
- 支持阶段失败重试
- 无有效进展时触发恢复
- 恢复时可清除局部和全局代价地图
- 普通低电量返充
- 严重低电量中止
- 发布任务和恢复状态

内部逻辑文件包括：

- `controller.py`：基础路径点控制器
- `map_validation.py`：目标点地图合法性
- `mission_control.py`：暂停、恢复、取消和任务 ID
- `progress_monitor.py`：导航无进展检测

### 10. warehouse_robot_metrics

目录：[warehouse_robot_metrics](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_metrics)

主要节点和命令：

```text
metrics_node
training_node
training_control
```

`metrics_node` 负责：

- 统计任务持续时间
- 统计行驶距离
- 统计安全事件
- 统计阶段重试次数
- 记录任务终态
- 记录地图和配置版本
- 发布 `/warehouse/mission_metrics`
- 导出测试报告

`training_node` 负责课程实训：

- 加载实验定义和评分规则
- 开始、推进、重置实验
- 检查学生提交的测试证据
- 判断实验是否通过
- 发布实训状态

### 11. warehouse_robot_diagnostics

目录：[warehouse_robot_diagnostics](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_diagnostics)

主要节点和命令：

```text
diagnostics_node
capture_configuration
```

主要功能：

- 采集软件版本
- 采集运行模式和硬件 profile
- 采集地图 ID 和地图校验和
- 计算配置文件校验和
- 对敏感字段进行脱敏
- 生成配置快照
- 将快照写入证据目录
- 发布 `/warehouse/configuration_snapshot`
- 发布 CPU 时间、内存等系统指标
- 提供手动配置快照 Service

这个包主要解决测试结果的可追溯问题：明确测试用了哪份代码、地图和参数。

### 12. warehouse_robot_visualization

目录：[warehouse_robot_visualization](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_visualization)

主要程序：

```text
warehouse_visualizer
operator_panel
```

`warehouse_visualizer` 负责 RViz 数据：

- 仓库地图
- 货架和站点 Marker
- 机器人模型和朝向
- 实际运动轨迹
- 动态角色和故障障碍物
- 任务、电量、安全和故障状态文本
- TF 数据

`operator_panel` 是中文 Qt 操作台，支持：

- 编辑取货、投递和充电点
- 下发搬运任务
- 暂停、恢复和取消任务
- 触发急停和碰撞条
- 安全复位
- 场景切换
- 普通故障和通信故障注入
- 重新初始化定位
- 捕获配置快照
- 控制实训实验
- 查看任务、硬件、定位、安全和指标状态

### 13. warehouse_robot_tests

目录：[warehouse_robot_tests](/Users/zyzhao/work/robotic/examples/warehouse_robot_ws/src/warehouse_robot_tests)

这是专门的测试自动化包，不是机器人运行核心逻辑。

主要功能：

- 读取并校验场景 YAML
- 重置仿真和定位
- 切换仓库场景
- 应用故障
- 下发搬运任务
- 监控任务终态、碰撞数和安全锁存
- 批量执行发布场景
- 生成 JSON、JUnit XML 和 Markdown 测试证据
- 提供完整栈 `launch_testing`
- 支持单场景和场景套件执行

主要命令：

```text
scenario_runner
run_scenario
run_scenario_suite
```

## 关键调用关系

```text
simulation / real hardware
        ↓
transport_faults
        ↓
localization + hardware health
        ↓
mission + Nav2
        ↓
safety_supervisor
        ↓
底盘 / 仿真运动

metrics + diagnostics
        └── 旁路采集运行指标和证据

visualization
        └── 操作和展示整个系统

warehouse_robot_tests
        └── 自动驱动上述系统完成测试
```

其中最核心的三个包是：

- `warehouse_robot_mission`：决定机器人去哪里、任务怎么执行
- `warehouse_robot_safety`：决定速度命令是否允许到达底盘
- `warehouse_robot_simulation`：在当前 SIL 环境中模拟机器人和传感器行为
