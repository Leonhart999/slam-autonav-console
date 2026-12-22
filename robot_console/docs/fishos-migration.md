# 实车控制迁移：fishos-main desktop_app → slam-autonav-console

本文记录把 `fishos-main/desktop_app` 的界面能力移植到 `slam-autonav-console` 的设计与实现。
最终形态：**界面整套框架仍是 slam-autonav-console（Vue 3 + Element Plus + FastAPI + WebSocket），
控制小车的逻辑全部复用 fishos-main**（`robot_ws` 的 `fanmao_*` 包与 `tools/*.sh`）。

## 1. 两套程序原来的结构

| | fishos-main | slam-autonav-console |
|---|---|---|
| 界面端 | Electron 主进程 + React/TS 渲染进程（`desktop_app/src`） | FastAPI 后端 + Vue 3/Element Plus 网页（`robot_console/web`） |
| 通信 | Electron IPC：`preload` 暴露 `window.desktop.*` | REST `/api/*` + WebSocket `/ws` |
| 小车控制 | 主进程 `RobotService` 启动 `tools/run-backend.sh` → `fanmao_bringup.supervisor` → `fanmao_device.bridge`；stdin/stdout JSON-lines（`state` / `map` / `reply` + method 请求） | 原来只有仿真 / 回放 / 离线评估，没有实车控制 |
| 离线工具 | `tools/run-region-store.sh`、`run-monitor.sh`、`run-map-backup.sh`、`check-desktop-environment.py` 等（Python，JSON 标准输入输出） | — |
| 看门狗 | 桥接进程 300 ms 心跳；`RobotService` 15 s（启动）/ 1.5 s（就绪）状态超时；`TeleopPolicy` 0.3 s 指令超时 | — |

fishos 的 `desktop_app/backend` 已退出，生产业务代码只在 `robot_ws/src/fanmao_*`；因此这次移植没有复制
任何控制逻辑，而是在控制台后端增加一层**协议/进程适配**，直接启动并驱动 fishos 原有的桥接进程和工具。

## 2. 目标架构

```
浏览器（slam-autonav-console 的 Vue 3 界面）
  │  /api/robot/*（REST）      /ws 的 robot、robot_map 流
  ▼
robot_console（FastAPI）
  ├─ robot_routes.py     /api/robot/* 白名单路由、错误转换
  ├─ fishos.py           适配层（本机子进程 + JSON-lines 协议）
  │    ├─ FishosBridge        启动 tools/run-backend.sh；转发 connect/arm/drive/建图/导航/底盘参数/故障
  │    ├─ FishosMonitor       启动 tools/run-monitor.sh（只读 ROS 图 + 单话题样本）
  │    ├─ FishosEnvironment   tools/check-desktop-environment.py + 启动 fishos 的安装终端脚本
  │    └─ 区域 / 备份          tools/run-region-store.sh、tools/run-map-backup.sh
  └─ server.py           把设备状态并入 WebSocket：type=robot / type=robot_map
  ▼
fishos-main 原有逻辑（未修改）
  tools/run-backend.sh → fanmao_bringup.supervisor → fanmao_camera.node + fanmao_device.bridge
  fanmao_navigation（建图/定位/导航/区域校验/速度守护）、fanmao_inspection（拍照）等
```

关键点：

- **控制协议原样复用**：`FishosBridge` 与 Electron `RobotService` 对齐：
  - 每 300 ms 检查一次状态时间戳；就绪后超过 1.5 s（启动中 15 s）没有 `state` 就视为无响应，
    发送 `stop` + `navigation.cancel` 并进入错误状态（锁死输出）。
  - 就绪时每 300 ms 发送 `navigation.heartbeat`（fishos 导航以 600 ms 心跳判断客户端在线）。
  - `drive` 在服务端做与 `RobotService` 相同的严格校验（32 位会话、递增序号、有限数值、
    `|v| ≤ 0.1`、`|w| ≤ 0.4`、`sentAt` 与服务器时间相差 ≤ 300 ms）；任何不合法都立即 `stop`。
  - `mapping.save` 60 s 超时、底盘参数 7 s 超时且超时不自动停车、故障快照 5 s 超时，均与桌面端一致。
  - 桥接进程退出 / 启动失败时合成与 `RobotService.fail` 一致的失败状态，网页立即锁定遥控。
- **状态推送**：网页订阅 `/ws` 的 `robot` 流后，每 0.2 s（`STREAM_PERIOD`）收到一条
  `{"type":"robot", state, process, error, started, available, stderr}`；地图帧变化或重新订阅时
  收到 `{"type":"robot_map", map}`（`map` 为 `fanmao_navigation` 生成的 PNG data URL + 原点/分辨率）。
- **进程生命周期**：设备桥接进程不在 `create_app` 时启动，而是在网页首次进入实车页面时
  `POST /api/robot/bridge/start`（或 `ensure()` 自动触发），测试和其它页面不会拉起 ROS 子进程；
  控制台退出/重启时 `main.py` 调用 `FishosControl.shutdown()`，发送 `shutdown` 让桥接正常停车、
  取消导航并回收摄像头节点。
- **全局急停**：控制台底部状态栏的 `急停` / `中断` 现在会先调用 `bridge.halt()`（`stop` +
  `navigation.cancel`），再执行原有的仿真/任务停止，避免仪表盘的急停只停仿真不停实车。
- **前视摄像头**：`FishosCamera` 按 Electron `camera-service` / `camera-worker` 的方式连接
  `fanmao_camera.node` 的本地 Unix socket（`FANMAO_CAMERA_SOCKET` 由适配层固定为控制台自己的
  socket 并传给桥接进程）。它切分 MJPEG 中的 JPEG 帧、统计 FPS、按 5 s 首帧 / 2 s 断帧超时，
  并通过 `GET /api/robot/camera/stream` 把最新帧以 `multipart/x-mixed-replace` 提供给
  `CameraPreview.vue`；`start/stop/state` 状态随 `/ws` 的 `robot` 流推送。离开页面时自动释放
  摄像头预览使用权。
- **/cmd_vel 发布者懒创建**：原控制台的 `ConsoleNode`（急停零速）与 `Teleop` 在启动时就注册
  `/cmd_vel` 发布者，会被 fishos 桥接识别为「其他程序正在控制底盘」并锁定实车遥控/导航。
  现已改为只在真正发速度时创建发布者，并在停止片刻后销毁，平时不占用 `/cmd_vel`。
- **侧栏序号与分组**：顶部为无编号的「工作台」；01–05 归入「仿真控制」分组（分割线左侧标题，与实车控制一致）；
  实车控制 6 个页面接在编号流程页之后显示为 `06`–`11`（插件页面顺延）。
- **地址发现稳定性**：
  * `FishosBridge` 把发现过的 `cameraIp` / `lidarIp` 保存到 `~/.local/share/fanmao/console-devices.json`
    （权限 0600），下次启动桥接时通过 `FISHBOT_CAMERA_IP` / `FISHBOT_LIDAR_IP` 作为初始配置传入，
    并在状态快照里用 `cameraIpSource/lidarIpSource = cached` 补齐，重启/断开后不再显示「未发现」；
  * 桥接就绪且没有摄像头地址时自动执行后台局域网扫描：对 `/proc/net/arp` 已知主机 + 本机/机器人所在
    `/24` 网段的 600 个候选地址并发检测 FishBotCamera 的 HTTP `/status`（45 s 级别，通常 2–3 s 完成），
    成功即缓存；「重新发现 IP」会同时触发 fishos 原有 UDP/Agent 发现与该扫描，互为兜底；
  * 雷达 IP 在连接并建立 8889 端口连接后由桥接识别并写入缓存，之后即使断开/重启也会显示上次发现的地址。
  * 底盘地址同样缓存（`robotIp`）：连接时 fishos 桥接会停止 UDP 发现并退回 workspace 里可能过期的
    `FISHBOT_ROBOT_IP`（本机环境中该配置恰好等于电脑自身 IP，导致「电脑 IP」消失）。适配层会记住
    发现/会话得到的小车地址，必要时替换错误的目标地址，并用路由表/套接字重新计算本机应通告给底盘的
    IP（`localIp`），连接后仍显示小车 IP 与电脑 IP；并补齐 `lidarIpSource=connection`（当前连接）等来源翻译。
  * **常驻 micro-ROS Agent**：点击「连接设备」时先由适配层启动 `~/fishbot_ws/bin/start-agent.sh` 并保持
    运行（端口 8888 已有外部 Agent 时直接复用），fishos 桥接检测到端口已占用会以 `agent=external` 复用。
    断开连接只停雷达，不关闭 Agent，因此底盘的 micro-ROS 会话在多次连接/断开之间保持，不会每次重连都
    重启 Agent 导致里程计缺失；Agent 输出里的 `session established ... address: IP` 也会被解析为底盘 IP。
    如果底盘此前会话已异常，页面会提示按一次小车 RST 键重新建立会话；恢复后控制台运行期间一直保持。

## 3. 配置

`config/console.yaml` 新增 `fishos:` 段（可用 `~/.config/robot_console/console.yaml` 覆盖）：

```yaml
fishos:
  enabled: true
  root: ''                        # 留空 = 工程内 fishos/（源码 ../fishos、安装包 resources/runtime/fishos），否则 ~/fishos
  workspace: ~/fishbot_ws         # 底盘 Agent 工作空间（其下有 bin/env.sh）
  maps_dir: ~/fishbot_maps        # 实车地图目录（保存地图、区域管理、导航任务共用）
  data_dir: ~/.local/share/fanmao # fishos 客户端数据目录（环境安装任务记录）
  launcher: tools/run-backend.sh
  request_timeout: 15
```

环境变量 `FISHOS_ROOT`、`FISHBOT_DESKTOP_WS`、`FANMAO_MAPS_DIR`、`FANMAO_DATA_DIR` 优先于配置。
`fishos.root` 指向的 fishos-main 需要具备其官方安装条件（`tools/runtime-env.sh` 可加载 ROS 2 Humble、
`fishbot_interfaces` / `fanmao_interfaces` 已构建、`~/fishbot_ws/bin/env.sh` 存在）；不满足时
网页会在顶部列出缺少项。

前端需要用 `npm run build` 重新生成 `web/dist`（或开发时 `npm run dev` 代理到 8000 端口）。

## 4. 前端页面（控制台框架内的新增分组「实车控制」）

| 控制台路由 | 页面 | fishos desktop 原型 | 已实现 | 说明 |
|---|---|---|---|---|
| `/workbench` | 工作台 | `App.tsx` overview 工作台 | 顶部设备状态与建议下一步、4 张状态摘要卡（设备通信/传感器/地图会话/导航任务）、工作空间分组入口（实车控制 6 项 + 仿真控制 6 项）、最近运行日志 | 位于 01 建图之上，侧栏顶部不占编号；预览模式隐藏 |
| `/robot/control` | 设备与遥控 | `DeviceControl.tsx` + `CameraPreview.tsx` + `LidarPreview.tsx` | 连接/断开/发现 IP、服务状态与连接详情（默认展开显示小车/电脑/雷达/摄像头 IP）、里程计/雷达/电池/位姿/指令、环境观察（分屏/视频/雷达：前视摄像头 MJPEG 预览 + 头部识别开关/识别设置/放大还原操作区 + 开始/停止/重连/FPS/中断提示；实时雷达点图，两张画面等宽等高对齐）、原界面四栏排版的手动遥控（方向键盘/启用遥控/速度调节/速度与实时反馈）、日志；顶部设备连接与实时状态两张卡片等宽等高对齐 | 物体识别后端未接入（图标与设置面板已复刻，设置仅存本机，见第 7 节） |
| `/robot/mapping` | 实车建图 | `MappingPage.tsx` + `MappingTeleop.tsx` | 开始/结束建图、丢弃未保存确认、实时地图+位姿、建图遥控、保存地图、打开地图目录、最后保存记录、日志 | 与 fishos `Mapping`（Cartographer 会话）逐项对应 |
| `/robot/regions` | 区域管理 | `RegionsPage.tsx` + `MapCanvas.tsx` | 地图下拉与路径打开、多边形绘制/顶点拖动/数值编辑、作业区/禁行区/限速区、停车点拖拽设置与数值编辑、删除确认、未保存离开保护、问题提示、保存 | 离线，不需要连接小车；读写走 `region_store`，校验在 fishos 侧 |
| `/robot/tasks` | 任务中心（即时任务） | `TasksPage.tsx` + `route-model.ts` + `RoutePlanner.tsx` | 选地图、自动/手动定位（地图拖拽设初始位姿）、确认定位、区域停车点/临时目标、单点与多点巡航（停留/朝向/重复/超时）、执行中暂停/继续/重试/跳过/取消、地图叠加（激光/全局路径/轨迹/局部路径/站点）、执行记录 | 巡检计划、录制与拍照未移植（见第 7 节） |
| `/robot/monitor` | 运行监视 | `RuntimeMonitorPage.tsx` | 节点/话题/服务/动作目录、搜索、800 ms 轮询、话题样本频率/计数/JSON 摘要、端点与关联、暂停显示 | 只读；不包含 fishos 的速率折线图、设备行与导出快照 |
| `/robot/diagnostics` | 运行诊断 | `DiagnosticsPage.tsx` + `ChassisParameters` + `MapBackup` | 设备健康、故障快照列表与详情、底盘参数白名单读写（二次确认）、运行环境检查/安装（fishos 脚本）/日志、地图与路线备份导出/预览/恢复 | 标定页、巡检报告/诊断包导出未移植 |

公共实现：

- `web/src/robot/store.ts`：Pinia 仓库 `useRobotStore`，订阅 `/ws` 的 `robot` / `robot_map`，进入实车
  页面时 `ensure()` 自动启动设备服务并同步初始状态。
- `web/src/robot/useTeleop.ts`：`useTeleop` 移植（10 Hz 发送、100 ms 周期、窗口失焦/隐藏/页面切换
  立即停止、空格/Esc 停车、会话失效自动清理）。
- `web/src/robot/RobotMapCanvas.vue`：移植 `MapCanvas.tsx` 的画布（世界坐标 +Y 向上、网格、地图贴图、
  区域多边形/顶点/停车点、导航叠加层、巡航站点标记、比例尺、缩放/平移/适应/居中小车）。
- `web/src/robot/messages.ts`：各实车页面的中英文本地化（`useI18n({ useScope: 'local' })`）。
- `router.ts` / `App.vue`：新增 `group: 'robot'` 的侧栏分组（不占用编号流程页；只读预览模式下隐藏）。

## 5. `/api/robot/*` 接口一览

| 方法与路径 | 请求 | 对应 fishos 能力 |
|---|---|---|
| `GET /api/robot/state` | — | 状态快照 `{state, map, process, error, started, available, stderr}` |
| `POST /api/robot/bridge/start` / `stop` | — | 启动 / 正常停止 `tools/run-backend.sh` |
| `POST /api/robot/connect` / `disconnect` / `devices/discover` | — | `connect` / `disconnect` / `devices.discover` |
| `POST /api/robot/arm` | — | `arm`（返回 32 位遥控会话） |
| `POST /api/robot/drive` | `{session, sequence, linear, angular, sentAt}` | `drive`（fire-and-forget + 服务端严格校验） |
| `POST /api/robot/stop` | — | `stop`（等待桥接确认，3 s 超时） |
| `GET /api/robot/map` | — | 当前地图帧 |
| `POST /api/robot/mapping/start` / `stop` / `save` | `{discard_unsaved}` / — / `{name}` | `mapping.start/stop/save` |
| `GET /api/robot/regions/maps` | — | `run-region-store.sh list`（并加入允许列表） |
| `POST /api/robot/regions/allow` | `{path}` | 显式选择地图外的 YAML 文件 |
| `POST /api/robot/regions/load` / `save` | `{path}` / `RegionSave` | `load` / `save`（保留版本与地图指纹校验） |
| `POST /api/robot/navigation/start` | `{path, mapRevision, autoLocalize}` | `navigation.start` |
| `POST .../auto-localize`、`/initial-pose`、`/confirm`、`/goal`、`/pause`、`/resume`、`/route-action`、`/cancel`、`/stop` | 同 fishos 结构（目标自动补 `sentAt`） | 对应 `navigation.*` 方法 |
| `GET /api/robot/incidents/{id}` | — | `diagnostics.get-incident` |
| `POST /api/robot/chassis-config/read` / `write` | `{key}` / `{key, value}` | `chassis-config.*`（8 个白名单参数） |
| `POST /api/robot/monitor/snapshot` / `stop` | `{selection, refresh}` | `tools/run-monitor.sh` JSON-lines 会话 |
| `GET /api/robot/environment` / `state`，`POST .../install` | — | `check-desktop-environment.py` / 安装终端脚本 |
| `POST /api/robot/backup/export` / `preview` / `restore` | 同备份工具 | `tools/run-map-backup.sh`（预览令牌绑定路径与摘要） |

错误统一转成 `HTTPException(status, detail={code, params:{message}})`，`message` 是 fishos 原样返回
的中文提示，前端 `fishosError()` 直接显示。

## 6. 测试与验证

- `tests/test_fishos.py`：用临时目录里的假 `tools/run-backend.sh` 与 `run-region-store.sh`
  验证启动、状态、请求/应答、arm、drive 校验、地图事件、`navigation.heartbeat`、看门狗锁存、
  区域工具与允许列表。
- `tests/test_robot_routes.py`：路由错误转换、区域允许列表、导航目标校验、配置解析，以及
  `/ws` 订阅 `robot` 流后收到 `robot` + `robot_map` 消息。
- `web/tests/robot-messages.test.mjs`：中英语言包键一致、动态键家族完整、所有字面量 `t('...')` 键存在。
- 现有测试：后端 448 通过（4 个与本改动无关的用例因本机未安装 `lidar_nav` ROS 包失败）；
  前端 `npm test` 55 通过；`npm run typecheck` 与 `npm run build` 通过。
- 实机工具链冒烟（本机环境）：通过适配层启动真实 `fishos-main/tools/run-backend.sh` 达到
  `bridge=ready` 并读到配置状态；`run-region-store.sh` 列出并加载了 `~/fishbot_maps` 中的真实地图；
  `run-monitor.sh` 返回 ROS 图资源。fishos-main 合并进本工程 `fishos/` 后，根目录 `config` 已恢复为
  指向 `robot_ws/src/fanmao_bringup/config` 的符号链接（否则桥接报 `FANMAO_RUNTIME_ROOT 缺少 config 或 scripts`）。

## 7. 尚未移植的 desktop_app 功能与建议阶段

| fishos 功能 | 涉及文件 | 建议接入方式 |
|---|---|---|
| 巡检计划/执行记录（定时、跳过/中止、跨天调度） | `patrol-service.ts`、`TaskCenter.tsx` | 在 `robot_console/fishos.py` 增加 Python `PatrolService`（文件持久化到 `data_dir/patrol.json`），触发 `bridge.send_goal`；条带增删与立即执行放入任务中心。 |
| 拍照巡检与巡检报告 | `inspection-service.ts`、`InspectionPhotoDrawer.tsx`、`route.py` | 桥接 `navigation.goal` 的 `capture` 已透传；需要新增照片列表/读取接口（调用 `fanmao_inspection`）与报告导出（`run-export-bundle.sh`）。 |
| 物体识别 / YOLO（图标、设置面板与预览已移植） | `vision-service.ts`、`VisionView.tsx` | 预览、识别开关图标、识别设置面板（置信度/类别/设备/导航自动识别，本机保存）已完成；识别计算需要在 `fishos.py` 增加视觉 worker 调用与标注叠加层。 |
| ROS bag 录制与离线回放（含视频） | `bag-service.ts`、`BagPage.tsx` | 录制调用 `tools/run-bag.sh record`；回放/分析读取 `bag_reader.py` 输出。 |
| 底盘标定 | `CalibrationPage.tsx`、`calibration.ts` | 依赖 `run-backend.sh` 的标定方法，需要在桥接协议外增加对应请求。 |
| 车队编排（5 车） | `fleet/*.ts`、`FleetPage.tsx` | 每车一个 `FANMAO_FLEET_*` 环境的桥接进程（`run-fleet-backend.sh`），后端改为多实例管理。 |
| 地图与路线备份中的路线部分 | `backup.ts`、`RoutePlanner.tsx` | 当前备份页面导出已选地图（路线为空）；路线数据可沿用前端 `localStorage` 或迁移到后端文件。 |
| fishos 错误文字国际化 | fishos 各模块抛出的中文 `ValueError` | 目前原样显示中文提示；如需英文可逐步把常用错误映射成 code。 |

## 8. 桌面端（Electron + electron-builder）

`desktop/` 目录提供控制台桌面端（与 fishos desktop_app 一样用 Electron 打包，不需要手动开浏览器）：

- `desktop/main.js`：启动时先检查 `127.0.0.1:8000` 是否已有控制台，没有则用 `bash` 加载
  `/opt/ros/humble` 与 `~/ros2_ws/install` 环境、调用 `~/venvs/console/bin/python`（或
  `ROBOT_CONSOLE_PYTHON`）启动打包在 `resources/runtime/robot_console` 里的后端；等待
  `/api/status` 就绪后打开 `BrowserWindow` 加载控制台页面。窗口关闭/退出时向子进程发送
  SIGTERM（后端按原逻辑停车、取消导航并关闭 fishos 桥接/摄像头）。
- 支持环境变量：`ROBOT_CONSOLE_PORT`（默认 8000）、`ROBOT_CONSOLE_ROOT`（覆盖运行时代码目录，
  开发调试用）、`ROBOT_CONSOLE_PYTHON`、`ROBOT_CONSOLE_USER_CONFIG`。
- 图标：`desktop/build/icon.png` / `icon.ico`（由 fishos fanmao 标志生成），Linux 窗口、菜单与
  `.desktop` 均使用该图标。
- 构建（需要网络或预先缓存 Electron；国内可设置镜像）：

```bash
cd desktop
ELECTRON_MIRROR=https://registry.npmmirror.com/-/binary/electron/ \
ELECTRON_BUILDER_BINARIES_MIRROR=https://registry.npmmirror.com/-/binary/electron-builder-binaries/ \
npm install
node node_modules/electron/install.js       # 下载 Electron 可执行文件
npm run dist                                # 生成 deb + AppImage
npm start                                   # 或开发模式直接运行（使用 ../robot_console）
```

产物位于 `desktop/dist/`：`slam-autonav-console-desktop_0.7.0_amd64.deb`、
`slam-autonav-console-desktop_0.7.0_x86_64.AppImage`（以及可直接运行的 `dist/linux-unpacked/slam-console`）。
运行依赖与命令行版相同：ROS 2 Humble、`~/ros2_ws/install`（提供 `lidar_nav` / `sim_robot` ROS 包索引）、
`~/venvs/console`、`~/fishbot_ws` 与 fishos-main 的 runtime 配置（`~/.config/robot_console/console.yaml`）。
