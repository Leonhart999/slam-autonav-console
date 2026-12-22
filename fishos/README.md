# FishOS / fanmao 小车工作台

在 **原生 Ubuntu 22.04 + ROS 2 Humble** 上，提供 fanmao 桌面客户端、机器人业务工作空间及底盘/雷达环境安装工具，支持设备遥控、SLAM 建图、区域管理、定位导航、多点巡航及约五台 FishBot 的仓储任务编排。

适用于已刷入匹配二驱硬件固件的小车；历史板端网络参数说明参考 `v1.8.2.alpha`，底盘参数管理另外要求与当前 ROS 服务定义一致。
电脑与小车需要处于可互通的局域网。原生 Ubuntu 无需执行 WSL、Windows 或 Hyper-V 的配置步骤。

## 文档导航

所有文档的适用范围、历史记录和清理建议见[文档索引](docs/README.md)。

| 文档 | 内容 |
|---|---|
| [fanmao 桌面客户端](desktop_app/README.md) | Ubuntu 下的设备遥控、SLAM 建图、地图保存、离线区域管理与导航任务中心，Electron + React + TypeScript + Tailwind CSS |
| [五车仓储任务编排](docs/五车仓储任务编排.md) | V0.9.0 车队管理、独立接入定位、流程编排、任务事件、共享区域和模拟验证 |
| [连接与调试手册](docs/FishBot-Ubuntu22.04-连接与调试手册.md) | 板端配置、网络、防火墙、话题验收、遥控和故障排查 |
| [原生 Ubuntu：Wi-Fi 雷达与建图](docs/原生Ubuntu-WiFi雷达与建图.md) | 新 Ubuntu 22.04 从转接板配置、ROS 2 安装到无线雷达、遥控建图及地图保存的完整流程 |
| [建图、定位与区域导航操作手册](docs/FishBot-建图定位与区域导航操作手册.md) | 当前客户端的建图、区域、自动/手动定位、导航、多点巡航及排错；旧命令行流程已归档 |
| [ROS 2 Humble 自动安装说明](docs/ROS2-Humble-自动安装说明.md) | 新系统安装 ROS、镜像选择、系统变更及日志 |
| [FishBot 安装脚本与源码说明](docs/安装脚本与源码说明.md) | 安装参数、源码版本、重复安装和迁移 |
| [安装验证日志](docs/validation/build.log) | 历史构建检查记录；其他安装日志见 `docs/validation/` |

## 底盘环境快速开始

以下步骤准备底盘通信环境。完整客户端启动、雷达、Nav2 和业务工作空间准备见[客户端操作手册](docs/FishBot-建图定位与区域导航操作手册.md)，仅完成底盘安装不能运行完整导航流程。

以下命令按步骤执行，每一步成功后再继续。打开普通用户的新终端，避免混合加载 Noetic、其他 ROS 2 发行版或 Conda 环境。

### 1. 获取完整工具包

已安装 Git 时：

```bash
git clone https://gitee.com/imzack/fishos.git
cd fishos
```

也可以从 [Gitee 仓库](https://gitee.com/imzack/fishos) 下载 ZIP 并完整解压，或复制整个项目目录。
后面的安装命令均在 `fishos` 根目录执行，不能只复制单个 Shell 脚本。

### 2. 检查 ROS 2，缺失时先安装

```bash
bash scripts/install-fishbot.sh --check
```

**检测不到 Humble 时，FishBot 脚本立即终止，并显示附带 ROS 安装器的具体命令。**
它不会在检查阶段自动安装 ROS。仅有 ROS 1 Noetic 或其他 ROS 2 发行版不能继续。

如果提示未安装 Humble，执行下面的命令；检查通过则跳过此项：

```bash
sudo bash scripts/install_ros2_humble.sh --minimal
```

该安装器默认使用中科大镜像，配置软件源和 UTF-8 locale，并执行 **`apt upgrade`**。
`--minimal` 仍安装 Humble Desktop、开发工具、RViz2 等，仅跳过 Nav2 / TurtleBot3。
如明确要跳过系统整体升级，可额外加 `--skip-upgrade`；更多选项见 [ROS 安装说明](docs/ROS2-Humble-自动安装说明.md)。

ROS 安装成功后，重新检查：

```bash
source /opt/ros/humble/setup.bash
bash scripts/install-fishbot.sh --check
```

### 3. 安装 FishBot Agent

```bash
bash scripts/install-fishbot.sh --robot-ip 192.168.123.100
```

**此步骤使用普通用户，不要对整个脚本加 sudo。** 安装系统依赖时脚本会自行调用 sudo。
默认在 `~/fishbot_ws` 构建并生成运行脚本，保留已有的 `~/microros_ws`。

默认编译并行数为 2，内存不足时可加 `--jobs 1`；已有非空目录不被接管，可用 `--workspace` 指定新目录：

```bash
bash scripts/install-fishbot.sh --workspace "$HOME/fishbot_ws_new" --jobs 1
```

使用自定义工作区后，将下文的 `~/fishbot_ws` 替换为对应路径。
安装完成后继续配置小车和验证通信；脚本不会自动启动 Agent、烧录固件、修改防火墙或发送运动命令。

### 4. 配置小车连接电脑

先查询访问小车时使用的电脑地址，并检查网络：

```bash
ip -4 route get 192.168.123.100
ping -c 5 -W 2 192.168.123.100
```

从路由输出中读取 `src` 后的 IPv4。通过 USB 连接 FishBot 配置助手，读取、修改并保存：

| 板端参数 | 配置值 |
|---|---|
| `microros_mode` | `udp_client` |
| `udpserver_ip` | **运行 Agent 的电脑 IPv4** |
| `udpserver_port` | `8888` |
| `ros2_domain_id` | `0` |

2026-09-17 的历史现场示例中电脑为 `192.168.123.222`，小车为 `192.168.123.100`；请替换为当前设备地址。
**`udpserver_ip` 应填写电脑地址，不是小车自身地址；更换机器或网络后必须重新查询。**
安装参数 `--robot-ip` 用于本机记录和诊断，不会远程修改板端参数。

检查 `sudo ufw status`；只有 UFW 已启用且未放行时，添加对应小车的 UDP 规则：

```bash
sudo ufw allow from 192.168.123.100 to any port 8888 proto udp
```

配置助手、USB 权限和网络排错详见 [连接与调试手册](docs/FishBot-Ubuntu22.04-连接与调试手册.md)。

### 5. 启动 Agent 并验证反馈

**终端 A：**

```bash
~/fishbot_ws/bin/start-agent.sh
```

保持终端打开，按一次小车 RST。等待日志出现会话和 ROS 实体创建信息。
如果提示 UDP 8888 已占用，先检查现有 Agent，避免重复启动。

**终端 B：**

```bash
source ~/fishbot_ws/bin/env.sh
ros2 node list --no-daemon --spin-time 3
ros2 topic info /cmd_vel -v --no-daemon
ros2 topic echo /odom nav_msgs/msg/Odometry \
  --no-daemon --once --qos-reliability best_effort
```

确认 `/cmd_vel` 的订阅者来自小车，并收到真实里程计消息。再观察约一分钟：

```bash
ros2 topic echo /odom nav_msgs/msg/Odometry \
  --no-daemon --qos-reliability best_effort --field header.stamp
```

时间戳应持续更新，Agent 不应反复断线重连。按 `Ctrl+C` 停止查看。
仅 ping 成功、OLED 显示 `ping ok` 或发现话题名称，都不能代替真实数据验收。

### 6. 架空车轮，低速遥控

通信稳定后，先架空驱动轮并确认电机供电正常，再运行：

```bash
~/fishbot_ws/bin/teleop.sh
```

初始线速度 `0.05 m/s`、转向速度 `0.3 rad/s`。
操作时保持键盘焦点在遥控终端，建议使用英文输入法。

#### 小车运动按键

| 按键 | 动作 | 说明 |
|---|---|---|
| `i` | 直线前进 | 不转向 |
| `,` | 直线后退 | 英文逗号 |
| `j` | 原地左转 | 从上方看，逆时针旋转 |
| `l` | 原地右转 | 从上方看，顺时针旋转 |
| `u` | 前进并左转 | 车头向左转 |
| `o` | 前进并右转 | 车头向右转 |
| `m` | 后退，同时车头向右转 | 顺时针旋转 |
| `.` | 后退，同时车头向左转 | 英文句号；逆时针旋转 |
| **`k`** | **停车** | 发布零速度 |

倒车转弯按**车头转动方向**描述，避免“左后退、右后退”的歧义。

#### 速度调节按键

| 按键 | 功能 | 每按一次 |
|---|---|---|
| `q` | 同时提高前后速度和转向速度 | 两者乘以 `1.1` |
| `z` | 同时降低前后速度和转向速度 | 两者乘以 `0.9` |
| `w` | 提高前后速度 | 线速度乘以 `1.1` |
| `x` | 降低前后速度 | 线速度乘以 `0.9` |
| `e` | 提高转向速度 | 角速度乘以 `1.1` |
| `c` | 降低转向速度 | 角速度乘以 `0.9` |

调速键会保留当前运动方向，并立即发布调整后的速度，**不会停车**。

#### 程序提供的其他按键

以下大写键通常通过 `Shift + 对应字母` 输入。横移和升降是通用遥控程序的功能，
**FishBot 二驱底盘不能执行横移或升降**，组合指令可能只剩前后运动。

| 按键 | 程序发送的动作 | 对当前二驱小车的适用性 |
|---|---|---|
| `I` | 直线前进 | 与小写 `i` 相同 |
| `<` | 直线后退 | 与英文 `,` 相同 |
| `U` | 前进＋向左横移 | 不支持横移，不要当作左转 |
| `O` | 前进＋向右横移 | 不支持横移，不要当作右转 |
| `J` | 向左横移 | 不支持 |
| `L` | 向右横移 | 不支持 |
| `M` | 后退＋向左横移 | 不支持横移 |
| `>` | 后退＋向右横移 | 不支持横移 |
| `t` | 向上运动 | 不支持 |
| `b` | 向下运动 | 不支持 |
| `K`、空格等其他未绑定字符键 | 停车 | 日常统一使用小写 `k` |
| `Ctrl+C` | 退出遥控程序 | 程序会尝试发送零速度，仍应先按 `k` 确认停车 |

**松开按键不会自动停车。结束操作时：按 `k` → 确认轮子停止 → 再按 `Ctrl+C`。**

另有 `~/fishbot_ws/bin/stop.sh` 可发送零速度；先停止其他速度发布程序，再使用并目视确认停车。
通信失效时使用小车电源开关停止电机。

## 日常使用

完成雷达和底盘环境准备后，按[客户端操作手册](docs/FishBot-建图定位与区域导航操作手册.md)使用地图：客户端建图保存 → 区域管理 → 任务中心自动/手动定位并人工确认 → 按区域或临时目标导航。Cartographer 负责建图，AMCL 负责固定地图定位。现版本导航由客户端生成禁行/限速掩码，旧六终端流程中的无参数导航启动命令已归档。

完成首次安装后无需每天重新编译：确认双方 IP → 启动 Agent → 加载环境并验收反馈 → 遥控。
结束时先停车并确认，再退出遥控和 Agent。

| 生成的文件 | 使用方式 |
|---|---|
| `~/fishbot_ws/bin/config.sh` | 编辑本机端口、Domain 和小车地址记录 |
| `~/fishbot_ws/bin/env.sh` | 用 `source` 加载环境 |
| `~/fishbot_ws/bin/start-agent.sh` | 直接执行，启动 UDP Agent |
| `~/fishbot_ws/bin/teleop.sh` | 直接执行，低速键盘遥控 |
| `~/fishbot_ws/bin/stop.sh` | 直接执行，发布 10 次零速度 |

修改端口或 Domain 时，需要同步修改板端参数并重新启动相关程序。
环境脚本才使用 `source`，其他运行脚本直接执行。

## 仓库内容与迁移

```text
fishos/
├── README.md
├── docs/                        操作手册、安装说明和验证记录
├── scripts/
│   ├── install_ros2_humble.sh    用户提供的 ROS 2 Humble 安装器
│   ├── install-fishbot.sh        检查 ROS 并构建本地 Agent
│   ├── runtime/                 运行脚本模板
│   └── test-installer.py         安装前置检查回归测试
└── vendor/                      四份固定版本源码归档及校验清单
```

`vendor/` 约 2 MB，包含 `micro_ros_setup`、`micro-ROS-Agent`、`micro_ros_msgs` 和
`Micro-XRCE-DDS-Agent`。具体提交和 SHA-256 见 [源码清单](vendor/sources.lock.json)。

复制到新机器时携带整个仓库并重新构建。Agent 源码无需重新从 GitHub 下载；
APT 和 rosdep 依赖准备仍需要网络，**本仓库不是完整离线安装包**。
FishBot 图形配置助手和 ESP32 固件文件不包含在仓库中。

文档记录了当前系统上的源码编译、Agent 启动和前置检查验证；
全新系统的 ROS / APT 安装路径及实车状态仍需按 [验收步骤](docs/FishBot-Ubuntu22.04-连接与调试手册.md) 确认。

## ROS 工作空间迁移（0.3.0）

机器人业务源码统一维护在 `robot_ws/src`；`desktop_app/backend` 已退出，Electron 直接调用 `tools/run-backend.sh` 和离线区域入口 `tools/run-region-store.sh`。包内测试与源码放在一起，跨模块测试位于 `tests/integration`。
先运行 `bash tools/build-robot.sh`，然后启动桌面客户端。迁移不会刷写固件或移动地图数据。

- [代码组织与运行边界](docs/architecture/代码组织与运行边界.md)
- [工作空间构建与迁移](docs/development/工作空间构建与迁移.md)
- [四步迁移实施报告](docs/releases/ROS工作空间四步迁移报告.md)
