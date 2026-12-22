# 四足机器人 0.7.0 场景报告：mpc_failure_fallback

- 关联用例：`TC-CTRL-004/FI-016`
- 结果：**PASS**
- 失败原因：无

## 指标

- control_state: `FALLBACK`
- loop_period_ms: `2.0`
- loop_p99_ms: `2.18608`
- loop_max_ms: `2.32`
- host_latency_us: `18.0`
- mpc_solve_time_ms: `3.0`
- mpc_budget_ms: `4.0`
- mpc_fallback: `True`
- vertical_force_error_ratio: `0.04`
- friction_utilization: `0.78`
- torque_tracking_error_ratio: `0.06`
- saturation_ratio: `0.04`
- continuous_saturation_ms: `90.0`
- mode_switch_torque_slew_nm_s: `120.0`
- command_clamped: `False`
- safe_to_execute: `True`
