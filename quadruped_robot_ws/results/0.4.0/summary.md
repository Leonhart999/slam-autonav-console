# 四足机器人 0.4.0 自动场景汇总

- 总数：56
- 通过：56
- 失败：0

| 场景 | 关联用例 | 结果 |
| --- | --- | --- |
| actuator_command_latency | TC-EXEC-011 | PASS |
| actuator_feedback_integrity | TC-EXEC-012 | PASS |
| actuator_overcurrent_protection | TC-EXEC-004/FI-021 | PASS |
| actuator_soft_limit | TC-EXEC-005 | PASS |
| actuator_thermal_derate | TC-EXEC-006/TC-EXEC-007 | PASS |
| actuator_torque_calibration | TC-EXEC-001 | PASS |
| command_timeout | TC-SAFE-005 | PASS |
| control_loop_jitter | TC-CTRL-001 | PASS |
| cross_slope_10 | TC-TERR-004 | PASS |
| emergency_stop | TC-MOT-013 | PASS |
| fall_detection | TC-STAB-008 | PASS |
| foothold_gap_avoidance | TC-GAIT-012 | PASS |
| friction_cone_margin | TC-CTRL-006 | PASS |
| gait_switch | TC-GAIT-004 | PASS |
| ground_force_balance | TC-CTRL-005 | PASS |
| host_realtime_latency | TC-CTRL-002 | PASS |
| illegal_transition | TC-BOOT-005 | PASS |
| imu_dropout | TC-CTRL-011 | PASS |
| joint_bus_disconnect | FI-019 | PASS |
| lateral_push_recovery | TC-STAB-001 | PASS |
| low_friction_safe_fail | TC-TERR-015 | PASS |
| mode_switch_smooth | TC-CTRL-009 | PASS |
| mpc_failure_fallback | TC-CTRL-004/FI-016 | PASS |
| mpc_timing | TC-CTRL-003 | PASS |
| nonfinite_command | TC-CTRL-010 | PASS |
| payload_traverse | TC-MOT-017 | PASS |
| perception_dark_surface | TC-PERC-007 | PASS |
| perception_flat_accuracy | TC-PERC-001 | PASS |
| perception_low_light_degrade | TC-PERC-005 | PASS |
| perception_map_refresh | TC-PERC-003 | PASS |
| perception_occlusion_degrade | TC-PERC-009 | PASS |
| perception_reflective_surface | TC-PERC-006 | PASS |
| perception_stale_safe_stop | FI-011 | PASS |
| perception_step_edge | TC-PERC-002 | PASS |
| perception_strong_light | TC-PERC-004 | PASS |
| perception_time_sync | TC-PERC-010 | PASS |
| perception_transparent_reject | TC-PERC-008 | PASS |
| quaternion_norm | TC-SENS-013 | PASS |
| rl_action_clamp | TC-CTRL-012 | PASS |
| slope_down_15 | TC-TERR-003 | PASS |
| slope_up_15 | TC-TERR-002 | PASS |
| soft_ground_walk | TC-TERR-013 | PASS |
| speed_tracking | TC-MOT-010 | PASS |
| stairs_down_standard | TC-TERR-006 | PASS |
| stairs_up_standard | TC-TERR-005 | PASS |
| stand_accuracy | TC-MOT-001 | PASS |
| startup_self_test | TC-BOOT-001 | PASS |
| state_transition | TC-BOOT-004 | PASS |
| step_boundary_safe_fail | TC-TERR-007 | PASS |
| terrain_flat_trot | TC-TERR-001 | PASS |
| terrain_flat_walk | TC-TERR-001 | PASS |
| torque_saturation_budget | TC-CTRL-008 | PASS |
| torque_tracking | TC-CTRL-007 | PASS |
| trot_pattern | TC-GAIT-001 | PASS |
| turn_left | TC-MOT-008 | PASS |
| walk_forward | TC-MOT-005 | PASS |
