# 版本更新规则

本文规定 `examples/warehouse_robot_ws` 的统一版本号、更新日志和发布流程。
从 `0.2.0` 开始，后续更新必须遵循本规则。

## 1. 版本范围与唯一基线

- 工作空间采用统一版本，当前 13 个 ROS 2 包以及后续新增包不单独发布不同版本。
- 根目录 [VERSION](VERSION) 是当前工作空间版本的唯一基线。
- 所有 `src/*/package.xml` 的 `<version>` 必须与 `VERSION` 相同。
- 所有 Python 包 `src/*/setup.py` 的 `version` 必须与 `VERSION` 相同。
- Git 发布标签使用 `warehouse-robot-vMAJOR.MINOR.PATCH`，例如
  `warehouse-robot-v0.2.0`。
- 正式版本必须是三个非负整数组成的 `MAJOR.MINOR.PATCH`，不使用前导零。

## 2. 版本号规则

版本号遵循语义化版本思想：

| 变化类型 | 版本变化 | 示例 |
| --- | --- | --- |
| 不兼容接口、配置、场景语义或数据格式变化 | `MAJOR`；在 `0.x` 阶段提升 `MINOR` | `0.2.0 → 0.3.0` |
| 向后兼容的新功能、新 Topic/Service/Action、新场景 | `MINOR` | `0.2.0 → 0.3.0` |
| 向后兼容的缺陷修复、性能优化或文档修正 | `PATCH` | `0.2.0 → 0.2.1` |

补充约束：

- 同一发布同时包含多种变化时，使用最高等级。
- 只要改变了对外 ROS 接口字段、名称、QoS、默认行为或场景期望，就不能仅
  作为文档修正发布。
- `1.0.0` 表示接口、运行方式和教学范围进入稳定承诺；在此之前允许用
  `0.MINOR.PATCH` 快速演进，但不兼容变化必须在 CHANGELOG 中明确标注。
- 未形成正式发布的开发内容记录在 `CHANGELOG.md` 的 `[Unreleased]` 下，
  不提前修改正式版本号。

## 3. CHANGELOG 编写规则

每项用户可见变化都必须在 [CHANGELOG.md](CHANGELOG.md) 中记录，并根据实际
情况放入以下分类：

- `新增`：新功能、新接口、新场景或新工具。
- `变更`：现有行为、默认值、配置、依赖或文档结构变化。
- `修复`：缺陷修复和回归修复。
- `移除`：删除的功能、接口或兼容层。
- `安全`：会影响安全状态、权限或风险边界的变化。

条目应描述对使用者的影响，不写“修改若干代码”一类无法验收的内容。正式
发布时，将 `[Unreleased]` 内容移动到 `## [X.Y.Z] - YYYY-MM-DD`，然后重新
保留空的 `[Unreleased]` 区域。

## 4. 标准发布流程

1. 在开发期间持续维护 `CHANGELOG.md` 的 `[Unreleased]`。
2. 根据第 2 节选择下一个版本号，并确认是否存在不兼容变化。
3. 更新 `VERSION`、全部 `package.xml` 和全部 Python `setup.py`。
4. 更新 README 的当前版本，以及受影响的功能、地图、场景和接口文档。
5. 执行版本一致性检查：

   ```bash
   python3 scripts/check_version.py
   ```

6. 执行构建与测试：

   ```bash
   source /opt/ros/humble/setup.bash
   colcon build --symlink-install
   source install/setup.bash
   colcon test
   colcon test-result --verbose
   ```

7. 将 `[Unreleased]` 内容归档到带日期的正式版本章节，并再次检查文档链接。
8. 提交信息使用 `release: warehouse robot vX.Y.Z`；合并后创建
   `warehouse-robot-vX.Y.Z` 标签。提交和标签由发布负责人执行。

## 5. 发布门禁

正式版本必须同时满足：

- `scripts/check_version.py` 通过。
- 工作空间全部 ROS 2 包构建成功。
- 自动化测试无错误、无失败。
- 新增或变更接口已在 README 和 CHANGELOG 中记录。
- 场景变化具有确定性测试或已记录的端到端验证证据。
- 已知限制和不兼容变化已明确说明。

未满足以上条件的内容只能保留在 `[Unreleased]`，不得创建正式版本标签。
