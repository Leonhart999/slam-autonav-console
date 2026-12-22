# fanmao 机器人应用工作空间

`robot_ws` 是本项目的 ROS 2 业务工作空间，面向 **Ubuntu 22.04 + ROS 2 Humble**，为 fanmao 桌面客户端提供设备通信、遥控、SLAM 建图、定位导航、巡航和摄像头服务。

桌面客户端负责界面和操作交互，这里的 ROS 包负责执行机器人业务。它不是 ESP32 底盘固件，也不包含完整的 ROS 或硬件驱动安装环境；电机控制、编码器采样和底盘电压采样仍由配套固件完成。

## 目录与模块

```text
robot_ws/
├── readme.md
├── src/
│   ├── fanmao_bringup/             统一启动、运行资源和进程管理
│   ├── fanmao_device/              设备连接、遥控、电池和运行诊断
│   ├── fanmao_navigation/          地图、区域、建图、定位和导航
│   ├── fanmao_exact_goal_planner/  精确目标坐标的 Nav2 C++ 规划插件
│   ├── fanmao_camera/             摄像头共享视频源、预览和抓拍
│   ├── fanmao_inspection/         巡航调度、站点拍照和上传队列
│   ├── fishbot_interfaces/        与底盘固件共用的参数服务接口
│   └── fanmao_interfaces/         应用业务服务接口
├── build/                         colcon 编译中间文件
├── install/                       编译后可加载的 ROS 包和接口
└── log/                           构建日志
```

`src/` 是业务源码的规范位置。`build/`、`install/`、`log/` 由构建生成，不提交到 Git。
仓库根目录的 `config` 和部分旧路径保留为兼容链接或导入入口，修改业务时应优先编辑这里的源码。

## 主要功能

### 1. 设备连接与手动遥控

由 [fanmao_device](src/fanmao_device/) 提供，主要入口为 `fanmao_device/bridge.py`。

- 连接桌面客户端与 ROS，订阅底盘 `/odom` 和雷达 `/scan`，返回位置、速度、更新频率、数据新鲜度和最近回波。
- 启动或复用已有 micro-ROS Agent 和雷达服务，支持只观察现有服务的模式。
- 发现底盘、雷达和 FishBotCamera 地址，区分配置记录、发现结果和当前连接；发现 IP 不等于已收到有效传感器数据。
- 处理遥控启用、方向指令和停止请求，检查指令顺序、有效期及关键传感器状态。桌面端可据此实现按住移动、松开停车和键盘遥控。
- 提供 TCP 到伪串口的雷达数据桥接 `tcp_to_pty.py`，以及最近距离检查工具 `scan_distances.py`。

遥控规则和限速校验位于 `fanmao_navigation/policy.py`，设备桥接负责接入这些检查，不会仅凭“设备 IP 可达”放行运动。

### 2. 电池监控与运行诊断

同样由 [fanmao_device](src/fanmao_device/) 提供。

- `battery.py` 接收固件发布的 `sensor_msgs/msg/BatteryState`，处理真实电压、有效百分比、充电状态、过期数据及持续低电量提示，并缓存近期电压趋势。
- 百分比未知时仅显示电压，客户端不根据标称电压推算百分比或剩余续航；能否收到电池信息取决于底盘固件是否上报。
- `fault_store.py` 最多保留 30 条导航故障快照，包含故障前最多 30 秒的状态样本、任务信息、抽样路径/雷达点及相关日志，供桌面运行诊断页回看。
- 通过与固件共用的 `FishBotConfig` 服务提供白名单参数读写，覆盖 PID、轮距、轮径、减速比和编码器脉冲比。要求连接有效、关闭导航/建图、停用遥控且里程计确认静止。

参数管理需要匹配新版服务定义的底盘固件。PID 可即时生效，运动学参数保存后需要手动重启底盘；此工作空间不负责烧录固件。

### 3. SLAM 建图与地图文件管理

由 [fanmao_navigation](src/fanmao_navigation/) 配合 [fanmao_bringup](src/fanmao_bringup/) 提供。

- `mapping.py` 管理 Cartographer 建图会话的启动和结束，协调建图与导航之间的控制冲突。
- `map_store.py` 管理实时栅格地图快照及地图保存，输出 PGM 图像和 YAML 描述，保留分辨率、原点及方向。
- `fanmao_bringup/launch/mapping.launch.py` 启动机器人模型、里程计 TF、Cartographer 和栅格地图节点。
- 相关工具处理地图坐标、图像上下方向、阈值、非法文件名及防覆盖检查。

默认地图目录为 `~/fishbot_maps`，可用 `FANMAO_MAPS_DIR` 指定其他位置。

### 4. 区域管理、定位与导航

由 [fanmao_navigation](src/fanmao_navigation/) 提供。

| 功能           | 实现内容                                                                                                                     |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 区域管理       | `region_store.py` 管理多边形区域、名称、停车点和朝向，校验边界合法性、地图版本及保存冲突。支持作业/停车区、禁行区、限速区。  |
| 激光定位       | `navigation.py` 管理 AMCL 会话，支持静止自动定位和手动初始位置；定位结果需要人工核对并确认。`relocalize.py` 提供重定位工具。 |
| 单目标导航     | 向区域停车点或临时坐标发送 Nav2 `NavigateToPose`，返回路径、位置、耗时、距离、恢复次数及任务结果，支持取消并停车。           |
| 区域过滤       | 根据当前地图和保存的区域生成禁行/限速掩码，检查过滤节点及话题连接是否就绪。保存区域变更后需重新启动导航环境。                |
| 数据与坐标校验 | `map_geometry.py`、`geometry.py`、`scan_ready.py` 检查目标间隙、坐标变换及扫描新鲜度，避免使用未就绪的数据导航。             |
| 速度守护       | `velocity_guard.py` 管理导航速度输出和心跳检查。Nav2 速度先进入 `/fishos/cmd_vel_nav`，经守护后才输出到底盘 `/cmd_vel`。     |

建图使用 Cartographer；已有地图定位使用 AMCL；路径规划和局部避障使用 Nav2。三者的任务不同，业务层负责协调会话和控制权。

### 5. 精确目标规划插件

[fanmao_exact_goal_planner](src/fanmao_exact_goal_planner/) 是基于 NavFn 的 C++ Nav2 全局规划插件。

它统一地图栅格坐标转换，并在路径终点保留请求的精确目标位置，减少目标落在栅格内时产生的坐标偏移。插件注册名为 `fanmao_navigation/ExactGoalNavfnPlanner`，随工作空间编译，可由 Nav2 配置加载。

该插件改善目标坐标传递，不代表实车绝对停车精度保证；实车结果仍受定位、里程计和底盘控制影响。

### 6. 摄像头预览与新帧抓拍

由 [fanmao_camera](src/fanmao_camera/) 提供。

- `hub.py` 管理 FishBotCamera 的 MJPEG 上游视频连接，让桌面预览和巡检拍照共享同一数据源。
- `server.py`、`client.py` 通过本机 Unix socket 为 Electron 预览和后台抓拍提供接口。
- 抓拍要求获取请求之后的新 JPEG，拒绝超时、过大或无法解码的图像，不直接使用桌面最后一帧作为巡检照片。
- `node.py` 提供 ROS 抓拍服务 `/fanmao/camera/capture`，并在预览或抓拍使用视频源期间发布 `/fanmao/camera/image/compressed`。

仅订阅图像话题不会主动打开摄像头。抓拍服务本身不控制小车，也不确认停稳；巡检调用方负责满足停车条件。

### 7. 多点巡航与到点拍照

由 [fanmao_inspection](src/fanmao_inspection/) 与导航模块共同执行。

- `route.py` 调度停车点顺序、循环、停留、暂停、继续及站点结果；每段行驶仍通过 Nav2 单目标动作执行。
- 导航与巡航共用一个执行器和任务状态，避免两套任务同时下发目标。
- 站点可选择到点拍照。到达并完成停留后，检查速度输出锁定、无活动目标及新鲜里程计连续 0.5 秒低速，再请求新图像。
- 拍照失败时停止在待处理站点，允许重试、跳过或结束；定位、传感器或停车确认异常不能通过跳过绕过。
- `photos.py` 组织后台抓拍与本地保存，同一任务、轮次和站点复用已保存照片，避免重复处理。

这是一套停车巡检流程，不是定时调度、无人值守导航、自动回充或跨重启续跑系统。

### 8. 照片存储与上传队列

由 `fanmao_inspection/upload.py` 提供。

- 照片和 SQLite 队列默认保存在 `~/.local/share/fanmao/inspection`，记录任务、站点、轮次、地图版本及抓拍信息。
- 未配置上传端点时只保存在本地，不访问外部上传服务。
- 配置后通过 HTTPS POST JSON 上传照片和元数据，带照片摘要及幂等标识；服务端需要配合处理重复请求。
- 上传在本地落盘后后台执行，不阻塞下一段导航。失败指数退避，最多尝试 8 次，并提供队列查询及失败项重试入口。
- 队列随业务后端运行，关闭客户端后不继续上传；下次启动并提供配置后可继续处理。照片目前不自动清理。

配置模板和服务端协议见 [上传配置模板](../deploy/upload.example.json) 与 [工作空间构建与迁移](../docs/development/工作空间构建与迁移.md)。

### 9. 导航过程可视化

`fanmao_navigation/visualization.py` 维护每个任务的有界定位轨迹、路径更新计数和过程事件；`navigation.py` 接收 RPP 局部预测并在原始时间戳转换到地图坐标。桌面端展示实际/规划/预测轨迹及运行状态，支持独立图层开关。旧任务、错误地图或过期局部数据不会混入当前轨迹。轨迹仅保留在当前会话内，详细采样规则见 [桌面客户端说明](../desktop_app/README.md#导航过程可视化)。

### 10. 离线诊断包与巡检报告

`fanmao_inspection/export_bundle.py` 通过 `tools/run-export-bundle.sh` 提供离线 ZIP 导出，不启动 ROS、摄像头、上传队列或小车运动。

- 诊断包保存客户端观测状态、系统/应用版本、日志和已保存故障快照；对常见凭据进行脱敏。
- 巡检报告读取已结束任务的站点结果，并从本地 SQLite 按任务、轮次和站点匹配照片，提供可打印 HTML、JSON 和 CSV。
- 缺失照片及损坏故障文件明确提示，历史记录保持只读；输出通过临时文件原子替换。
- 桌面端只传递任务标识；保存路径由 Electron 原生对话框确定。使用入口和数据范围见 [桌面客户端说明](../desktop_app/README.md#诊断包导出与巡检报告)。

## 统一启动与接口关系

`fanmao_bringup` 提供启动文件、导航参数、行为树、RViz 配置、运行资源路径解析和遗留进程回收。
其 `supervisor.py` 是桌面端统一托管入口：先启动摄像头节点并检查就绪，再启动设备桥接节点。只有桥接节点通过标准输出写 JSON-lines 协议，其他日志走标准错误。

```text
Electron 桌面客户端
        │ JSON-lines 操作与状态 / 本机视频预览
        ▼
fanmao_bringup 监督进程
        ├── fanmao_camera：共享视频源与抓拍
        └── fanmao_device：设备与桌面协议桥接
                ├── fanmao_navigation：建图、定位与导航
                └── fanmao_inspection：巡航、站点动作与照片队列
                        │
                        ▼
              ROS 2 / Agent / 硬件驱动 / 底盘固件
```

| 接口包               | 当前服务            | 用途                                                                           |
| -------------------- | ------------------- | ------------------------------------------------------------------------------ |
| `fishbot_interfaces` | `FishBotConfig.srv` | 底盘参数显式读写，返回成功状态、实际值、提示和是否需要重启；定义须与固件一致。 |
| `fanmao_interfaces`  | `CapturePhoto.srv`  | 传入摄像头 IP、任务和站点标识，返回抓拍结果与本地文件路径。                    |

退出时监督进程先结束桥接业务，再关闭摄像头。桌面断开、标准输入关闭或进程退出会触发任务结束和速度锁定；客户端重启后不会自动恢复未完成任务。

## 构建与使用入口

在 **fishos 仓库根目录**执行：

```bash
python3 tools/check-interfaces.py
bash tools/build-robot.sh
```

构建脚本加载 ROS 2 Humble，按依赖顺序编译包和接口，生成 `robot_ws/install/`；构建本身不会启动设备或移动小车。
完成后由桌面客户端启动业务后端，其统一脚本为 [tools/run-backend.sh](../tools/run-backend.sh)。

仅需要生成 ROS 服务接口时，使用 `bash tools/build-interfaces.sh`。安装目录默认为 `~/.local/share/fanmao/ros-interfaces/install`，缓存与日志在 `~/.cache/fanmao/ros-interfaces`；支持 XDG 目录及 `FANMAO_INTERFACE_INSTALL`、`FANMAO_INTERFACE_CACHE` 覆盖。旧 `desktop_app/ros/build-interfaces.sh` 保留兼容转发。两种构建入口都会检查接口哈希、实际加载来源、字段和序列化；运行时优先使用显式接口目录，其次当前完整工作空间，最后用户目录，见[构建与迁移说明](../docs/development/工作空间构建与迁移.md#仅构建-ros-接口)。

后端使用 stdin/stdout 控制协议，应由客户端或其他受控程序托管，不适合忽略标准输入直接当作后台常驻服务。
也可在正确加载依赖和业务 overlay 后使用 `ros2 run fanmao_bringup backend --workspace ~/fishbot_ws`，具体加载顺序见迁移文档。

开发验证入口为 `bash tools/check-migration.sh`，真实 Nav2 模拟集成入口为 `bash tools/test-navigation.sh`。这些脚本使用隔离 localhost ROS 测试域；新增硬件测试不应直接使用实车运行域。

`desktop_app/backend` 已退出；后续 Python 业务代码只维护在 `src/`。包内单测位于 `src/<包>/test/`，运行 `bash tools/test-python.sh`；跨模块/进程测试位于仓库根 `tests/integration/`，常规回归运行 `bash tools/test-runtime.sh`。Electron 使用统一后端入口，离线区域编辑使用 `tools/run-region-store.sh`，不要求 ROS 节点在线。

## 外部依赖与配置位置

当前工作空间仍复用已有的 micro-ROS Agent、雷达驱动、机器人模型和 Cartographer 环境。通常对应 `~/fishbot_ws`、`~/fishbot_lidar_ws`、`~/fishbot_nav` 等目录，锁定的上游信息见 [dependencies/README.md](../dependencies/README.md)。

| 配置/数据                          | 位置或设置方式                                                                              |
| ---------------------------------- | ------------------------------------------------------------------------------------------- |
| 导航参数、行为树、雷达与 RViz 配置 | `src/fanmao_bringup/config/`                                                                |
| 底盘连接配置                       | 默认 `~/fishbot_ws/bin/config.sh`，通过 `FISHBOT_DESKTOP_WS` 指定工作区                     |
| 地图及区域                         | 默认 `~/fishbot_maps`，通过 `FANMAO_MAPS_DIR` 覆盖                                          |
| 导航历史                           | 默认 `~/.local/share/fanmao/navigation-<ROS_DOMAIN_ID>.json`，可用 `FANMAO_TASKS_FILE` 覆盖 |
| 故障快照                           | 默认 `~/.local/share/fanmao/incidents.json`，可用 `FANMAO_INCIDENTS_FILE` 覆盖              |
| 巡检照片与队列                     | 默认 `~/.local/share/fanmao/inspection`，通过 `FANMAO_DATA_DIR` 指定数据根目录              |
| 上传配置                           | `FANMAO_UPLOAD_CONFIG` 指向本机 JSON 文件；令牌由环境变量提供                               |

更多说明：

- [代码组织与运行边界](../docs/architecture/代码组织与运行边界.md)
- [工作空间构建与迁移](../docs/development/工作空间构建与迁移.md)
- [桌面客户端功能与使用](../desktop_app/README.md)
- [SLAM 建图、定位与区域导航操作手册](../docs/FishBot-建图定位与区域导航操作手册.md)

### 只读运行监视

`fanmao_device.monitor` 在独立 Python ROS 进程中查询 Node / Topic / Service / Action 图谱，按需订阅一个 Topic，输出有大小限制的消息摘要、接收频率及真实端点 QoS。通过 `tools/run-monitor.sh` 启动；不启动设备或导航，不发送控制指令。JSON-lines 请求仅支持 `snapshot`，页面离开释放进程，12 秒无请求自动退出。详见 `desktop_app/README.md` 的「ROS 运行监视」章节。
