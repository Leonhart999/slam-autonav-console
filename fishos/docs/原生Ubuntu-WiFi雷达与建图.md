# Ubuntu 22.04：MiniV1 无线雷达配置、建图与验证

适用于 **原生 Ubuntu 22.04 + ROS 2 Humble + FishBot 二驱底盘 + 国科光芯 MiniV1 雷达（10 Hz）+ FishBot 雷达转接板**。全部程序在 Ubuntu 本机运行，不使用 Docker。其他雷达不能直接套用本文波特率和 MiniV1 补丁。

资料复核：2026-10-04。本文保留首次硬件/驱动准备和独立命令行排错；完成环境准备后，日常建图、区域和导航转到[客户端操作手册](FishBot-建图定位与区域导航操作手册.md)。运行客户端任务前退出独立键盘遥控、建图和定位程序，避免控制冲突。

按使用场景阅读：

| 场景 | 操作入口 |
|---|---|
| 新电脑首次配置 | 按第 1～6 章顺序执行，每步通过验收后继续 |
| 已安装，重新开机建图 | [第 9 章：日常启动与换网](#9-日常启动与更换-wi-fi) |
| 建图已完成 | [第 7 章：查看与验证地图](#7-查看与验证地图) |
| 建图后激光定位、划分区域并导航 | [SLAM 建图、激光定位与区域导航操作手册](FishBot-建图定位与区域导航操作手册.md) |
| 查看障碍物距离 | [第 8 章：自动测距](#8-自动测距可选) |
| 出错或没有数据 | [第 10 章：故障排查](#10-故障排查) |
| 查看源码依据、实测范围 | [附录](#附录源码配置与实测范围) |

## 1. 准备电脑、工具包和网络

### 1.1 基本条件与工具

准备 Ubuntu 22.04 桌面电脑、管理员密码、USB **数据线**、小车及配套供电接线。安装需要访问 Ubuntu/ROS 软件源和 GitHub；雷达应水平、牢固地安装在车上。

```bash
cat /etc/os-release
uname -m
sudo apt update
sudo apt install git curl ca-certificates iproute2 iputils-ping \
  netcat-openbsd usbutils psmisc
```

系统应为 Ubuntu `22.04`；`x86_64` 对应 amd64，本文已验证的电脑架构为 amd64。

### 1.2 获取完整 fishos 工具包

本文统一使用 `~/worksuite/fishos`，`~` 代表当前用户家目录。可以复制完整工具目录，也可以在目标目录不存在时从 [Gitee](https://gitee.com/imzack/fishos) 克隆：

```bash
mkdir -p ~/worksuite
git clone https://gitee.com/imzack/fishos.git ~/worksuite/fishos
```

已有该目录时跳过克隆。应携带完整仓库，包括 `robot_ws/src`、`tools`、`dependencies`、`scripts`、`config` 和 `vendor`；部分旧脚本已经转发到 ROS 包，不能只复制本文或单个脚本。检查所用版本是否包含配套文件：

```bash
cd ~/worksuite/fishos
ls -d robot_ws/src tools dependencies
ls scripts/{install_ros2_humble,install-fishbot,install-lidar-native,install-cartographer-user}.sh \
  scripts/{start-lidar-wifi,start-mapping,start-lidar-distances}.sh \
  scripts/lidar/{tcp_to_pty.py,wifi.launch.py,mapping.launch.py,scan_distances.py} \
  config/{lidar-miniv1.yaml,lidar-miniv1.rviz,fishbot-mapping.rviz} \
  vendor/patches/ydlidar-humble-miniv1.patch
(cd vendor && sha256sum --check --strict SHA256SUMS)
```

**验收：**无文件缺失，源码包校验全部为 `OK`。如果缺少新增文件，先取得匹配版本。雷达和上层建图源码会在安装时从 GitHub 下载，本工具包不是完全离线安装包。

### 1.3 确认 IP 和端口

转接板接入 **2.4 GHz Wi-Fi**；电脑可以使用同一局域网的网线或其他频段。设备之间必须互通，避免访客网络和客户端隔离。

```bash
ip -br -4 address
```

找实际联网网卡（如 `wlo1`、`enp…`）的 IPv4，不使用回环、Docker/VPN 网卡或路由器地址。下表是本文示例，操作时替换为实际值：

| 对象 | 示例值 | 用途 |
|---|---|---|
| Ubuntu 电脑 | `192.168.1.10` | 两块板填写的服务器 IP |
| 底盘控制板 | `192.168.1.15` | 底盘自己的 DHCP 地址 |
| 雷达转接板 | `192.168.1.11` | 雷达板自己的 DHCP 地址，可能变化 |
| micro-ROS Agent | 电脑 **UDP 8888** | 接收底盘连接 |
| 雷达桥接程序 | 电脑 **TCP 8889** | 接收雷达原始数据 |
| ROS 通信域 / 时间 | `ROS_DOMAIN_ID=0` / `use_sim_time=false` | 所有实车节点保持一致 |

建议在路由器为电脑保留 DHCP 地址。**板端服务器 IP 填电脑地址，不是底盘或雷达板自身地址。**雷达启动脚本监听本机所有接口，不需要填写雷达板的 DHCP 地址。

```text
雷达 → 转接板 → Wi-Fi TCP 8889 → 电脑虚拟串口 → 雷达驱动 → /scan
底盘         → Wi-Fi UDP 8888 → micro-ROS Agent          → /odom
/scan + /odom + 机器人坐标变换 → Cartographer → /map → RViz / 保存
```

## 2. 配置两块板

### 2.1 配置工具与串口权限

从 [FishBot 配置工具 Releases](https://github.com/fishros/fishbot_tool/releases) 下载匹配电脑架构的 Linux 程序。工具和板端固件不包含在本仓库内。以下以使用过的 `v1.2.7.alpha` amd64 文件名举例，不表示它是最新稳定版；请按实际文件名替换，压缩包先解压。

```bash
cd ~/Downloads
chmod +x fishbot_tool.v1.2.7.alpha.linux_amd64
sudo usermod -aG dialout "$USER"
```

**注销 Ubuntu 桌面并重新登录**，执行 `id -nG` 确认包含 `dialout`，再以普通用户启动工具：

```bash
cd ~/Downloads
./fishbot_tool.v1.2.7.alpha.linux_amd64
```

一次只连接正在配置的那块板。插入 USB 数据线后，在工具中“刷新”并选中新出现的串口；也可检查：

```bash
ls -l /dev/serial/by-id/
ls -l /dev/ttyUSB* /dev/ttyACM*
```

没有匹配设备的某个通配符报错，不代表另一类串口也异常。权限或占用问题见第 10 章。

### 2.2 雷达转接板：配置后切到 WiFi 模式

1. 断电后，按板卡丝印将跳线置为 **Flash（烧录/配置）**。针脚位置以自己的板型和[官方雷达配置教程](https://fishros.org.cn/forum/topic/940/fishbot教程-9-0-5-雷达固件烧录及配置/4)为准。
2. USB 连接并按板卡要求供电，在工具中选择串口、设备类型 **“FishBot 雷达转接板”**，点击“重新扫描配置”。
3. 已有正常兼容固件、能读配置时直接改参数。只有无固件或需要兼容升级时，才使用[官方固件汇总](https://fishros.org.cn/forum/topic/368)中对应板卡的固件烧录；不要烧入底盘固件。
4. 逐项选择配置项、填写配置值，点击“一键配置”，检查每项成功提示。

| 配置项 | 示例值 | 注意 |
|---|---|---|
| `wifi_ssid` | 实际 Wi-Fi 名称 | 2.4 GHz，大小写一致 |
| `wifi_pswd` | 实际 Wi-Fi 密码 | 不额外加引号或空格 |
| `server_ip` | `192.168.1.10` | 电脑 LAN IP，不附带端口 |
| `server_port` | `8889` | 本次验证的固件填写纯数字 |
| `net_mode` | `tcp` | 与电脑接收程序一致 |
| `laser_baud` | `115200` | 本文 MiniV1 参数 |
| `motor_speed` | 保留匹配雷达的已有值 | 不把“10 Hz”直接当作 PWM 数值 |

“一键下载”是烧录固件，“一键配置”是写入参数，改 IP 不需要重刷。不同固件字段可能不同，读不到表中参数时先核对设备类型和固件。配置界面可能显示密码，分享截图前遮挡。

5. “重新扫描配置”逐项读回，重启设备后再读回，确认参数保存。
6. 关闭工具，**断电后改为 WiFi 跳线模式**，检查雷达接线并重新上电。UART 模式用于有线数据，本文不用。

无线运行不需要 USB 数据连接，但必须持续供电。雷达应正常转动；板子自己的地址可从路由器 DHCP 列表或电脑连接日志获取。在电脑尚未监听 TCP 8889 时，板端显示连接失败可能只是服务器未启动。

### 2.3 底盘控制板：启用 micro-ROS UDP 客户端

连接底盘控制板，选择实际二驱主控类型，按[官方主控板教程](https://fishros.org.cn/forum/topic/936/fishbot教程-9-0-3-主控板固件烧录与配置/1)进入配置模式。已有正常固件时只改网络参数：

| 配置项 | 示例值 |
|---|---|
| `wifi_ssid` / `wifi_pswd` | 实际 Wi-Fi 名称 / 密码 |
| `microros_mode` | `udp_client` |
| `udpserver_ip` | `192.168.1.10`（电脑） |
| `udpserver_port` | `8888` |
| `ros2_domain_id` | `0` |

逐项写入、读回并重启。字段以实际底盘固件为准，本次使用过 `v1.8.2.alpha`。不要任意修改已有轮径、轮距、编码器和 PID 参数。

从路由器确认底盘地址，电脑可辅助检查：

```bash
ping -c 4 192.168.1.15
ip -4 route get 192.168.1.15
```

路由输出的 `src` 应是板子能访问的电脑 IP。最终连接验收以第 5 章收到 `/odom` 为准，不只看 Ping。

## 3. 验证雷达网络连接

此步骤不依赖 ROS，只验证原始数据。先检查：

```bash
sudo ufw status
ss -lntp 'sport = :8889'
```

TCP 8889 应无监听程序。UFW 为 `inactive` 时不用加规则；只有防火墙启用且需要放行时，按**实际子网**添加规则（以下以 `192.168.1.0/24` 为例）：

```bash
sudo ufw allow from 192.168.1.0/24 to any port 8889 proto tcp
sudo ufw allow from 192.168.1.0/24 to any port 8888 proto udp
```

终端 A 监听雷达 TCP 数据，将二进制写入文件避免乱码：

```bash
nc -l -v 8889 > /tmp/fishbot-lidar-test.bin
```

等待约 10～30 秒，终端 B 检查，并隔几秒重复字节数检查：

```bash
ss -ntp 'sport = :8889'
wc -c /tmp/fishbot-lidar-test.bin
```

**验收：**连接为 `ESTAB`，来源是雷达板地址，文件字节数持续增长。完成后在终端 A **Ctrl+C 退出 nc**，确认端口释放：

```bash
ss -lntp 'sport = :8889'
```

nc 不会生成 `/scan`，也不能与正式雷达程序同时占用 TCP 8889。失败时先按第 10 章排查。

## 4. 安装 ROS 2 和本机程序

以下仅首次安装需要。使用普通用户终端，不进入 root shell；退出 Conda/venv，不混合加载其他 ROS 版本。出现错误先解决，再继续下一步。

### 4.1 检查 Humble，缺失时安装

```bash
cd ~/worksuite/fishos
bash scripts/install-fishbot.sh --check --robot-ip 192.168.1.15
```

`--check` 只检查系统、ROS 和源码包，不安装软件、不验证实车。`--robot-ip` 是本机诊断使用的实际底盘地址；不指定时显示脚本默认 `192.168.123.100`，**不是自动发现的 IP**。

检查通过则跳过 ROS 安装。只有提示未安装 Humble 时才执行：

```bash
sudo bash scripts/install_ros2_humble.sh --minimal --skip-upgrade
source /opt/ros/humble/setup.bash
bash scripts/install-fishbot.sh --check --robot-ip 192.168.1.15
```

FishBot 安装器在缺少 Humble 时会终止，不自动代装 ROS。随包 ROS 安装器的 `--minimal` 安装 Humble Desktop 和开发工具，跳过 Nav2/TurtleBot3 扩展；`--skip-upgrade` 跳过全系统升级，仍会配置软件源、语言环境并安装软件。默认中科大镜像，可加 `--mirror official`。选项及日志位置见 [ROS 安装说明](ROS2-Humble-自动安装说明.md)。

**验收：**Humble 检查通过；只有 ROS 1、其他 ROS 2 版本或不完整 Humble 都不能继续。

### 4.2 安装底盘 Agent

```bash
cd ~/worksuite/fishos
bash scripts/install-fishbot.sh --robot-ip 192.168.1.15 --port 8888 --domain-id 0
ls ~/fishbot_ws/bin/{config,env,start-agent,teleop,stop}.sh
```

不要对整个脚本加 sudo，安装系统依赖时它会单独请求权限。`--robot-ip` 不会修改板端设置，第 2 章仍须完成。默认工作区为 `~/fishbot_ws`；已有非本安装器管理的非空目录会被拒绝覆盖，保留旧目录并另选工作区即可。安装成功不会自动启动 Agent 或驱动车轮。

### 4.3 安装雷达和建图依赖

```bash
sudo apt update
sudo apt install git build-essential cmake dpkg-dev \
  python3-colcon-common-extensions ros-humble-ament-cmake \
  ros-humble-rclcpp ros-humble-sensor-msgs ros-humble-geometry-msgs \
  ros-humble-visualization-msgs ros-humble-nav-msgs \
  ros-humble-tf2 ros-humble-tf2-ros ros-humble-robot-state-publisher \
  ros-humble-cartographer-ros ros-humble-nav2-map-server \
  ros-humble-rviz2 ros-humble-teleop-twist-keyboard
cd ~/worksuite/fishos
bash scripts/install-lidar-native.sh
```

脚本下载固定版本源码、应用 MiniV1 补丁，编译雷达和配套上层程序，并准备 Cartographer 用户目录运行库。不要另行照搬上游 Docker 或 `git clone -b humble` 命令。

**验收：**`ydlidar`、`fishbot_description`、`fishbot_bringup`、`fishbot_cartographer` 编译成功，动态库检查通过，脚本正常结束；目录存在不等于安装成功。

| 路径 | 内容 |
|---|---|
| `/opt/ros/humble` | 系统 ROS 和 APT 依赖 |
| `~/worksuite/fishos` | 本文、脚本、配置和补丁 |
| `~/fishbot_ws` | 底盘 Agent 及生成的 `bin/` 运行脚本 |
| `~/fishbot_lidar_ws` | 雷达源码和编译产物 |
| `~/fishbot_nav` | 模型、odom2tf 和 Cartographer 配置源码 |
| `~/fishbot_cartographer_runtime` | APT 包解包得到的原生运行库和运行配置 |
| `~/fishbot_maps` | 后续保存的地图 |

当前脚本即使系统已装 Cartographer，也会准备并优先使用用户目录运行库；它不能代替上面的系统依赖。新安装统一用 `~/fishbot_ws`，无需照搬旧电脑的 `~/microros_ws`。

## 5. 启动并完成首次验收

下面每个长期运行命令放在独立终端。环境文件用 `source`，启动脚本用 `bash`；每个新检查终端都加载 `~/fishbot_ws/bin/env.sh`，统一 Humble、domain 0 和 Fast DDS。

### 5.1 终端 1：底盘 Agent

小车上电、连接 Wi-Fi 后运行：

```bash
bash ~/fishbot_ws/bin/start-agent.sh
```

检查终端执行：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 topic echo /odom --once --qos-reliability best_effort
ros2 topic hz /odom
```

**验收：**收到里程计，`header.frame_id=odom`、`child_frame_id=base_footprint`，本次约 20 Hz。静止时位置不变正常。`hz` 持续输出，看完 Ctrl+C，仅停止检查，保留 Agent。

### 5.2 终端 2：无线雷达

确认 nc 已退出，转接板为 WiFi 模式、雷达已上电：

```bash
source ~/fishbot_ws/bin/env.sh
bash ~/worksuite/fishos/scripts/start-lidar-wifi.sh
```

程序监听 TCP 8889，生成 `~/.cache/fishos/tty_laser` 虚拟串口并启动驱动。`Connected: 192.168.1.11:…` 中的地址是实际雷达板地址；日志的 YDLIDAR 是兼容驱动名称，不是型号识别结果。

检查终端执行：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 topic echo /scan --once --qos-reliability best_effort --field header
ros2 topic hz /scan
```

**验收：**`frame_id=laser_frame`，扫描持续更新，频率接近 10 Hz。看完 Ctrl+C 停止频率检查，保留雷达进程。路径已存在、驱动停流等问题统一看第 10 章。

### 5.3 检查雷达显示和底盘方向

另开终端加载单雷达预设：

```bash
source ~/fishbot_ws/bin/env.sh
rviz2 -d "$HOME/worksuite/fishos/config/lidar-miniv1.rviz"
```

预设已配置 `/scan`、Best Effort、固定坐标 `laser_frame`、红色扫描点和俯视视角；网格每格 0.5 m。没有运行可选测距程序时，不出现距离文字是正常的。

先确认周围扫描点可见，再在前方和左侧约 0.5～1 m 放置高于扫描平面的不透明物体，核对方位、距离和是否镜像。雷达坐标正 X 为前、正 Y 为左；零度朝车头时才对应小车方向。需要自动读取距离时看第 8 章。

首次底盘测试先支稳小车、架空驱动轮，运行：

```bash
bash ~/fishbot_ws/bin/teleop.sh
```

焦点放在遥控终端，短暂按 `i` 检查前进轮向，立即按 `k`；再短暂按 `j` 检查左转，按 `k` 停止。确认停稳后 Ctrl+C 退出，把小车放到地面。**在正式建图前完成架空测试**，避免把转轮里程计计入地图。

### 5.4 核对雷达安装坐标

配套 URDF 默认 `base_link` 离地 0.076 m，雷达相对它 `x=0、y=0、z=0.075 m`，合计扫描面离地 **0.151 m**，旋转为零。这是模型默认值，不是对实际安装的测量。

**本车当前使用 `config/lidar-miniv1.yaml` 中的 `reversion: true`，配合 URDF 的雷达 `yaw=0`。** 2026-09-28 实车发现原扫描平移方向与里程计相反、转向符号相同；将扫描整体旋转 180° 后，约 5 cm 前进的扫描配准与里程计、Cartographer 位移方向一致。`reversion` 只旋转扫描，不修复左右镜像；已经通过此参数补偿 180° 时，不要再给雷达 TF 加 π，否则会重复补偿。其他小车或重新安装雷达后，仍按第 5.3 节核对实际前方为扫描 0°、左方为 +90°。

测量实际雷达中心的前后、左右偏移、扫描面高度，以及**经驱动处理后发布的 `laser_frame`** 相对车体的方向。与默认值不同时，编辑 `~/fishbot_nav/src/fishbot_description/urdf/fishbot.urdf` 的对应 joint `origin`，使 `laser_frame`、`laser_link` 一致。单位为米、弧度；z 相对父坐标 `base_link`，不能直接填离地高度。修改后：

```bash
source /opt/ros/humble/setup.bash
cd ~/fishbot_nav
colcon build --symlink-install --packages-select fishbot_description
```

不要额外发布同名静态 TF 覆盖模型。未测量可做显示和静止出图检查，但不能当作已完成标定。

改变 `reversion` 需停车并退出建图、定位和导航，再重启雷达驱动后核对方向；修改模型后需重启使用该模型的节点。修正前生成的历史地图不能直接视为可导航地图，应重新验证扫描与墙面、运动方向和定位的一致性；本次 180° 修正建议换新目录重新建图，再重新划分区域和设置停车点。

## 6. 建图、遥控和保存

### 6.1 终端 3：Cartographer

保留 Agent 和雷达，小车放稳在地面：

```bash
source ~/fishbot_ws/bin/env.sh
bash ~/worksuite/fishos/scripts/start-mapping.sh
```

程序启动 odom2tf、机器人模型、Cartographer 和栅格地图节点。使用 `/scan`、`/odom`，不使用 IMU，实车时间为 `use_sim_time=false`。坐标链应为：

```text
map → odom → base_footprint → base_link → laser_frame
```

不要同时运行另一套 SLAM、重复 odom2tf 或同一模型。

### 6.2 终端 4：建图 RViz

关闭单雷达视图，打开建图预设：

```bash
source ~/fishbot_ws/bin/env.sh
rviz2 -d "$HOME/worksuite/fishos/config/fishbot-mapping.rviz"
```

预设包含地图、激光、模型和网格，Fixed Frame 为 `map`。检查终端执行：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 topic info /map
ros2 run tf2_ros tf2_echo map laser_frame
```

**验收：**能查询完整 TF，RViz 中地图与扫描持续更新，激光对应周围障碍物；静止时也能形成局部地图。看完 Ctrl+C 结束 TF 检查。仅存在 `/map` 话题不代表数据正常，启动时的 GLSL/TF 提示见第 10.3 节。

### 6.3 终端 5：低速遥控

```bash
bash ~/fishbot_ws/bin/teleop.sh
```

默认线速度 0.05 m/s、角速度 0.3 rad/s。首次架空验收已完成后，实际建图必须在地面行驶。

| 按键 | 动作 |
|---|---|
| `i` / `,` | 前进 / 后退 |
| `j` / `l` | 原地左转 / 右转 |
| `u` / `o` | 前进并左转 / 右转 |
| `m` / `.` | 后退并顺时针转 / 逆时针转 |
| `k` | 停车 |
| `q` / `z` | 线速度和角速度同时提高 / 降低 10% |
| `w` / `x` | 仅线速度提高 / 降低 10% |
| `e` / `c` | 仅角速度提高 / 降低 10% |
| `Ctrl+C` | 退出；先按 `k` 并确认停稳 |

**松开按键不等于停车**，速度调整键也不是停车键。键盘焦点放在遥控终端，只保持一个速度控制程序；无法通过键盘停止时使用小车电源开关。

先小范围低速行驶，让相邻扫描重叠，墙体对齐后再扩大范围，尽量走闭合路线，再次经过已扫描区域以帮助回环；不需要地面标记或回到固定停车位置。不要只移动雷达而让底盘静止，否则与轮式里程计不一致。

### 6.4 保存地图与退出

遥控按 `k` 停车，保留建图运行，另开终端保存：

```bash
source ~/fishbot_ws/bin/env.sh
mkdir -p ~/fishbot_maps
map_prefix="$HOME/fishbot_maps/fishbot_$(date +%Y%m%d_%H%M%S)"
ros2 run nav2_map_server map_saver_cli -t /map -f "$map_prefix" --fmt pgm
ls -lh "${map_prefix}.pgm" "${map_prefix}.yaml"
```

**验收：**报告保存成功，生成同名 `.pgm` 和 `.yaml`。两者一起保留，文件名中的时间便于区分版本。这是占据栅格地图，不能恢复原 Cartographer 会话；查看和验证见第 7 章。

退出顺序：确认停车 → 保存成功 → Ctrl+C 退出遥控 → 停建图 → 停雷达和可选测距程序 → 关闭 RViz → 按需停 Agent、关闭小车电源。雷达桥接正常退出会清理虚拟串口链接。

## 7. 查看与验证地图

### 7.1 直接打开图片

查看保存地图不需要小车上电，也不用重启建图。先列出文件，并设置**实际要查看的 YAML 路径**；下面文件名仅为已有示例：

```bash
ls -lh ~/fishbot_maps/*.yaml ~/fishbot_maps/*.pgm
map_yaml="$HOME/fishbot_maps/fishbot_20260927_073755.yaml"
cat "$map_yaml"
xdg-open "${map_yaml%.yaml}.pgm"
```

本文保存流程生成同名 PGM/YAML；外部地图的图片名可能不同，应以 YAML 中 `image` 为准。通常白色为空闲、黑色为障碍、灰色为未知。图片不包含小车当前位姿或实时激光。

`resolution: 0.05` 表示**原图每像素 5 cm**，图像查看器缩放不改变地图比例。`origin` 保存地图原点和朝向；不要为放大显示而改分辨率。

### 7.2 在 RViz 中加载保存地图

终端 A 将 `map_yaml` 替换为自己的地图文件路径，再启动地图服务器并保持运行。这里使用独立 `/saved_map` 话题，避免与建图的 `/map` 混用：

```bash
source ~/fishbot_ws/bin/env.sh
map_yaml="$HOME/fishbot_maps/fishbot_20260927_073755.yaml"
ros2 run nav2_map_server map_server --ros-args \
  -r __node:=saved_map_server -p yaml_filename:="$map_yaml" \
  -p topic_name:=/saved_map -p frame_id:=map -p use_sim_time:=false
```

终端 B 配置、激活，每步成功后再继续：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 lifecycle set /saved_map_server configure
ros2 lifecycle set /saved_map_server activate
ros2 lifecycle get /saved_map_server
rviz2 -f map
```

状态应为 `active [3]`。在 RViz **Add → Map**，设置 Topic `/saved_map`；展开 Topic，选择 `Reliable`、**Transient Local**、`Keep Last`、Depth `1`。Fixed Frame 保持 `map`，无需添加雷达或机器人模型。Transient Local 用于接收静态地图的缓存消息。

没有地图时，检查文件路径、终端 A 报错和激活状态；另开终端验收：

```bash
source ~/fishbot_ws/bin/env.sh
ros2 topic echo /saved_map --once --qos-durability transient_local \
  --qos-reliability reliable --qos-depth 1 --field info
```

看完关闭 RViz、Ctrl+C 停止终端 A，不影响文件。**加载地图不等于定位**；显示机器人在旧图上的实际位置，还需要配置 AMCL 等定位程序。地图服务器参数见 [Nav2 文档](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/map_server/configuring_map_server/)，以上命令已在本机 Humble 验证。

### 7.3 验证地图质量

按“文件可用 → 形状和尺寸 → 固定地图定位”的顺序验证，不能只凭画面正常判断准确。

| 检查项 | 操作与判断 |
|---|---|
| 文件和覆盖 | 按上一节加载；确认计划行驶路线有足够已知空闲区域，灰色不能当作已确认通道 |
| 形状 | 对照固定墙、墙角、柱子和门框；查找弯墙、双层轮廓、错位、虚假通道或被误封的门口 |
| 尺寸 | 用独立卷尺/测距仪测至少 3～5 组距离，覆盖不同位置、方向和长度，再对照地图同一表面与端点 |
| 重访已扫描区域 | 建图会话仍在时，低速绕行后重访可辨认的墙角、门框，观察墙体是否重合；回环调整后应稳定，无需地面标记 |
| 固定地图定位 | 加载保存图并启动 AMCL，指定当前大致位置和朝向；在不同位置与朝向检查实时扫描和墙面是否持续对齐 |

尺寸可用 RViz Measure，或读取原始图片像素坐标计算；不能数缩放后的屏幕像素：

```text
地图距离 = sqrt((u2-u1)^2 + (v2-v1)^2) × resolution
绝对误差 = |地图距离 - 实测距离|
相对误差 = 绝对误差 / 实测距离 × 100%
```

| 测量对象 | 实测 m | 地图 m | 绝对误差 m | 相对误差 |
|---|---|---|---|---|
| 墙 A 到墙 B | 待测 | 待测 | 待算 | 待算 |
| 门框内宽 | 待测 | 待测 | 待算 | 待算 |
| 柱子到墙角 | 待测 | 待测 | 待算 | 待算 |

例如实测 2.00 m、地图 2.08 m，误差 8 cm、4%。对于每格 5 cm 的地图，可先将**超过两格（10 cm）的稳定偏差**列为待排查项。这只是初筛参考，不是厂家精度或导航安全标准；像素选点误差也会影响结果，小于 10 cm 不代表一定合格。

如果原建图会话已退出，仅有 PGM/YAML 不能恢复它；不要重新建图后把新图当作旧图验证。应加载固定地图做定位测试。项目已提供 AMCL 定位入口，具体步骤见[SLAM 建图、激光定位与区域导航操作手册](FishBot-建图定位与区域导航操作手册.md)。Cartographer 负责 SLAM 建图；AMCL 结合保存地图、实时激光和里程计做固定地图定位。无需地面标记或固定起点，在已建图范围内指定小车当前大致位置和朝向即可开始验证。保留 `/odom`、`/scan` 和机器人模型，由 AMCL 发布 `map → odom`，不能同时运行 Cartographer 发布同一变换。设置实际初始位姿后，先静止检查，再人工遥控至至少三个位置并改变朝向，最后重新启动定位、再次指定当前位置，检查可重复性。未知位置时可以尝试手册中的全局重定位，服务响应不代表定位成功；相似走廊或对称房间仍可能匹配错误。[AMCL 说明](https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/others/configuring_amcl/)

定位/回环主要检验一致性，不能替代独立尺寸实测；见 [Cartographer 评估说明](https://google-cartographer.readthedocs.io/en/latest/evaluation.html)。雷达只观察水平扫描面，低矮物体、玻璃、遮挡和移动物体都可能影响判断；桌腿等孤立点也不能随意删掉。通过这些检查后再做短距离导航测试，并结合车身尺寸、误差和停车距离留余量。

## 8. 自动测距（可选）

保持雷达驱动运行，另开终端启动距离程序；它只读取数据，不控制小车：

```bash
bash ~/worksuite/fishos/scripts/start-lidar-distances.sh
```

加载第 5.3 节的 `lidar-miniv1.rviz`；已有窗口可通过 **File → Open Config** 重新加载。左侧启用 **Distances**，话题为 `/fishos/lidar_distances`。终端每秒输出，RViz 显示文字和测距连线：

| 标注 | 含义 |
|---|---|
| `Nearest` | 全部有效回波中最近点 |
| `Front / Left / Right / Back` | 雷达前/左/右/后方向，各 ±5° 扇区内最近有效点 |
| `LIDAR (0,0)` | 雷达中心，即距离起点 |
| `no return` | 没有有效回波，不代表没有障碍物 |
| `NO FRESH SCAN` | 无扫描、超过 2 秒未更新或时间戳异常，不展示旧距离 |

**指定障碍物：**点击工具栏 **Publish Point**，再点一个红色扫描点，自动显示 `Picked snapshot: … m` 并在终端输出，无需手算。标注约保留 3 秒，是点击位置的快照，不跟踪物体；需要更新时再点击。仅在与 `/scan` 相同的 `laser_frame` 视图使用。

单位为米，默认从雷达中心计算，未排除车身自身回波。`Front` 对应车头的前提是零度方向已校准，不是完整车身的可通行间隙。

可先 Ctrl+C 退出旧距离程序，再按需要选择一种参数运行：

```bash
# 将各方向观察范围扩大到 ±15°
bash ~/worksuite/fishos/scripts/start-lidar-distances.sh --half-angle 15
```

```bash
# 仅当实际测得雷达沿 +X 到车头最前端为 0.12 m 时使用
bash ~/worksuite/fishos/scripts/start-lidar-distances.sh --front-extent 0.12
```

第二种额外显示 `Front-X gap`：前方扇区内有效点最小 X 减去实测车头偏移。0.12 只是示例，负值表示点在车头前缘平面之后。它不检测车宽、侧向或扫描面以外的障碍。

退出程序用 Ctrl+C，标注约 1.5 秒后自动消失，不影响雷达、Agent 或建图。

## 9. 日常启动与更换 Wi-Fi

### 9.1 已安装后的启动清单

确认电脑 IP 与板端服务器 IP 一致，设备上电，没有遗留 nc 或重复进程后，按顺序在独立终端执行：

| 终端 | 命令 | 验收 |
|---|---|---|
| 1 底盘 | `bash ~/fishbot_ws/bin/start-agent.sh` | `/odom` 更新 |
| 2 雷达 | `source ~/fishbot_ws/bin/env.sh`，然后 `bash ~/worksuite/fishos/scripts/start-lidar-wifi.sh` | `/scan` 接近 10 Hz |
| 3 建图 | `source ~/fishbot_ws/bin/env.sh`，然后 `bash ~/worksuite/fishos/scripts/start-mapping.sh` | TF 连通、地图更新 |
| 4 显示 | `source ~/fishbot_ws/bin/env.sh`，然后 `rviz2 -d "$HOME/worksuite/fishos/config/fishbot-mapping.rviz"` | 地图与激光可见 |
| 5 遥控 | `bash ~/fishbot_ws/bin/teleop.sh` | 低速行驶，`k` 停车 |
| 6 保存 | 第 6.4 节命令 | PGM/YAML 均生成 |

只查看已有地图时直接用第 7 章，不必启动整套建图程序。

### 9.2 换网或 DHCP 地址变化

| 变化 | 需要更新 |
|---|---|
| Wi-Fi 名称/密码 | 两块板分别修改 `wifi_ssid`、`wifi_pswd` |
| 电脑 LAN IP | 雷达 `server_ip`、底盘 `udpserver_ip` |
| 仅底盘 IP | 服务器 IP 不变通常无需改板端服务；更新 `~/fishbot_ws/bin/config.sh` 的 `FISHBOT_ROBOT_IP`，以及限制了旧地址的防火墙规则 |
| 仅雷达板 IP | 通常无需改启动脚本，以新连接来源为准；如有按旧 IP 限制的防火墙规则则更新 |
| 子网变化且 UFW 启用 | 为实际子网放行 TCP 8889、UDP 8888 |

换网后重验连接、`/odom`、`/scan`，通常无需重装 ROS 或编译。

## 10. 故障排查

| 现象 | 先检查什么 |
|---|---|
| 没有串口/读不到配置 | USB 数据线、供电、`lsusb`、正确设备类型和 Flash 跳线；可用 `sudo dmesg --follow` 观察插拔，看完 Ctrl+C |
| 串口权限/占用 | `id -nG` 检查 dialout，注销重登；`sudo fuser -v /dev/ttyUSB0` 查占用（替换实际端口），不使用全局 `chmod 777` |
| WiFi 模式仍停留配置状态 | 雷达供电、接线、转动、115200 波特率；部分固件依赖雷达数据判断运行状态 |
| TCP 无连接/不增长 | 第 3 章 nc 测试；查电脑 IP、板端参数、网络隔离和防火墙；连接成功但无数据再查雷达和接线 |
| 端口已占用 | `ss -lntp 'sport = :8889'` 或 `ss -lunp 'sport = :8888'`；关闭自己的 nc/重复程序 |
| `tty_laser already exists` | 按第 10.1 节区分旧进程与失效链接 |
| 原始数据有，没有 `/scan` | 看雷达日志，确认 MiniV1 补丁和参数，按第 10.2 节检查 |
| `/odom` 没有 | 底盘 `udp_client`、电脑 IP、UDP 8888、domain 0 和 Agent 会话 |
| 程序已启动但找不到话题 | 新终端重新 `source ~/fishbot_ws/bin/env.sh`，不混用 ROS 环境 |
| RViz 没有扫描点 | 检查实际订阅 QoS、Fixed Frame 和数据，见第 10.2 节 |
| RViz 启动报 GLSL/TF | 判断是否持续、地图是否更新，见第 10.3 节 |
| 墙体重影、弯曲或方位错误 | 先核对雷达方位/距离和安装 TF，再查轮径、轮距、里程计，低速复测 |
| Cartographer 缺库 | 补齐第 4.3 节依赖，运行 `bash ~/worksuite/fishos/scripts/install-cartographer-user.sh`，解决报错再启动 |
| 源码版本/补丁冲突 | 保留已有代码；可通过 `FISHBOT_LIDAR_WS`、`FISHBOT_NAV_WS` 指定新绝对路径，安装和启动保持一致 |
| 保存地图超时 | 保持建图运行，确认地图更新和保存终端环境，不要先关闭建图 |

### 10.1 虚拟串口路径已存在

这是电脑上的路径检查，与雷达板 IP 无关。先检查，不重复启动：

```bash
ls -l ~/.cache/fishos/tty_laser
readlink ~/.cache/fishos/tty_laser
pgrep -af '[t]cp_to_pty.py|[y]dlidar_node|[w]ifi.launch.py'
ss -lntp 'sport = :8889'
```

有旧进程或监听时，在对应终端 Ctrl+C 正常退出。链接目标仍存在时可用 `fuser -v ~/.cache/fishos/tty_laser` 查占用；`/dev/pts/数字` 可能已被其他终端复用，不能只看文件时间。

**确认没有旧雷达进程、TCP 8889 无监听、链接目标已不存在后**，仅删除失效链接：

```bash
if [ -L "$HOME/.cache/fishos/tty_laser" ] && [ ! -e "$HOME/.cache/fishos/tty_laser" ]; then
  rm -- "$HOME/.cache/fishos/tty_laser"
  echo '已清理失效链接。'
else
  echo '不是失效符号链接，未删除；请检查文件类型及占用。'
fi
```

再按第 5.2 节启动。不要使用 `sudo rm -rf` 或删除 `/dev/pts` 设备。正常 Ctrl+C 会清理链接，异常断电或强杀可能留下它。

### 10.2 RViz 空白：先区分无数据与订阅不匹配

```bash
source ~/fishbot_ws/bin/env.sh
ros2 topic echo /scan --once --qos-reliability best_effort --field header
```

约 10 秒仍无输出时 Ctrl+C，查看驱动日志。持续 `Failed to get scan` 表示驱动没有有效扫描；在**雷达启动终端** Ctrl+C，等待桥接和驱动退出，再按第 5.2 节重启，保留底盘 Agent。重启仍失败则查供电、接线、波特率和 nc 原始数据。`ESTAB` 不代表驱动正在正常处理；反复停流应保留日志继续排查，不把重启当作根因修复。

如果旧 TCP 连接仍显示 `ESTAB`，但 `ss -tinp 'sport = :8889'` 中 `lastrcv` 长时间不更新，且新连接在等待队列中，可能是桥接一直等待旧连接，未接受板端重连。桥接现在默认在 **5 秒未收到雷达字节**后关闭该连接并重新接受连接（`--idle-timeout` 可配置）；超时按实际接收数据刷新，不以向雷达发送命令代替接收活动。已运行的旧桥接需重启才会使用新逻辑。它只能处理网络字节停流，不能判断仍在传输的字节是否构成有效扫描。

若 TCP 接收字节持续增长，但断线后驱动一直报 `Failed to get scan`，已确认 SDK 还存在另一处故障：自动重连传入内部串口路径指针，连接函数更新字符串后继续读取旧指针，导致释放后使用、重连路径损坏。`vendor/patches/ydlidar-reconnect-path.patch` 修复了该问题，安装器会自动应用；已有工作区也会补装此补丁。重新编译后需要重启雷达服务，新二进制才会生效。

回归测试不使用实车或 ROS 通信：

```bash
cd ~/worksuite/fishos
python3 scripts/lidar/test_driver_reconnect.py
python3 scripts/lidar/test_tcp_to_pty.py
```

第一项使用已安装 SDK、独立虚拟串口及 AddressSanitizer，验证连续三次重连、串口暂时消失后恢复、停止重试；需要 `gcc`、`g++`。修复前可复现 `heap-use-after-free`，修复后测试通过。第二项覆盖 TCP 旧连接超时释放与双向数据转发。这些测试不代表所有 Wi-Fi 或硬件断电场景已验证。

2026-09-30 实机排查确认：旧连接约 11 小时未接收数据、新连接排队，ROS Domain 和 QoS 一致。保留底盘 Agent，重启修复后的雷达桥接及驱动后，20 秒收到 197 帧 `/scan`（约 9.87 Hz，最大间隔 115 ms），底盘静止。最初导致 Wi-Fi 连接失活的原因仍未确定。

可在无硬件情况下回归双向转发、旧连接半开时接入新连接、持续数据保持连接和退出清理：

```bash
/usr/bin/python3 -m unittest discover -s scripts/lidar -p 'test_tcp_to_pty.py' -v
```

有扫描但 RViz 空白时，优先加载本文预设；手动配置需展开 **LaserScan → Topic 左侧小三角 → Reliability Policy → Best Effort**，Durability 为 `Volatile`。只选 `/scan` 不会自动改变 QoS。可取消再勾选 LaserScan，并检查实际端点：

```bash
ros2 topic info /scan --verbose
```

雷达发布和当前 RViz 订阅均应为 `BEST_EFFORT`。`RELIABLE` 订阅会与本驱动不兼容，日志出现 `RELIABILITY_QOS_POLICY`。`Status: Ok` 或话题存在不能证明收到数据。

单雷达视图 Fixed Frame 用 `laser_frame`，建图视图用 `map`。尚未发布机器人 TF 时，单雷达视图可能提示没有 TF；若扫描和固定坐标同为 `laser_frame`，不需要跨坐标变换，不要随意补静态 TF。继续核对有效回波、视角和障碍物是否高于扫描平面。

### 10.3 启动时的图形与 TF 日志

| 日志 | 判断与处理 |
|---|---|
| `Stereo is NOT SUPPORTED` | 不支持立体显示的 INFO，不影响普通二维地图 |
| `active samplers with a different type…` | 地图纹理的 GLSL 着色器问题；仅首次出现且地图正常更新时可暂不处理，官方有相同[问题记录](https://github.com/ros2/rviz/issues/463) |
| `extrapolation into the future` | 请求时间晚于 TF 缓存最新时间，可能是启动数据到达顺序或延迟；偶发后恢复可继续，持续异常再排查 |

图形异常导致黑屏时，先确认数据正常，再尝试软件渲染；它不保证消除 GLSL 日志：

```bash
source ~/fishbot_ws/bin/env.sh
LIBGL_ALWAYS_SOFTWARE=1 rviz2 -d "$HOME/worksuite/fishos/config/fishbot-mapping.rviz"
```

TF 持续报错或队列满时，检查 `/scan`、`/odom` 持续性、完整 TF、`timedatectl status`、时间戳和网络延迟。实车保持 `use_sim_time=false`；不要为了消除提示改系统时间或启动重复 TF。

## 附录：源码、配置与实测范围

### A. 配置依据

| 项目 | 来源 / 位置 |
|---|---|
| 雷达基础驱动 | [fishros/ydlidar_ros2](https://github.com/fishros/ydlidar_ros2/tree/v1.0.0/fishbot)，固定提交 `91501f31a0bfec838111a32a227ca7e361d33521` |
| MiniV1 补丁 | 规范源 `dependencies/patches/ydlidar-humble-miniv1.patch`，角度补偿参考 [CSPC SDK 移植](https://github.com/mribbons/cspc_lidar_sdk_ros2/tree/c9f9cd9bb93785b454adad8267c4e1d997fff326) |
| 驱动重连补丁 | `dependencies/patches/ydlidar-reconnect-path.patch`；安装器同时应用此补丁，旧 `vendor/patches` 为兼容链接 |
| 上层源码 | [fishros/fishbot_nav](https://github.com/fishros/fishbot_nav/tree/83a416cfb13b13faf6654642a657180a1aa5b4f9)，固定提交 `83a416cfb13b13faf6654642a657180a1aa5b4f9` |
| 雷达参数 | `robot_ws/src/fanmao_bringup/config/lidar-miniv1.yaml`，根目录 `config` 为兼容链接 |
| 建图参数 | `~/fishbot_nav/src/fishbot_cartographer/config/fishbot_2d.lua` |
| 模型尺寸 | `~/fishbot_nav/src/fishbot_description/urdf/fishbot.urdf` |

补丁补齐 Humble 参数默认值，修改 MiniV1 二字节采样的角度补偿，并将读取循环上限从 8 Hz 提到 30 Hz，以支持约 10 Hz 扫描。**这是兼容适配，未经厂家认证，也未完成测距/角度精度标定。**

雷达 `max_range=8.0` 是处理上限，不是已实测量程；`frequency=10.0` 不控制板端 PWM。Cartographer 保持配套 3.5 m 建图距离上限。改 Lua 应修改上表中的源码文件，启动时会复制到运行目录，不能只改临时副本。

### B. 已完成的验证与限制

以下按日期记录已完成的测试；历史结果不是新电脑必然达到的指标，实车方向与停车检查也不等于导航验收。

| 日期 / 项目 | 结果与边界 |
|---|---|
| 2026-09-23 安装与驱动 | 雷达及上层三个包编译成功，安装器重复执行、TCP 桥接双向传输/重连/清理测试通过；不是全新系统完整重装验证 |
| 2026-09-23 静止建图 | 50 秒收到 scan 498 帧、odom 1000 条、map 51 条（含缓存）；保存 77×76 格、0.05 m 地图。未发送运动指令，未验证房间走行/回环/精度 |
| 2026-09-23 算法选择 | 早期 slam_toolbox 持续测试停滞，最终采用 Cartographer，未宣称修复前者问题 |
| 2026-09-26 失效链接 | 无旧进程，链接指向不存在的 PTY；清理后雷达板 `.11` 连接成功，10 秒约 100 帧扫描 |
| 2026-09-27 RViz 与停流 | 同时发现 Reliable 订阅不匹配和驱动 `Failed to get scan`；改预设并重启后 30 秒收 295 帧，最大间隔约 0.412 s。最初停流根因仍未确定 |
| 2026-09-27 自动测距 | 几何单元测试、实车标注输出、隔离 ROS 点选快照/过期清理验证通过；不等于雷达精度标定 |
| 2026-09-27 建图显示 | 首次出现 GLSL 和约 86 ms 的 TF 外推错误，之后未持续；10 秒 scan 99 帧、odom 200 条、map 10 条，完整 TF 可查 |
| 2026-09-27 保存地图 | `fishbot_20260927_073755` 为 91×96 格、0.05 m，文件读取和地图服务器发布通过；画布约 4.55×4.80 m，不等于房间长宽 |
| 2026-09-27 历史地图质量 | 用户遥控移动过但未返回起点；仍需独立尺寸实测、固定地图定位及返回一致性验证。该地图生成于本次雷达方向修正前，不能视为已通过自主导航验收 |
| 2026-09-28 实车方向校正 | 修正前里程计前进 0.04974 m，后帧到前帧扫描配准平移为 −0.04707 m；原地转向扫描 +0.16126 rad、里程计 +0.16978 rad。改为 `reversion=true` 后，约 5 cm 前进的扫描配准平移为 (+0.04839, +0.00470) m，中位匹配误差约 7 mm，Cartographer 地图 x 同向增加约 0.048 m。验证了此次运动的方向一致性，不代表测距、外参或定位精度已标定 |
| 2026-09-28 实车停止与近回波检查 | 每次运动后持续发送零速度并观察到里程计停稳；倒车复核的 0.102 m 近点触发停止，随后一次计划前进在发送非零速度前检测到 0.125 m 近点并拒绝动作。后续静止采集 30 秒共 298 帧，其中 138 帧有近点，集中在右侧 −90.23°～−89.31°、0.121～0.126 m。已暂停运动，等待现场排查；未将其作为噪声过滤或放宽阈值，未验证板端命令超时或断网停车 |
| 2026-09-28 导航启动与静止规划 | 修正生命周期服务发现竞态后，默认 Fast DDS 环境下三个导航节点均 active。启动流程在服务就绪后等待约 3 秒再激活，等待服务最多 15 秒、激活响应最多 45 秒，失败会退出导航栈。实际地图到 A(0.4, 0) m、B(0, 0.3) m 规划成功，路径分别为 17 点/约 0.449 m、13 点/约 0.321 m；全程速度锁定且 `/cmd_vel=0`，没有执行实车导航到达 |
| 2026-09-28 启动修复后回归 | 隔离 Domain 177 完整导航测试 `ALL PASS`、退出码 0，覆盖模拟路径与到达、取消、客户端失联、雷达停流停车及错误地图拒绝；不代表实车区域到达、避障或停车精度验收 |
