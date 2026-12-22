// 割草机器人仿真接口类型（robot_console/mower_service.py、mower_ros.py 返回的数据）
import type { StackInfo } from '@/types'

export interface MowerPose {
  x: number
  y: number
  yaw: number
  linear: number
  angular: number
}

export interface MowerMissionStatus {
  task_id: string
  lawn_id: string
  state: string
  message: string
  current_segment: number
  total_segments: number
  coverage_ratio: number
  battery_percentage: number
  pause_count: number
  return_count: number
  navigation_backend: string
  navigation_state: string
  replan_count: number
  recovery_count: number
  obstacle_stop_count: number
  blocked_duration: number
  skipped_segment_count: number
  blade_requested: boolean
}

export interface MowerNavigationStatus {
  backend: string
  state: string
  message: string
  replan_count: number
  recovery_count: number
  obstacle_stop_count: number
  blocked_duration: number
  dynamic_obstacle_count: number
  active_obstacle_id: string
}

export interface MowerSafetyStatus {
  safe: boolean
  latched: boolean
  emergency_stop: boolean
  bumper: boolean
  lifted: boolean
  tilted: boolean
  out_of_bounds: boolean
  charging: boolean
  command_timed_out: boolean
  blade_enabled: boolean
  stop_reason: string
}

export interface MowerProximityStatus {
  state: string
  source: string
  front_distance: number | null
  rear_distance: number | null
  left_distance: number | null
  right_distance: number | null
  speed_limit: number
  lidar_fresh: boolean
  ultrasonic_front_fresh: boolean
  ultrasonic_left_fresh: boolean
  ultrasonic_right_fresh: boolean
  ultrasonic_rear_fresh: boolean
  reason: string
}

export interface MowerCoverageStatus {
  coverage_ratio: number
  missed_ratio: number
  repeated_coverage_ratio: number
  total_mowable_area: number
  covered_area: number
  total_mowable_cells: number
  covered_cells: number
  repeated_cells: number
  excluded_cells: number
}

export interface MowerMetrics {
  task_id: string
  lawn_id: string
  software_version: string
  final_state: string
  started_at: string
  ended_at: string
  duration_sec: number
  traveled_distance: number
  blade_work_time: number
  initial_battery: number
  final_battery: number
  energy_consumed: number
  coverage_ratio: number
  missed_ratio: number
  repeated_coverage_ratio: number
  pause_count: number
  return_count: number
  replan_count: number
  recovery_count: number
  obstacle_stop_count: number
  skipped_segment_count: number
  blocked_duration: number
  stop_reason: string
  json_report_path: string
  markdown_report_path: string
}

export interface MowerHardwareStatus {
  product_profile: string
  model_name: string
  drive_type: string
  localization_mode: string
  rtk_fix: string
  waterproof_rating: string
  body_length: number
  body_width: number
  body_height: number
  mass_kg: number
  cutting_width: number
  maximum_speed: number
  maximum_slope_degrees: number
  battery_voltage: number
  battery_capacity_ah: number
  battery_energy_wh: number
  all_wheel_drive: boolean
  rear_wheel_steering: boolean
  stereo_camera: boolean
  rtk_enabled: boolean
  lidar_enabled: boolean
  ultrasonic_enabled: boolean
  kinematic_approximation: boolean
}

export interface MowerObstacle {
  obstacle_id: string
  x: number
  y: number
  radius: number
  velocity_x: number
  velocity_y: number
  active: boolean
}

export interface MowerLocalizationFault {
  mode: string
  drift_x: number
  drift_y: number
  drift_yaw: number
  offset_x: number
  offset_y: number
  offset_yaw: number
  message: string
}

export interface MowerPerceptionFault {
  mode: string
  phantom_x: number
  phantom_y: number
  phantom_radius: number
  message: string
}

export interface MowerVoiceStatus {
  enabled: boolean
  state: string
  backend: string
  current_event_id: string
  queue_size: number
  played_count: number
  dropped_count: number
  last_error: string
}

export interface MowerVoiceEvent {
  time: number
  event_id: string
  category: string
  priority: number
  text: string
}

export interface MowerBattery {
  percentage: number
  voltage: number
  current: number
  charging: boolean
  status: number
}

export interface MowerRtk {
  status: number
  status_name: string
  latitude: number | null
  longitude: number | null
  altitude: number | null
}

export interface MowerConsoleMissionResult {
  success: boolean
  final_state: string
  final_coverage_ratio: number
  duration_sec: number
  traveled_distance: number
  return_count: number
  replan_count: number
  recovery_count: number
  obstacle_stop_count: number
  skipped_segment_count: number
  blocked_duration: number
  json_report_path: string
  markdown_report_path: string
  message: string
}

export interface MowerConsoleMission {
  state: string
  accepted_at?: number
  finished_at?: number
  cancel_requested?: boolean
  feedback?: {
    state: string
    coverage_ratio: number
    battery_percentage: number
    current_segment: number
    total_segments: number
    pause_count: number
    return_count: number
    replan_count: number
    recovery_count: number
    obstacle_stop_count: number
    blocked_duration: number
  } | null
  result?: MowerConsoleMissionResult | null
}

export interface MowerGrid {
  width: number
  height: number
  resolution: number
  origin: [number, number]
  data: number[]
}

export interface MowerBridgeState {
  mission: MowerMissionStatus | null
  navigation: MowerNavigationStatus | null
  safety: MowerSafetyStatus | null
  proximity: MowerProximityStatus | null
  coverage: MowerCoverageStatus | null
  metrics: MowerMetrics | null
  hardware: MowerHardwareStatus | null
  voice_status: MowerVoiceStatus | null
  odom: MowerPose | null
  ground_truth: MowerPose | null
  battery: MowerBattery | null
  rtk: MowerRtk | null
  obstacles: MowerObstacle[]
  localization_fault: MowerLocalizationFault | null
  perception_fault: MowerPerceptionFault | null
  contact: boolean
  voice_events: MowerVoiceEvent[]
  mission_plan: number[][]
  coverage_plan: number[][]
  grid?: MowerGrid | null
  nodes: string[]
  ages: Record<string, number>
  rates: Record<string, number>
  console_mission: MowerConsoleMission | null
}

export interface MowerWindowStatus {
  active: boolean
  preset: string | null
  duration: number
  remaining: number
  state: string
  last_preset: string | null
  last_state: string
  recovery_errors: string[]
}

export interface MowerAuditEntry {
  time: number
  action: string
  target: string
  ok: boolean
  message: string
}

export interface MowerMapConfig {
  min_x: number
  min_y: number
  max_x: number
  max_y: number
  dock_x: number
  dock_y: number
  exclusions: { x: number; y: number; radius: number }[]
}

export interface MowerJobProgress {
  done: number
  total: number
  phase: string
}

export interface MowerJobRun {
  scenario_id: string
  name?: string
  passed: boolean
  final_state: string | null
  coverage_ratio: number
  duration_sec: number
  traveled_distance?: number
  contact_count: number
  return_count?: number
  replan_count?: number
  recovery_count?: number
  obstacle_stop_count?: number
  message: string
  exit_code?: number | null
  error?: string | null
  index?: number
  round?: number
  files?: Record<string, string>
  result?: Record<string, unknown>
  mission_states?: string[]
  voice_events?: string[]
  missing_voice_events?: string[]
  missing_mission_states?: string[]
  custom?: boolean
  generated_file?: string
  stdout_tail?: string[]
}

export interface MowerJobSummary {
  id: string
  kind: 'scenario' | 'abnormal' | 'reliability' | 'stress' | 'performance' | string
  title: string
  state: 'running' | 'succeeded' | 'failed' | 'canceled'
  started_at: number
  finished_at: number | null
  progress: MowerJobProgress
  summary: Record<string, any>
  error: string | null
  params: Record<string, any>
  files: string[]
  run_count: number
}

export interface MowerJob extends MowerJobSummary {
  runs: MowerJobRun[]
  log: string[]
}

export interface MowerStatus {
  enabled: boolean
  workspace: string
  install_ready: boolean
  scenarios_ready: boolean
  ros_domain_id: number
  stack_name: string
  stack: StackInfo | null
  running: boolean
  models: string[]
  backends: string[]
  default_model: string
  default_backend: string
  map: MowerMapConfig
  bridge: MowerBridgeState | null
  bridge_error: { code: string; params: Record<string, string | number> } | null
  window: MowerWindowStatus
  window_presets: { id: string; default_duration: number }[]
  job: MowerJobSummary | null
  latest_job: MowerJobSummary | null
  jobs_count: number
  audit: MowerAuditEntry[]
  fault_types: string[]
  stress_kinds: string[]
}

export interface MowerMapSnapshot {
  grid: MowerGrid | null
  mission_plan: number[][]
  coverage_plan: number[][]
  obstacles: MowerObstacle[]
  odom: MowerPose | null
  ground_truth: MowerPose | null
}

export interface MowerScenario {
  id: string
  file: string
  relative: string
  abnormal: boolean
  custom?: boolean
  description: string
  timeout_sec: number
  initial_battery: number
  goal: Record<string, any>
  expected: Record<string, any>
  events: { at_sec: number; type: string }[]
  event_count: number
}

export interface MowerJobsResponse {
  jobs: MowerJobSummary[]
  active: string | null
}
