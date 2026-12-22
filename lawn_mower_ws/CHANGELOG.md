# Changelog

## [0.5.0] - 2026-12-20

### Added

- 定位故障注入 Service `/mower/faults/set_localization`：支持 `none`、`drift`
  （按速率累积横向/纵向/航向漂移）和 `jump`（阶跃偏移）三种模式；仿真器真实状态
  与 `/odom` 估计位姿分离，`/mower/ground_truth` 发布真实位姿，覆盖统计和 RTK
  仍基于真实状态。
- `LocalizationFaultStatus` 状态 Topic `/mower/localization_fault_status`
  （Transient Local），重置仿真时自动清除定位故障。
- 障碍感知故障注入 Service `/mower/faults/set_perception`：支持 `none`、
  `blind_dynamic`（忽略动态障碍）、`blind_all`（所有障碍物均无法识别）和
  `phantom`（注入固定或相对机器人前方的幻影障碍物）；SIL 激光/超声波/视觉深度
  代理测距改用真实位姿并叠加感知故障，`PerceptionFaultStatus` 状态 Topic
  `/mower/perception_fault_status`。
- 障碍物接触检测 Topic `/mower/contact`：按真实位姿和动态障碍物半径检测机器人与
  障碍物接触。
- 自动场景新增 `set_localization_fault`、`set_perception_fault`（支持
  `phantom_ahead`）、`set_rtk`、`set_estop`、`set_bumper`、`set_tilted`、
  `reset_safety` 事件；场景结果新增 `contact_count`、`traveled_distance` 及
  `minimum_contact_count` / `maximum_contact_count` 判定。
- `scenarios/abnormal/` 异常场景库：定位漂移、航向漂移、定位跳变、动态障碍
  识别失效、障碍物感知完全失效、幻影障碍物、急停、碰撞开关、倾倒和 RTK 失锁。
- 场景执行前后自动清除定位/感知故障、释放安全输入并恢复 RTK、相机、激光和超声波
  数据流。

### Changed

- 版本号更新为 `0.5.0`。

## [0.4.4] - 2026-08-25

### Added

- 任务面板“自动测试场景”编排区，内置临时障碍、激光断流、超声波断流、
  相机断流、RTK失锁和近障感知双断流六类预设。
- 1至60秒可配置故障窗口、运行倒计时、自动恢复和“取消并恢复”控制。
- 独立、确定性的场景状态机，保证开始动作和恢复动作在一次场景中最多执行一次。
- 场景生命周期审计日志，串联场景开始、每条ROS 2注入命令、异步结果、完成或
  取消恢复事件。
- 场景状态机与任务面板自动测试，覆盖到期恢复、主动取消、并发拒绝、非法时长
  以及手动注入互斥。

### Changed

- 自动场景运行期间锁定场景参数和手动传感器注入按钮，防止人工操作破坏时序。
- 关闭任务面板时，如果仍有场景运行，会先发送该场景的恢复动作。

### Safety

- 场景只能调用代码内白名单中的ROS 2 Service，不解析脚本，也不执行Shell命令。
- 急停、碰撞、抬起和倾倒等锁存安全输入不纳入自动场景，继续保留人工风险确认。

## [0.4.3] - 2026-08-19

### Added

- `generic`、`orion_x7`、`orion_x7_research` 三种可选硬件产品配置。
- Orion X7 对标机身、四轮 AWD 外观、后轮转向能力声明、双浮动刀盘外观、
  双目相机坐标系和 RTK 天线模型。
- `/mower/hardware_status` 硬件能力接口及任务面板产品型号、驱动、电池、RTK、
  传感器和仿真真实性状态。
- 任务面板硬件配置下拉列表、三种配置摘要、当前配置自动选中和一键复制重启
  命令；配置变更明确采用重启生效语义。
- 左右双目图像、CameraInfo、12 cm 基线投影矩阵及兼容视觉深度扫描。
- `/mower/rtk/fix` RTK 固定解和 `/mower/sensors/set_rtk` 信号中断/恢复注入。
- 20 V、10 Ah、200 Wh 电池属性和按驱动、刀盘、待机负载计算的能量模型。

### Changed

- SIL 和 Gazebo 启动入口增加 `mower_model` 参数。
- `orion_x7` 产品模式默认不声明激光雷达和超声波硬件，近障链改用双目视觉
  深度代理；研究模式继续保留激光和四路超声波。
- X7 最大线速度限制为 0.45 m/s，任务刀盘宽度自动设置为 0.35 m。

### Known limitations

- AWD、后轮转向和前轮悬架在 0.4.3 中使用平面运动学近似；尚未建立独立轮胎、
  转向和悬架动力学控制器。
- RTK、VSLAM、IMU 与里程计的完整状态估计器、真实双目深度算法和坡地物理
  验证不属于本版本交付范围。

## [0.4.2] - 2026-08-19

### Added

- 公司 Logo 原始资产、透明 Alpha 版本，以及可供 RViz2/Gazebo 使用的 DAE
  品牌贴图模型。
- 机身顶部和左右侧纯视觉 `branding_link`，支持 `show_branding` Xacro 开关，
  不参与碰撞、惯性或传感器计算。
- 任务管理面板 Logo 品牌栏和桌面窗口图标。
- “测试注入”标签页，覆盖路径规划、电量、确定性障碍物、激光雷达、超声波、
  相机、安全输入、安全锁存和二维仿真复位。
- 面板级自动测试，覆盖标签页、危险操作门控、规划参数换算和电量快捷注入。
- 日志监控区和追加式会话日志文件，按时间记录面板操作对应的可复现 ROS 2
  CLI 指令、请求参数和异步执行结果。
- 日志自动滚动、复制全部和清空视图控制；清空视图不会删除会话文件。

### Changed

- 中文任务管理面板由深色主题调整为浅色卡片主题，并使用 Logo 蓝色作为主强调色。
- 测试注入直接调用 ROS 2 Service/Topic，所有异步结果进入统一操作日志，不开放
  任意 Shell 命令执行能力。
- 安全联锁触发按钮默认禁用，只有确认风险后才能触发；解除输入和复位始终可用。
- 任务、语音和测试注入操作统一进入指令审计链路；Action 取消明确记录为
  `ActionClient.cancel_goal_async`，不伪造不存在的 ROS 2 CLI 子命令。
- `0.4.1` 未单独发布，品牌和操作面板增量统一整理为 `0.4.2`。

## [0.4.0] - 2026-08-19

### Added

- `mower_navigation` 包、Nav2 NavFn/DWB 双阶段路径执行及生命周期启动。
- `nav2` 与 `deterministic` 双导航后端，Nav2 速度继续经过最终安全仲裁。
- 草坪静态地图、全局/局部 Costmap、激光障碍层和 footprint 膨胀。
- `DynamicObstacle`、`DynamicObstacleArray`、`NavigationStatus` 和
  `ManageObstacle` 接口。
- 命名动态障碍创建、移动、删除、重置、边界反弹及 SIL 传感器回波。
- 阻塞等待、清理代价地图、有限重规划、人工重规划与跳段控制。
- 导航/恢复/停车/阻塞/漏段指标、任务报告和场景证据。
- RViz2 动态障碍、速度方向、地图和 Nav2 Costmap 图层。
- 任务面板导航状态、重规划和跳段按钮。
- 持久障碍重规划中文语音及第 18 条离线 WAV 资源。
- 临时障碍、移动障碍和持久障碍三类 0.4.0 场景。

### Changed

- 桌面 SIL 默认使用 Nav2；确定性后端保留用于快速 CI 回归。
- 默认作业安全边距调整为 0.50 m，使 0.62 m × 0.48 m footprint
  在草坪边界内保留可规划净空。

## [0.3.1] - 2026-08-19

### Added

- `mower_voice` 离线语音包和 17 条固定普通话 WAV 资源。
- `VoiceEvent`、`VoiceStatus` 接口，以及语音事件和后端诊断 Topic。
- 任务、障碍、安全、低电和充电状态的边沿触发语音规则。
- 有界优先级队列、去重、冷却、TTL 和高优先级打断。
- WAV 与 Log 后端、运行时故障降级、静音、测试和停止服务。
- SIL/Gazebo 的 `voice`、`voice_backend` 启动参数。
- 中文任务面板的语音状态、开关、音量、测试和停止控制。
- 障碍及低电场景中的语音事件证据与发布资产格式测试。

### Fixed

- RViz2 动态 Marker 改用最新 TF 并锁定机器人坐标系，消除 Marker 与 TF
  发布节拍不同造成的 `No transform to fixed frame [map]` 错误。

## [0.3.0] - 2026-08-18

### Added

- Xacro 三维割草机模型、RobotModel 视图和完整传感器安装 TF。
- 确定性 SIL RGB 相机、二维激光雷达和前后左右四路超声波。
- `ProximityStatus`、传感器新鲜度检查、四方向最小距离融合和 `/diagnostics`。
- 近障连续减速、停车、刀盘关闭、断流失效安全和无锁存自动恢复。
- RViz2 激光、相机、超声波方向标记和任务面板近障状态。
- 可注入动态障碍物及 `obstacle_stop_and_resume` 自动化场景。
- Gazebo 11 三维草坪、禁区、充电桩、障碍物、RGB 相机和基础激光雷达模式。
- Gazebo 外部里程计与原任务、覆盖、电池和报告闭环的适配。

## [0.2.0] - 2026-08-18

### Added

- 自主割草任务 Action、轻量路径跟随、暂停、恢复和取消。
- 圆形禁入区覆盖轨迹切分及栅格 A* 安全转场。
- 等长数组配置的多圆形禁入区，以及 RViz2 多禁区展示。
- 无进展路径段的有限重试；取消和安全故障不会被重试。
- 低电返充、模拟充电和断点续作。
- 越界与充电安全联锁。
- 重复覆盖、行驶距离、刀盘时间和能耗指标。
- JSON、Markdown 任务报告及六类场景资产。
- 报告中的软件版本、UTC 起止时间和累计耗电字段。
- RViz2 任务状态、当前目标、任务路径和禁区安全范围。
- 中文割草任务管理面板，支持任务预设、创建、暂停、恢复和 Action 取消。

## [0.1.0] - 2026-08-18

### Added

- ROS 2 Humble 基础工作空间。
- 确定性二维仿真、矩形覆盖规划和安全仲裁。
- RViz2 草坪、割草机、刀盘、覆盖栅格、路径和 TF 可视化。
