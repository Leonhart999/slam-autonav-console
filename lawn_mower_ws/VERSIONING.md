# 版本更新规则

智能割草机工作空间采用统一语义版本。根目录 `VERSION` 是版本唯一基线，所有
`src/*/package.xml` 和 Python 包的 `src/*/setup.py` 必须使用相同版本。

## 版本选择

| 变化 | 版本变化 |
| --- | --- |
| 不兼容接口或场景语义变化 | `MAJOR`；在 `0.x` 阶段提升 `MINOR` |
| 向后兼容的新功能或新接口 | `MINOR` |
| 向后兼容的修复和文档修正 | `PATCH` |

发布标签使用 `lawn-mower-vMAJOR.MINOR.PATCH`。用户可见变化应记录在
`CHANGELOG.md`，未发布变化先放在 `[Unreleased]`。

## 发布检查

```bash
python3 scripts/check_version.py
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
colcon test --event-handlers console_direct+
colcon test-result --verbose
```

发布前还应完成至少一次无图形自主任务，确认任务报告可生成，并验证取消、
安全中止、低电续作和 Ctrl-C 干净退出。提交和发布标签由发布负责人创建。
