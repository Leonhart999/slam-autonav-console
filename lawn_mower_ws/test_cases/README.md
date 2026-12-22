# 测试资产

`0.2.0` 的可执行 YAML 场景位于 [`../scenarios`](../scenarios)，由
`mower_tests scenario_runner` 执行，并在指定目录生成 JSON、Markdown 和
JUnit XML 证据。本目录保留给人工功能测试用例、版本验收记录和后续实机验收
资产。

当前自动化范围包括：

- 正常覆盖和最终返航。
- 圆形花坛禁区。
- 暂停与恢复。
- Action 取消。
- 低电返充和断点续作。
- 作业中抬起触发安全中止。
