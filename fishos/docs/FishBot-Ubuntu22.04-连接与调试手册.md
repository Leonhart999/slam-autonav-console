# FishBot 二驱小车：原生 Ubuntu 22.04 连接与调试手册

整理日期：2026-09-17。适用于 ROS 2 Humble、本机 micro-ROS Agent、Wi-Fi UDP。
固件参数依据原操作手册中的 FishBot 二驱 `v1.8.2.alpha`；不同固件以实际配置为准。

资料复核：2026-10-04。本文侧重底盘首次连接和终端调试；日常建图/导航使用[客户端操作手册](FishBot-建图定位与区域导航操作手册.md)。旧固件版本仅是网络参数参考，客户端底盘参数管理须核对当前接口与固件兼容性，见[桌面客户端说明](../desktop_app/README.md)。

本文将此前 WSL 手册改写为当前原生 Ubuntu 的操作流程。用户已反馈上一轮流程在当前系统验证可用；
这不表示每台新机器或新的固件组合都已验收，迁移后仍须依次验证通信和停车。

## 1. 历史现场示例与通信关系

下表是 2026-09-17 的现场记录，IP、网卡和原工作区不是默认值，也不代表现在在线的设备。实际操作前重新检查并替换示例。

| 项目 | 历史现场示例值 |
|---|---|
| 系统 | 原生 Ubuntu 22.04.5 LTS，非 WSL |
| ROS 2 | Humble，安装路径 `/opt/ros/humble` |
| 同机其他 ROS | 存在 Noetic，调试时不要在同一终端混合加载 |
| 电脑网卡 | 有线网卡 `eno1` |
| 电脑 IPv4 | `192.168.123.222` |
| 小车 IPv4 | `192.168.123.100` |
| Agent | UDP `8888`，Domain ID `0` |
| 用户已构建的原工作区 | `/home/zack/microros_ws` |
| 本工具包默认安装工作区 | `~/fishbot_ws`，与原工作区分开 |

```text
电脑 ROS 2 节点 / 键盘遥控
           │ /cmd_vel（geometry_msgs/msg/Twist）
           ▼
本机 micro-ROS Agent：192.168.123.222:8888/UDP
           ▲
           │ 小车主动发起 micro-ROS UDP 连接
           ▼
FishBot ESP32：192.168.123.100
           │ 电机、编码器、IMU
           └─ 回传 /odom、/imu 等 ROS 2 消息
```

小车 `udpserver_ip` 是**电脑地址**，不是小车自身地址。ROS 2 的遥控命令通过话题发布，
无需给 `ros2 topic pub` 填写小车 IP，也无需 SSH 登录 ESP32 或设置 ROS 1 的 `ROS_MASTER_URI`。

电脑走有线、小车走无线可以工作，条件是路由器允许两者互通。小车使用支持的 2.4 GHz Wi-Fi。
原生 Ubuntu 不需要配置 WSL 镜像网络、Windows 防火墙、Hyper-V 或 USBIPD。

## 2. 新机器安装前检查

将整个 `fishos` 目录复制到新电脑，例如 `~/worksuite/fishos`。不要只复制安装脚本，
脚本还需要相邻的 `vendor/` 源码包和 `scripts/runtime/` 文件。

打开普通用户终端：

```bash
cd ~/worksuite/fishos
bash scripts/install-fishbot.sh --check
```

如果放在其他目录，将 `cd` 路径替换为实际位置。

脚本首先检查 `/opt/ros/humble/setup.bash`、`ROS_VERSION=2`、`ROS_DISTRO=humble`、
ROS CLI 和系统 Python 的 `rclpy`。没有安装 Humble 时会提示：

```text
[错误] 未检测到 ROS 2 Humble（/opt/ros/humble/setup.bash 不存在）。
安装已终止，未安装任何软件。
Ubuntu 22.04 可使用随包附带的脚本安装 Humble（需要联网和 sudo）：
  sudo bash /实际工具包路径/scripts/install_ros2_humble.sh --minimal
```

此时 FishBot 脚本不会运行 apt、sudo 或创建安装工作区。在工具包目录手动执行附带的安装器：

```bash
sudo bash scripts/install_ros2_humble.sh --minimal
```

该文件来自用户提供的 `install_ros2_humble (1).sh`，版本 `1.3.1-cn`。
`--minimal` 仍安装 Humble Desktop、开发工具、RViz2、rqt_graph、demo 和 turtlesim，
仅跳过本流程不需要的 Nav2 / TurtleBot3。
默认使用中科大镜像，备份并调整 APT 源、设置 UTF-8 locale，**执行 apt upgrade** 后安装 ROS。
安装器不修改 `.bashrc`。若明确不希望执行系统整体升级，可以额外传入 `--skip-upgrade`。
完整参数、日志位置及检查模式见 [ROS 2 Humble 自动安装说明](ROS2-Humble-自动安装说明.md)。

安装成功后验证，再继续第 3 节：

```bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"     # 应为 humble
bash scripts/install-fishbot.sh --check
```

若安装器失败，先根据错误和 `/var/log/ros2-humble-install-*.log` 排查，再重试；
不要直接继续 FishBot 构建。仅有 Noetic、Jazzy 或其他 ROS 2 版本均不满足要求。
也可参考 [Humble 官方安装说明](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)。

如果 Humble 安装在非默认路径：

```bash
bash scripts/install-fishbot.sh --check --ros-prefix /实际路径/ros/humble
```

`--check` 还检查 Ubuntu 是否为 22.04、源码是否完整，但不验证系统依赖是否齐全，
也不测试防火墙、网络、编译或实车连接。

## 3. 安装 micro-ROS Agent 和运行脚本

```bash
cd ~/worksuite/fishos
bash scripts/install-fishbot.sh --robot-ip 192.168.123.100
```

用普通用户执行，不要 `sudo bash scripts/install-fishbot.sh`。需要安装系统依赖时，
脚本会通过 sudo 要求输入本机密码。密码输入不显示字符是正常现象。

脚本会安装编译、网络诊断和键盘遥控依赖，初始化或更新 rosdep，校验并解压本地源码，
构建底层 XRCE Agent 和 ROS 2 Agent，最后生成：

```text
~/fishbot_ws/
├── src/                 micro_ros_setup、micro-ROS-Agent、micro_ros_msgs
├── third_party/         Micro-XRCE-DDS-Agent
├── build-xrce/          XRCE 编译目录
├── deps/                XRCE 安装目录
├── build/ install/ log/ colcon 编译产物和日志
├── logs/                安装编译日志
├── sources.lock.json    所用源码版本记录
└── bin/
    ├── config.sh        本机配置
    ├── env.sh           环境加载脚本，使用 source
    ├── start-agent.sh   启动 Agent
    ├── teleop.sh        低速键盘遥控
    └── stop.sh          发布 10 次零速度
```

安装默认使用 2 个编译任务，内存较少时：

```bash
bash scripts/install-fishbot.sh --jobs 1
```

默认不会接管已有的非空目录。如 `~/fishbot_ws` 已有其他项目，指定新的工作区：

```bash
bash scripts/install-fishbot.sh --workspace "$HOME/fishbot_ws_new"
```

之后将本文所有 `~/fishbot_ws` 替换为该路径。脚本自己创建的工作区可以重复运行，
会保留源码、增量编译；已有 `bin/` 配置和脚本会先备份再生成。

安装完成**不代表小车已连接**。脚本不会自动启动 Agent、改板端配置、改防火墙、
添加开机服务或发送运动命令。

### 当前机器继续使用原工作区

当前机器已经通过原流程构建了 `~/microros_ws`，可以继续使用，不必为了调试重复安装。
其 Agent 启动命令为：

```bash
source /opt/ros/humble/setup.bash
source ~/microros_ws/install/local_setup.bash
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888 -v4
```

若改用本工具包生成的启动脚本，先到原 Agent 终端按 `Ctrl+C`，再启动新 Agent。
不要同时运行两个监听同一端口的 Agent，也不要批量杀掉其他 ROS 进程。

## 4. 确认网络与电脑地址

```bash
ip -4 route get 192.168.123.100
ping -c 5 -W 2 192.168.123.100
```

当前现场第一条输出包含：

```text
192.168.123.100 dev eno1 src 192.168.123.222
```

`src` 后的地址是访问小车时使用的电脑地址。新电脑地址可能不同，必须重新查询。
当前已有 4 次 ping 成功的检查记录，但 ping 成功不等于 UDP、micro-ROS 或话题接收成功。

若使用热点或访客网络，确保未启用客户端隔离。不要把网关、Docker 网卡或代理虚拟网卡地址写入小车。
当前电脑存在 `Meta` 虚拟网卡，但到小车的路由已确认走 `eno1`，不要无依据修改网络配置。

## 5. 修改小车参数

使用 USB 数据线连接主控板，打开 FishBot 配置助手。当前机器已有 Linux x86-64 程序：

```bash
chmod +x /home/zack/Downloads/fishbot_tool.v1.2.7.alpha.linux_amd64
/home/zack/Downloads/fishbot_tool.v1.2.7.alpha.linux_amd64
```

新电脑可从 [FishBot 配置工具 Releases](https://github.com/fishros/fishbot_tool/releases)
下载适合其系统架构的版本。本工具包不包含这份约 70 MB 的图形工具二进制，也不包含固件烧录文件。

在配置助手中选择二驱主控板和实际串口，先读取并保存原配置记录，再设置：

| 参数 | 当前现场值 | 新机器如何填写 |
|---|---|---|
| `microros_mode` | `udp_client` | 同左 |
| `udpserver_ip` | `192.168.123.222` | 第 4 节查到的电脑 IP |
| `udpserver_port` | `8888` | 与 Agent 端口一致 |
| `ros2_domain_id` | `0` | 与运行终端 Domain 一致 |
| `wifi_ssid` / `wifi_pswd` | 当前 Wi-Fi | 只有更换无线网络时才需修改 |

点击配置保存，然后重新读取确认。Wi-Fi 已能连接时无需重填密码或重新烧录。
启动 Agent 后再按 RST，便于观察新会话。不要误双击 BOOT 切换到串口模式。

串口枚举和权限检查：

```bash
ls -l /dev/serial/by-id/
ls -l /dev/ttyUSB* /dev/ttyACM*
id -nG
```

没有设备时检查数据线、USB 接口和设备电源；通配符不存在的报错表示没有匹配设备。
如果存在串口但权限不足：

```bash
sudo usermod -aG dialout "$USER"
```

注销并重新登录后再次打开配置助手。无线运行时不要求 USB 始终连接。
不要在共享截图或日志中暴露 Wi-Fi 密码。

## 6. 检查本机防火墙

```bash
sudo ufw status
```

显示 `inactive` 时无需添加 UFW 规则。只有已启用且未放行时执行：

```bash
sudo ufw allow from 192.168.123.100 to any port 8888 proto udp
```

不关闭整个防火墙。若系统另外使用 nftables/iptables 策略，还需检查对应策略；
`ufw inactive` 不表示所有可能的网络过滤规则都不存在。

## 7. 终端 A：启动 Agent

```bash
~/fishbot_ws/bin/start-agent.sh
```

保持终端打开，按一次小车 RST。预期出现类似：

```text
running... port: 8888
session established
participant created
datawriter created
datareader created
```

只出现 `running` 说明电脑正在监听。OLED 显示 IP 说明 Wi-Fi 获得地址，
`ping ok` 说明 Agent 探测通过，都还需要下一节的话题数据验证。

启动脚本检测到端口被占用时会退出，并显示监听进程，不会启动第二个 Agent。

## 8. 终端 B：验证节点、话题和实际消息

```bash
source ~/fishbot_ws/bin/env.sh
echo "$ROS_DISTRO $ROS_DOMAIN_ID $RMW_IMPLEMENTATION"
ros2 node list --no-daemon --spin-time 3
ros2 topic list --no-daemon --spin-time 3 -t
```

环境应为 `humble 0 rmw_fastrtps_cpp`，默认节点为 `/fishbot_motion_control`。
自定义过命名空间或话题时，以实际输出为准。

| 话题 | 类型 | 用途 |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 电脑向小车发布速度 |
| `/odom` | `nav_msgs/msg/Odometry` | 小车返回里程计 |
| `/imu` | `sensor_msgs/msg/Imu` | 小车返回 IMU，需传感器正常启用 |

先确认速度订阅者来自小车，而非仅由遥控程序创建了一个同名话题：

```bash
ros2 topic info /cmd_vel -v --no-daemon
```

再接收实际里程计：

```bash
ros2 topic echo /odom nav_msgs/msg/Odometry \
  --no-daemon --once --qos-reliability best_effort
```

应输出含 `header`、`pose`、`twist` 的消息。观察一分钟的持续更新：

```bash
ros2 topic echo /odom nav_msgs/msg/Odometry \
  --no-daemon --qos-reliability best_effort --field header.stamp
```

按 `Ctrl+C` 结束。通过标准：正确的小车速度订阅者存在，里程计时间戳持续更新，
Agent 不反复出现 `session closed` / `delete_client` 或重新创建会话。

检查 IMU：

```bash
ros2 topic echo /imu sensor_msgs/msg/Imu \
  --no-daemon --once --qos-reliability best_effort
```

IMU 无数据时检查传感器是否存在、是否启用，不要直接判定全部通信失败。
`echo --once` 等待消息时可能一直阻塞，可按 `Ctrl+C`，或用 `timeout 15` 放在命令前限制等待。

## 9. 架空低速运动和停车验收

通信稳定后再进行本节。先架空驱动轮，确认电机供电、接线、跳帽正常，
并明确电源开关位置。只运行一个非零速度发布程序。

```bash
~/fishbot_ws/bin/teleop.sh
```

初始线速度 `0.05 m/s`，转向速度 `0.3 rad/s`。保持终端键盘焦点：

| 按键 | 动作 |
|---|---|
| `i` | 前进 |
| `,` | 后退 |
| `j` | 左转 |
| `l` | 右转 |
| `k` | 停车 |

先短时前进，按 `k` 停车，再分别验证左右转和停车。同步观察 `/odom` 反馈。
确认轮子停止后再 `Ctrl+C` 退出。按下速度键后不能假定松手自动停车。

原手册未确认该固件有速度命令超时归零机制。停止发布、关闭终端或断网不应作为可靠停车手段。
独立零速度脚本为：

```bash
~/fishbot_ws/bin/stop.sh
```

先停止其他速度发布程序再运行；脚本发送 10 次零速度，不能保证消息一定到达，
也不能抵消另一个程序随后发布的非零速度。必须目视确认，通信失效时用电源开关停止电机。
轮子方向错误时检查电机/编码器方向与安装，不要通过提高速度排错。

## 10. 每次开机的操作

1. 电脑、小车接入可互通的网络，重新确认两者 IP。
2. 电脑 IP 改变时修改板端 `udpserver_ip`；小车 IP 改变时更新防火墙远端地址。
3. 终端 A 执行 `~/fishbot_ws/bin/start-agent.sh`。
4. 终端 B 执行 `source ~/fishbot_ws/bin/env.sh`，确认小车订阅者和持续里程计。
5. 通信验收后执行 `~/fishbot_ws/bin/teleop.sh`。
6. 结束时按 `k` → 确认停车 → 退出遥控 → 停止 Agent → 按需关闭小车。

无需每天重新安装、编译或烧录。关闭 Agent 终端后需要重新启动 Agent。
环境文件使用 `source`；启动、遥控和停车脚本直接执行，不要 source。

## 11. 更换机器、网络、端口或 Domain

运行脚本配置位于 `~/fishbot_ws/bin/config.sh`。端口、Domain 和小车地址可编辑该文件；
修改后停止并重新启动 Agent，控制终端重新 source 环境文件。

| 变化 | 同时需要处理 |
|---|---|
| 电脑 IP | 板端 `udpserver_ip` |
| 小车 IP | `config.sh` 的记录、防火墙规则、ping 和抓包命令 |
| Wi-Fi | 板端 SSID/密码、重新检查双方 IP |
| Agent 端口 | 板端端口、`config.sh`、防火墙和抓包端口 |
| Domain ID | 板端 Domain、`config.sh`、所有 ROS 终端 |

`--robot-ip` 或 `FISHBOT_ROBOT_IP` 只是本机记录和诊断参数，不会远程修改小车，
也不会让 Agent 主动连接该地址；Agent 监听端口并等待小车连接。

## 12. 排错顺序

### 12.1 端口已占用

```bash
ss -lunp 'sport = :8888'
pgrep -af micro_ros_agent
```

回到明确的 Agent 终端按 `Ctrl+C`。不要未经识别就 kill 进程，不要 `killall python3`。

### 12.2 Agent 仅监听，小车 ping timeout

依次检查 `udp_client`、电脑目标 IP、UDP 端口、板端保存是否成功、防火墙和客户端隔离。

```bash
sudo tcpdump -ni any 'host 192.168.123.100 and udp port 8888'
```

- 没有入站包：优先检查板端目标地址、Wi-Fi 路径和隔离。
- 有入站但无会话：检查监听者、防火墙、Agent 日志和固件状态。
- 双向包存在但会话不稳：继续检查丢包、供电、重启和协议状态。

TCP 端口测试不能证明 UDP 8888 是否正常。

### 12.3 有会话但看不到节点

```bash
source ~/fishbot_ws/bin/env.sh
echo "$ROS_DISTRO $ROS_DOMAIN_ID $ROS_LOCALHOST_ONLY $RMW_IMPLEMENTATION"
ros2 node list --no-daemon --spin-time 5
```

检查板端 Domain 一致，以及是否继承了自定义 Fast DDS XML、Cyclone DDS 配置。
本环境脚本选用 Fast DDS，但不会删除其他项目的自定义配置文件。优先在新终端验证。
若只有普通 CLI 卡住，可执行 `timeout 5 ros2 daemon stop`，继续用 `--no-daemon` 排查。

### 12.4 有话题但无消息

```bash
ros2 topic info /odom -v --no-daemon
ros2 topic echo /odom nav_msgs/msg/Odometry \
  --no-daemon --qos-reliability best_effort
```

确认发布者在线且来自小车，检查 QoS。发现过话题、当前有发布者、实际收到消息是三个不同状态。

### 12.5 反复断线或需要详细日志

保持小车静止，停止原 Agent 后再启动详细日志实例：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888 -v6 \
  2>&1 | tee ~/fishbot_ws/logs/agent-debug.log
```

只采集几十秒，按 `Ctrl+C` 结束。检查供电、电机干扰、Wi-Fi 信号、板子重启、重复 Agent。
连接反复中断时不进行地面运动。日志中的 DDS write 不等于订阅端实际收到消息。

### 12.6 Package not found 或动态库找不到

```bash
source ~/fishbot_ws/bin/env.sh
ros2 pkg prefix micro_ros_agent
```

本工具包将 XRCE 库安装在工作区 `deps/lib`，必须使用生成的环境文件；
只 source `/opt/ros/humble/setup.bash` 不会加载这些库。
如果安装未完成，查看 `~/fishbot_ws/logs/install-*.log` 和 colcon 的 `log/`。

## 13. 验收记录

| 检查项 | 新机器实际记录 |
|---|---|
| 日期、Ubuntu、ROS 版本 | |
| 电脑 IP / 小车 IP | |
| 固件版本 / 板端目标地址 | |
| UDP 端口 / Domain | |
| Agent 工作区 / 源码提交 | |
| `/cmd_vel` 小车订阅者 | |
| `/odom` 持续一分钟 | |
| IMU 状态（如启用） | |
| 架空前进、转向、停车 | |

上游参考：[micro_ros_setup](https://github.com/micro-ROS/micro_ros_setup)、
[micro-ROS-Agent](https://github.com/micro-ROS/micro-ROS-Agent)、
[FishBot 固件 v1.8.2.alpha](https://github.com/fishros/fishbot_motion_control_microros/tree/v1.8.2.alpha)。
