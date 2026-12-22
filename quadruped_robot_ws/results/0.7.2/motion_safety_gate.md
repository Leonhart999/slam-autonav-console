# 四足机器人 0.7.2 场景报告：motion_safety_gate

- 关联用例：`TC-SAFE-002/TC-BOOT-005`
- 结果：**PASS**
- 失败原因：无

## 指标

- walk_blocked_when_not_ready: `True`
- walk_allowed_when_ready: `True`
- stand_allowed_without_safety: `True`
- blocked_reason: `safety gate not READY: emergency stop latched`
- ready_reason: `safety gate ready`
- stand_reason: `non-motion transition allowed`
