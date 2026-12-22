# Ubuntu 22.04：使用附带脚本安装 ROS 2 Humble

本工具包已收录用户提供的 `install_ros2_humble (1).sh`，保存为
[`scripts/install_ros2_humble.sh`](../scripts/install_ros2_humble.sh)。
脚本显示名称为“凡猫学院 / FANMAO ACADEMY”，版本 `1.3.1-cn`。
支持 Ubuntu 22.04 Jammy 的 amd64 / arm64 系统。

## 1. 从未安装 ROS 到调试小车

在普通用户的新终端进入 fishos 目录。不要预先加载 ROS 1、其他 ROS 2 版本或 Conda 环境。

```bash
cd ~/worksuite/fishos  # 按实际目录修改
bash scripts/install-fishbot.sh --check
```

若检查通过，可直接进入 FishBot 安装。若提示未安装 Humble，执行：

```bash
sudo bash scripts/install_ros2_humble.sh --minimal
```

`--minimal` 适合本文的小车环境：仍安装 Humble Desktop 和开发工具，包括 RViz2、
rqt_graph、demo 节点和 turtlesim；仅跳过 Navigation2、Nav2 Bringup、TurtleBot3 Gazebo。
它不等于 `ros-base` 无图形最小安装。

本文的 `--minimal` 用于底盘/雷达基础调试。使用当前桌面客户端“任务中心”还需要 Navigation2 和对应过滤器、规划/控制插件；若此前使用了 `--minimal`，另行安装：

```bash
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
```

机器人模型、MiniV1 驱动和 Cartographer 用户环境还需按[雷达环境手册](原生Ubuntu-WiFi雷达与建图.md)准备，业务包及接口按[开发文档](development/工作空间构建与迁移.md)构建。

默认使用中科大镜像，准备软件源和 UTF-8 locale，执行 `apt upgrade` 后安装 ROS。
执行过程中需要网络、sudo 权限和足够磁盘空间。若明确要跳过系统整体升级：

```bash
sudo bash scripts/install_ros2_humble.sh --minimal --skip-upgrade
```

看到成功总结后，在普通用户终端执行：

```bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"  # 预期 humble
ros2 pkg prefix rclpy

bash scripts/install-fishbot.sh --check
bash scripts/install-fishbot.sh --robot-ip 192.168.123.100
```

安装 ROS 用 sudo；安装 FishBot 不要对整个脚本使用 sudo。FishBot 编译应由普通用户执行。
ROS 安装失败时先处理错误，不要继续运行依赖它的 FishBot 构建。

FishBot 安装器仍遵守原先约定：缺少 Humble 就非零退出、不安装任何东西，
只输出上述安装器的具体绝对路径命令。它不会在检查阶段直接调用 ROS 安装器。

## 2. 参数与常用命令

```bash
bash scripts/install_ros2_humble.sh --help
```

| 参数 | 行为 |
|---|---|
| `--mirror ustc` | 默认值；使用中科大 Ubuntu、ROS 2 和 rosdep 镜像 |
| `--mirror official` | ROS 使用官方源；保留现有 Ubuntu 源，不把它们自动切回官方 |
| `--minimal` | 跳过 Nav2 / TurtleBot3，保留 Desktop 和开发工具 |
| `--skip-upgrade` | 跳过 `apt upgrade`；依赖和 ROS 软件包安装仍会改变系统 |
| `--skip-rosdep` | 跳过 rosdep 初始化和更新；之后构建源码前仍须准备依赖 |
| `--bundled` | 使用随包并经过校验的 ROS 软件源引导包及本地 Humble rosdep 索引；桌面安装器默认传入 |
| `--skip-smoke-test` | 跳过 Talker/Listener 和无界面 turtlesim 通信测试 |
| `--check-only` | 不安装软件；检查现有 ROS 包并默认运行通信测试 |
| `--user USER` | 指定 rosdep 缓存所属用户；默认识别 sudo 发起用户 |
| `--help` | 仅显示帮助，不提权、不安装 |

使用官方 ROS 源：

```bash
sudo bash scripts/install_ros2_humble.sh --mirror official --minimal
```

单独运行官方模式且不带 `--bundled` 时，通过 GitHub 获取 `ros2-apt-source` 发布包。桌面一键安装传入 `--bundled`，改用随包固定版本 DEB 和本地 Humble rosdep 快照，无需访问 GitHub。
默认中科大模式从中科大 rosdistro 镜像取得密钥和 rosdep 数据，不需要该 GitHub 发布包。

如果需要附带的完整导航和仿真教学环境，可省略 `--minimal`：

```bash
sudo bash scripts/install_ros2_humble.sh
```

## 3. 现有环境检查：两个 check 参数的区别

只做 FishBot 前置检查、不写文件、不提权：

```bash
bash scripts/install-fishbot.sh --check
```

用 ROS 安装器检查 Desktop 软件包并运行通信测试：

```bash
sudo bash scripts/install_ros2_humble.sh --check-only --minimal
```

**ROS 安装器的 `--check-only` 不是完全只读模式。** 它仍需要 root，创建日志、报告和锁文件，
默认还会启动临时 ROS 测试节点和 daemon；不会安装软件或改写 APT 源。
仅检查软件包和生成报告时加 `--skip-smoke-test`：

```bash
sudo bash scripts/install_ros2_humble.sh --check-only --minimal --skip-smoke-test
```

检查 `--minimal` 安装的环境时也带上 `--minimal`，否则默认还会要求 Nav2 / TurtleBot3 包存在。
只装了 ros-base 的用户可能通过 FishBot 前置检查，却未通过这里的 Desktop 软件包检查。

## 4. 系统变更、日志与失败处理

ROS 安装器与 FishBot 安装器的影响范围不同。实际安装 ROS 时会：

- 备份 `/etc/apt/sources.list` 和 `/etc/apt/sources.list.d` 到带时间戳的备份目录。
- 准备 Ubuntu / ROS APT 源和签名密钥；默认 USTC 模式会调整 Ubuntu 镜像。
- 生成 `en_US.UTF-8` 并设置系统 `LANG` / `LC_ALL`。
- 默认执行系统 `apt upgrade`，再安装 ROS 和相关依赖。
- 初始化或更新 rosdep；USTC 模式会将标准 rosdep 源地址调整为中科大镜像。
- 验证 ROS 软件包并生成 doctor 报告，默认执行 Talker/Listener 和 turtlesim 测试。

脚本不把 ROS 环境写入 `.bashrc` 或 `/etc/profile.d`。每个新终端仍需手动 source；
FishBot 安装后使用生成的 `~/fishbot_ws/bin/env.sh` 即可加载整套环境。

| 文件 | 路径 |
|---|---|
| ROS 安装日志 | `/var/log/ros2-humble-install-<时间戳>.log` |
| doctor 报告 | `/var/log/ros2-humble-doctor-<时间戳>.txt` |
| APT 配置备份 | `/var/backups/ros2-humble-installer/<时间戳>/` |

安装日志权限为 600，查看时可能需要 sudo。失败信息会显示本次日志的确切路径。
备份用于人工排查和恢复，不是自动回滚，也不代表已安装的软件包会被撤销。

rosdep 更新失败时，这个 ROS 安装器会提示警告后继续；不能仅凭最终总结认为依赖缓存完整。
FishBot 安装阶段仍会重新检查和解析依赖。如后续 `rosdep update` 访问官方索引超时，可在
FishBot 安装这一条命令中指定中科大索引：

```bash
ROSDISTRO_INDEX_URL=https://mirrors.ustc.edu.cn/rosdistro/index-v4.yaml \
  bash scripts/install-fishbot.sh --robot-ip 192.168.123.100
```

该环境变量只作用于这一条命令。它不等于自动替换所有自定义 rosdep 源，仍需按实际错误排查网络。

## 5. 收录来源与验证范围

原文件：用户提供的 `install_ros2_humble (1).sh`。
原文件 SHA-256：

```text
5a37a6be28023bdd4ff231071a49e181e216e32acbcc60a83c6cb313debe1a3c
```

收录时保留品牌、版本、安装逻辑和默认选项，仅将帮助中的四处示例文件名
`install_ros2_humble_cn.sh` 改为仓库实际路径 `scripts/install_ros2_humble.sh`，并设置可执行权限。
未修改下载目录中的原文件。

本次验证为 Shell 语法、帮助输出、FishBot 缺失 ROS 时的提示命令和原有前置检查回归测试。
没有在当前已安装 ROS 的系统上重新执行系统升级、软件源修改或 ROS 安装。
新机器仍需根据安装日志和后续话题验收确认可用。

## 桌面客户端入口

客户端“运行诊断 → 运行环境”可检查 Humble 并发起安装。只读检查使用独立检测程序，不调用有日志写入副作用的 `--check-only`。缺少 ROS 时，在普通用户的系统终端调用本安装器，固定使用 `--mirror official --minimal --skip-upgrade --skip-smoke-test --user 当前用户`，保留已有 Ubuntu 镜像地址并启用 universe，跳过整机升级和烟雾节点测试；随后按需要补装 Nav2 等依赖。APT 使用 `--no-remove`，依赖解析如果需要删除系统包会停止；老版本 Ubuntu 基础包冲突时先按日志完成必要更新。管理员密码仅交给终端 `sudo`，不传入客户端。官方 ROS 源初始化和雷达源码下载需要相应外网访问能力。

详见[桌面客户端运行环境说明](../desktop_app/README.md#运行环境检查与安装)。locale、APT 源、ROS 源和 rosdep 的实际系统变更仍以本文及脚本为准；安装失败时需要查看日志，已安装的软件包不会自动回滚。
