# 上游依赖与接口版本

- `sources.repos` 固定 micro-ROS、XRCE Agent、FishBot 模型和雷达驱动的提交。
- `patches/` 是本项目维护的雷达补丁；旧 `vendor/patches` 路径为符号链接。
- `vendor/sources.lock.json` 和 SHA256SUMS 继续校验离线 Agent 源码包，安装器继续使用已验证的独立工作空间。
- `interfaces.lock.json` 锁定业务接口内容；`compatibility.json` 记录此次迁移的固件源码基线，不代表已刷入设备。
- 系统 ROS、Nav2 和用户目录 Cartographer 仍通过现有安装脚本安装，不复制到业务源码。

构建前执行 `python3 tools/check-interfaces.py`。与固件联调时执行：

```bash
python3 tools/check-interfaces.py --firmware /home/zack/worksuite/fanmaobot_motion_control_microros
```

`robot_ws/src/fishbot_interfaces` 为 FishBotConfig 唯一编辑源。旧 desktop_app/ros 路径是链接。
固件仓库为独立构建保留接口副本，更新协议时需显式同步、运行校验、分别构建并记录兼容版本。
本次没有修改或刷写底盘固件，没有接管旧 fishbot_nav 中的过时接口。

本项目新增包暂标记 UNLICENSED，不改变已存在上游代码/规划插件的许可证。正式对外发布前应统一项目授权声明。
