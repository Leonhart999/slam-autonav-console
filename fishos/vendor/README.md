# 固定版本上游源码

这里携带七份固定版本源码归档和一份 ROS 软件源引导 DEB，共约 5 MB。
源码使用确切 commit，不随分支更新漂移；来源、下载日期和 SHA-256 记录在清单中。

- `micro_ros_setup.tar.gz`：Humble 的 micro-ROS 安装工具。
- `micro-ROS-Agent.tar.gz`：Humble 的 ROS 2 Agent。
- `micro_ros_msgs.tar.gz`：Agent 使用的消息定义。
- `Micro-XRCE-DDS-Agent.tar.gz`：Agent 底层通信库，v2.4.2。
- `ydlidar_ros2.tar.gz`：FishBot MiniV1 雷达驱动及内置 SDK，提交 `91501f31a0bfec838111a32a227ca7e361d33521`。
- `fishbot_nav.tar.gz`：机器人模型、启动及建图配置，提交 `83a416cfb13b13faf6654642a657180a1aa5b4f9`。
- `rosdistro.tar.gz`：本地 Humble rosdep 索引，提交 `4d59af224fea9295687388039f8ebc4ce897cb0f`。
- `ros2-apt-source_1.3.0.jammy_all.deb`：官方 Jammy ROS 软件源配置包，包含密钥和原版权说明。
- `sources.lock.json`：完整仓库地址、commit、下载地址和 SHA-256。
- `SHA256SUMS`：供 `sha256sum --check SHA256SUMS` 使用的校验清单。

许可证及版权声明保留在各归档的原始上游目录内，未改写上游源码。
`fishbot_nav` 上游未提供完整 LICENSE，其 package.xml 的 license 为 TODO；公开分发前应确认上游再分发授权。本项目不替这些资源补写或授予许可证。
安装脚本解压到用户专用工作区后构建，不向系统 ROS 目录写入源码。

桌面安装器从本地归档准备 rosdep 和源码，不需要访问 GitHub；缺失或校验失败直接退出，不回退到联网下载。系统依赖仍通过 APT 准备，本目录不包含完整 Ubuntu/ROS 二进制镜像、FishBot 配置助手或 ESP32 固件。详见 `../docs/安装脚本与源码说明.md`。
