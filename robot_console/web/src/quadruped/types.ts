// 四足机器狗仿真前端类型定义
export interface QuadrupedOdom {
  x: number
  y: number
  z: number
  yaw: number
  linear_x: number
  linear_y: number
  angular_z: number
}

export interface QuadrupedContacts {
  front_left: boolean
  front_right: boolean
  rear_left: boolean
  rear_right: boolean
  forces: {
    front_left: number
    front_right: number
    rear_left: number
    rear_right: number
  }
}

export interface QuadrupedRobotState {
  state_name: string
  gait_name: string
  command_active: boolean
  linear_x: number
  angular_z: number
  error_code: number
  detail: string
}

export interface QuadrupedSafetyState {
  mode: number
  mode_name: string
  command_enabled: boolean
  stop_latched: boolean
  rejected_command_count: number
  reason: string
}

export interface QuadrupedEstimationState {
  state: number
  state_name: string
  roll_deg: number
  pitch_deg: number
  contact_count: number
  reason: string
}

export interface QuadrupedPerceptionState {
  state: number
  state_name: string
  terrain_class: string
  map_age_seconds: number
  hole_ratio: number
  height_std_dev_m: number
  sync_error_ms: number
  blind_mode: boolean
  safe_to_traverse: boolean
  reason: string
}

export interface QuadrupedFootholdLeg {
  leg: string
  x: number
  y: number
  z: number
  safe: boolean
}

export interface QuadrupedFootholdPlan {
  terrain_class: string
  all_safe: boolean
  reason: string
  legs: QuadrupedFootholdLeg[]
}

export interface QuadrupedPowerState {
  state: number
  state_name: string
  soc_percent: number
  voltage_v: number
  current_a: number
  temperature_c: number
  power_w: number
  estimated_runtime_minutes: number
  estimated_range_km: number
  speed_limit_ratio: number
  return_home_required: boolean
  charging: boolean
  safe_to_operate: boolean
  reason: string
}

export interface QuadrupedEnergyMetrics {
  dynamic_mode: boolean
  estimation_source: string
  instantaneous_power_w: number
  average_power_w: number
  peak_power_w: number
  consumed_energy_wh: number
  usable_capacity_wh: number
  equivalent_runtime_minutes: number
  actual_runtime_minutes: number
  equivalent_distance_m: number
  actual_distance_m: number
  energy_per_km_wh: number
  projected_runtime_minutes: number
  projected_range_km: number
  state_of_health: number
  time_scale: number
}

export interface QuadrupedSensorHealth {
  state: number
  state_name: string
  imu_drift_deg: number
  position_drift_m: number
  velocity_bias_mps: number
  estimator_residual: number
  estimator_latency_ms: number
  stuck_encoder_count: number
  rejected_outlier_count: number
  imu_stream_fresh: boolean
  finite_estimate: boolean
  safe_to_operate: boolean
  reset_required: boolean
  active_fault: string
  reason: string
}

export interface QuadrupedActiveFault {
  active: boolean
  fault_type: string
  value: number
  duration?: number
  remaining: number
}

export interface QuadrupedBridgeState {
  odom: QuadrupedOdom | null
  joints: Record<string, number>
  joint_velocities: Record<string, number>
  contacts: QuadrupedContacts | null
  robot: QuadrupedRobotState | null
  safety: QuadrupedSafetyState | null
  estimation: QuadrupedEstimationState | null
  perception: QuadrupedPerceptionState | null
  footholds: QuadrupedFootholdPlan | null
  power: QuadrupedPowerState | null
  energy: QuadrupedEnergyMetrics | null
  sensor_health: QuadrupedSensorHealth | null
  control_metrics: Record<string, unknown> | null
  actuator: Record<string, unknown> | null
  communication: Record<string, unknown> | null
  hmi: Record<string, unknown> | null
  reliability: Record<string, unknown> | null
  active_fault: QuadrupedActiveFault | null
  nodes: string[]
  ages: Record<string, number>
  rates: Record<string, number>
  trail: [number, number][]
  bridge_started: boolean
  lite_mode: boolean
  bridge_error: string | null
}

export interface QuadrupedMissionState {
  status: string
  preset: string | null
  gait: string
  linear_x: number
  angular_z: number
  duration: number
  elapsed: number
  progress: number
  terrain?: string
  message: string
}

export interface QuadrupedWindowState {
  active: boolean
  preset?: string
  duration?: number
  remaining?: number
}

export interface QuadrupedAuditItem {
  time: number
  action: string
  detail: string
}

export interface QuadrupedStackInfo {
  name: string
  label?: string | Record<string, string>
  description?: string | Record<string, string>
  cmd?: string
  state: string
  preset?: string | null
  origin?: string | null
  started_at?: number | null
  uptime?: number | null
  exit_code?: number | null
  messages?: Record<string, unknown>[]
  last_stop?: Record<string, unknown> | null
  page_only?: boolean
}

export interface QuadrupedStatus {
  enabled: boolean
  running: boolean
  stack?: QuadrupedStackInfo | null
  backend: 'full' | 'lite'
  backends: string[]
  model: 'unitree_go2' | 'unitree_go2_w' | 'go2_edu' | 'generic_quadruped'
  models: string[]
  terrain: string
  endurance_preset: string
  domain_id: number
  workspace: string
  bridge_started: boolean
  bridge_error: string | null
  console_rss_mb: number
  window: QuadrupedWindowState
  mission: QuadrupedMissionState
  active_job_id: string | null
  state: QuadrupedBridgeState | null
  audit: QuadrupedAuditItem[]
}

export interface QuadrupedTerrainStep {
  x: number
  y: number
  z: number
  w: number
  h: number
  d: number
}

export interface QuadrupedTerrainZone {
  id: string
  kind: string
  name: string
  x: number
  y: number
  z: number
  w: number
  h: number
  thickness: number
  pitch_rad?: number
  mu?: number
  steps?: QuadrupedTerrainStep[]
  entry?: { x: number; y: number; yaw: number }
}

export interface QuadrupedTerrainLayout {
  width: number
  height: number
  zones: QuadrupedTerrainZone[]
}

export interface QuadrupedMapSnapshot {
  layout: QuadrupedTerrainLayout
  model: string
  terrain: string
  obstacle_x: number
  occlusion_ratio: number
  odom: QuadrupedOdom | null
  joints: Record<string, number>
  contacts: QuadrupedContacts | null
  robot: QuadrupedRobotState | null
  safety: QuadrupedSafetyState | null
  estimation: QuadrupedEstimationState | null
  perception: QuadrupedPerceptionState | null
  footholds: QuadrupedFootholdPlan | null
  power: QuadrupedPowerState | null
  energy: QuadrupedEnergyMetrics | null
  sensor_health: QuadrupedSensorHealth | null
  active_fault: QuadrupedActiveFault | null
  trail: [number, number][]
}

export interface QuadrupedScenario {
  id: string
  name: string
  kind: string
  source_case_id: string
  fault_type: string
  terrain: string
  path: string
}

export interface QuadrupedJob {
  id: string
  kind: string
  title: string
  status: string
  params: Record<string, unknown>
  created_at: number
  finished_at: number | null
  duration_s: number
  progress: number
  passed: boolean | null
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  summary: Record<string, any>
  logs: string[]
  evidence: Record<string, string>
}

export interface QuadrupedJobsResponse {
  jobs: QuadrupedJob[]
  active_job_id: string | null
}
