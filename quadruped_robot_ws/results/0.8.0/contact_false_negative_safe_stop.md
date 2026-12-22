# 四足机器人 0.8.0 场景报告：contact_false_negative_safe_stop

- 关联用例：`FI-006`
- 结果：**PASS**
- 失败原因：无

## 指标

- sensor_health_state: `UNSAFE`
- imu_gyro_bias_dps: `0.08`
- imu_drift_deg: `0.3`
- imu_temperature_drift_deg: `0.8`
- imu_saturation_frames: `0`
- imu_jitter_ratio: `0.03`
- imu_max_interval_ratio: `1.15`
- imu_resonance_peak_ratio: `2.0`
- encoder_zero_max_error_deg: `0.2`
- encoder_zero_std_deg: `0.08`
- encoder_repeatability_std_deg: `0.05`
- stuck_encoder_count: `0`
- contact_false_positive_ratio: `0.01`
- contact_false_negative_ratio: `1.0`
- contact_delay_ms: `8.0`
- contact_chatter_count: `0`
- position_drift_m: `0.03`
- velocity_bias_mps: `0.008`
- estimator_residual: `0.08`
- estimator_covariance: `0.02`
- estimator_latency_ms: `12.0`
- rejected_outlier_count: `0`
- imu_stream_fresh: `True`
- finite_estimate: `True`
- safe_to_operate: `False`
- reset_required: `False`
- active_fault: `contact_false_negative`
- safety_mode: `SAFE_STOP`
