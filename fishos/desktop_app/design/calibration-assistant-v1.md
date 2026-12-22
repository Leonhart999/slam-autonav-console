# 底盘标定助手界面设计 V1

本稿为界面评审稿，尚未接入实际标定功能。使用 Creative Production 工作流与内置 ImageGen 生成，参考当前 fanmao_bot 桌面客户端的布局与视觉风格。

![底盘标定助手设计稿](calibration-assistant-v1.png)

静态图中的按钮颜色仅为视觉示意；实现时必须按下述状态约定控制禁用。采集结束后前进/后退不可用，未勾选测量确认时写入按钮不可用。误差建议使用中性色或琥珀色，红色优先留给停车操作。

## 页面入口与布局

入口为「运行诊断 → 底盘标定」，与「设备诊断」「运行环境」并列，不新增侧栏入口。沿用固定侧栏、顶部停车按钮、底部状态栏。

- 顶部：准备检查 → 采集数据 → 实际测量 → 参数建议 → 复测验证。
- 左栏：直线距离、旋转角度、直线偏移三个项目；连接、里程计、导航互斥、静止状态；当前参数与高级参数入口。
- 中栏：本次相对起点的轨迹、累计距离/角度、耗时与手动控制。
- 右栏：人工测量输入、误差、建议参数、确认写入和重启/复测提示。
- 底部：历史测试表，展示原参数与复测结果。

## 操作约定

人工控制、助手记录。先标记起点，开始采集后按住方向按钮移动，松开停车；结束采集须先停车并确认静止。采集结束后禁用方向控制，重新采集才能再次启用。实际测量在停车后填写，计算与参数写入不在运动中执行。

采集期间不能写入参数；参数写入需要静止且采集结束，保留底盘现有读写条件。导航和建图应关闭。断线、里程计过期、切换页面或其他停车事件使当前采集中断，记录不能作为有效标定样本。

建议参数不会自动写入；经人工确认后写入并回读。运动学参数写入后必须手动重启底盘，随后复测，不能仅凭参数回读宣称标定成功。保留原参数和测试记录，允许明确恢复原参数。

旋转图改用累计角度和方向圆盘；角度需连续展开，不能将一圈的起终点角度差作为累计角度。直线偏移仅记录与提示，第一版不根据偏移自动修改 PID 或左右轮参数。

## 图稿说明

设计图选择「直线距离采集已结束，等待确认写入」状态，含示例数据标识。1.050 m、1.000 m、65 mm、180 mm、62 mm 等全部为演示值，不代表当前小车实测值。轮径建议按当前底盘服务的整数精度展示，重启后需复测。

宽窗口采用三栏；窄窗口保留测试与停车操作的可见性，测量和建议区可在下方排列。图稿展示主要状态，不意味着所有状态都同时可操作。

## 生成提示词

以下为内置 ImageGen 的原始生成提示词：

```text
Use case: ui-mockup. Create one high fidelity desktop UI design mockup for fanmao_bot chassis calibration assistant, Chinese language, landscape 1440x960 screenshot. Input image is STYLE REFERENCE only: retain its exact sober industrial desktop design language, dark charcoal 176px fixed sidebar with cat administrator logo and fanmao_bot brand, light slate workspace, thin blue-grey borders, compact rectangular controls with 4px corners, white panels, blue primary actions, simple line icons. No website hero, big decorative headings, floating marketing cards, gradients, neon or 3D effects. Full usable desktop frame, straight frontal screenshot, no perspective, no outside mockup decoration.
Sidebar Chinese labels: 工作台, 设备与遥控, SLAM 建图, 区域管理, 任务中心, 运行诊断 (selected in blue), 应用设置 bottom; footer Ubuntu · v0.4.0.
Top main header 运行诊断, right small battery 电池 12.0 V, connected green 设备数据在线, ALWAYS visible outlined red 停车 button. Under header compact subtabs 设备诊断 | 运行环境 | 底盘标定 (active).
Next compact heading 底盘标定助手 and small subtitle 人工控制 · 实测校准; small neutral badge 示例数据. A five-step progress strip: 1 准备检查, 2 采集数据, 3 实际测量 (current blue), 4 参数建议, 5 复测验证. Selected design state: one completed manually controlled straight-line trial, robot stopped; external measured distance filled; suggested wheel diameter waiting for a deliberate confirmed write. Never imply current moving robot and active write simultaneously.
Below, tightly packed three-column workspace using available width with 12px gutters: left 210px, central flexible about560px, right320px. LEFT titled 标定项目, stacked compact test choices: 直线距离 (selected), 旋转角度, 直线偏移. Lower preflight status rows 底盘已连接, 里程计正常, 导航已关闭, 小车已静止 with green checks. Instruction box 操作说明: 标记起点，按住前进；停车后测量实际距离。 Basic parameter snapshot 轮径 65 mm, 轮距 180 mm. Link 高级参数.
CENTER white panel titled 测试轨迹, right pill 采集已结束. A large flat slate plot with fine metric grid, x and y axes, origin 起点 at bottom center, slender blue essentially straight trajectory upwards to a small top-view green two-wheel chassis icon tagged 终点, marked 0m,0.5m,1.0m. Small subtle dashed grey ideal centerline, no geographic map. Under plot single strip three readable figures 里程计距离 1.050 m, 耗时 21.4 s, 横向偏移 0.01 m. Below compact manual driving strip titled 手动控制, 0.05 m/s speed field, direction buttons 前进, 后退, with red central 停车 button; small note 按住移动，松开停车. Separate disabled outlined 结束采集 button and enabled outlined 重新采集 button. There must be no autonomous 开始直行 button.
RIGHT panel titled 实际测量与建议. Distance field 实际距离 (m) value 1.000, note 使用卷尺测量起点到终点. Comparison rows: 里程计 1.050 m, 实测 1.000 m, 距离误差 +5.0%. A concise recommendation bordered light-blue section: 推荐轮径, large 62 mm, 从 65 mm 调整; note 按固件整数精度取整，需复测. Show a human confirmation checkbox 我已确认测量值, a primary button 确认写入轮径. Amber low emphasis notice 写入后需手动重启底盘，再复测. No green 'precision guaranteed' or fabricated success claims. Small note 建议值仅供校准，未自动写入.
BOTTOM full-width short panel 历史测试, compact table rows with column headings 项目, 实测, 里程计, 误差, 参数; one row 直线距离 | 1.000 m | 1.050 m | +5.0% | 65 mm. Right small 查看记录. Docked bottom global statusbar 设备已连接 · 里程计20Hz · 标定模式 · 已停车. All numerical data illustrative and clearly labeled by 示例数据. Typography crisp readable simplified Chinese, excellent spacing and visual hierarchy, restrained green used for health, amber for restart, red only parking. One coherent polished implementable interface, no collage.
```
