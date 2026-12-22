# ROS 运行监视原型 V1

生成方式：内置 ImageGen，Creative Production 工作流。日期：2026-10-06。

输出：`runtime-monitor-v1.png`。风格参考：`calibration-assistant-v0.5.0.png`。

范围：独立「运行监视」入口；资源目录、话题列表、详情、频率趋势、消息摘要。所有资源名称、关联节点、数量、地址、QoS 和观测数值均为示例数据，不表示实际系统状态。摄像头归入 HTTP 视频流设备。监视只读，暂停显示仅冻结视图。本次仅制作视觉原型，未修改客户端业务代码。

## 生成提示词

```text
Use case: ui-mockup
Asset type: one high-fidelity desktop UI prototype PNG, 1536x1024.
Primary request: Design the new “运行监视” screen of the existing fanmao_bot Ubuntu industrial robot management desktop app. Show a single full application screenshot, straight-on, edge-to-edge, no device frame or perspective.
Input image 1 is a STYLE and BRAND reference of the current app, NOT the content to reproduce. Preserve its cat administrator logo, fixed dark charcoal 176px sidebar, white compact header, pale grey workspace, thin blue-grey panel borders, 4px corner radii, blue controls, dense readable Simplified Chinese desktop typography. Create new monitoring content.
Exact brand: “fanmao_bot”, subtitle “机器人管理工作台”, footer “Ubuntu · v0.5.0”.
Sidebar entries: “工作台”, “设备与遥控”, “SLAM 建图”, “区域管理”, “任务中心”, “运行监视”, “运行诊断”; “应用设置” anchored at bottom. Highlight only “运行监视” blue, situated between task center and diagnostics.
Top header title “运行监视”. Right side outlined red global “停止遥控” button and green “设备数据在线” indicator.
Below header compact toolbar: “ROS Domain” value “0”, green “监视中”, visible amber outlined badge “示例数据”, search field placeholder “搜索名称或类型”, buttons “刷新目录”, “暂停显示”, “导出快照”. Small text “只读监视” reinforces read-only. All resource names, counts, node names and measurements in this image are illustrative mock data.
Main content three columns with 12px gaps and 12px exterior margins. Left resource directory width about180px, center width about760px, right detail about360px. White panels efficiently fill height, no large empty margins.
LEFT panel heading “资源目录”. Compact categories with icons and counts: “Node 12”, active blue “Topic 18”, “Service 24”, “Action 3”, “设备与进程 4”. Divider and “监视说明” with concise lines “发现资源不代表运行正常”, “仅查看，不发送控制指令”. Bottom small device list shows “雷达驱动” and “摄像头 HTTP 视频流”; camera is an HTTP stream, NOT a ROS image Topic.
CENTER upper panel heading “Topic” and small subtext “18 个已发现 · 示例数据”. Table columns “名称”, “消息类型”, “发布 / 订阅”, “观测状态”. Six rows:
selected pale-blue row /scan | sensor_msgs/msg/LaserScan | 1 / 3 | green “收到数据”
/odom | nav_msgs/msg/Odometry | 1 / 4 | green “收到数据”
/battery_state | sensor_msgs/msg/BatteryState | 1 / 1 | green “收到数据”
/cmd_vel | geometry_msgs/msg/Twist | 2 / 1 | grey “尚未观测”
/amcl_pose | geometry_msgs/msg/PoseWithCovarianceStamped | 1 / 2 | blue “已发现”
/plan | nav_msgs/msg/Path | 1 / 1 | blue “已发现”
Fit long types with wrapping, readable not clipped. Avoid excessive empty rows.
CENTER lower panel tab strip “实时数据” active blue, “关联关系”, “相关日志”. Small outlined hint “暂停显示仅冻结视图”. Metrics strip with “接收频率 10.0 Hz”, “最近接收 80 ms 前”, “有效回波 684 / 720”. Heading “接收频率 · 最近 30 秒”. Clean blue thin line chart fluctuating slightly between 9.8 and10.2Hz, horizontal grid with vertical labels 10.4,10.0,9.6 and time labels -30s,-20s,-10s,现在. Below chart “最近消息摘要” with code-style readable field/value rows: “frame_id: laser_frame”, “ranges: 720 个采样点”, “最近有效回波: 0.24 m”. Small footer “示例数据，仅展示监视布局”.
RIGHT fullheight detail panel header “Topic 详情” with small icon. Bold /scan, type sensor_msgs/msg/LaserScan. Sections separated by hairline borders:
“观测状态” green “收到数据” and last reception “80 ms 前”.
“关联节点” with “发布者（1）” node “/fishbot_lidar”, “订阅者（3）” nodes “/amcl”, “/local_costmap”, “/fanmao_monitor”; label “示例关联”.
“QoS” compact key-value rows “Reliability BEST_EFFORT”, “Durability VOLATILE”, “History KEEP_LAST”, “Depth 5”, marked “示例 QoS”.
“消息字段” expandable tree, expanded “header” -> “frame_id: laser_frame”, collapsed “ranges [720]”, collapsed “intensities [720]”, fields “angle_min -3.14 rad”, “angle_max 3.14 rad”.
Very bottom light grey info “按需订阅选中话题”.
Global fixed footer status bar same as reference, tiny status dots: “设备已连接”, “目录已更新”, “监视 1 个话题”, “只读模式”; right small timestamp.
Style: crisp engineering desktop application, precise alignment, compact toolbars, subtle panels, white primary surfaces, navy text, muted blue secondary text, green reception indicators, low decoration. Ensure important Chinese labels, names, tabs and Stop are readable. All elements fit in 1536x1024. No marketing hero, no gradients, no huge rounded cards, no oversized typography. No Service invoke buttons, Action send buttons, process termination controls, or velocity publishing controls. One image only.
```
