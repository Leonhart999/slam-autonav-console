// 仓储移动机器人仿真接口类型（与 /api/warehouse/* 后端返回保持一致）

export interface WarehousePose {
  x: number
  y: number
  yaw: number
  linear: number
  angular: number
}

export interface WarehouseBattery {
  percentage: number
  voltage: number | null
}

export interface WarehouseMission {
  mission_id: string
  state: number
  state_label: string
  stage: string
  progress: number
  error_code: number
  error_message: string
  retry_count: number
  x: number
  y: number
  theta: number
}

export interface WarehouseSafety {
  command_allowed: boolean
  latched: boolean
  reason: string
  emergency_stop: boolean
  bumper_pressed: boolean
  localization_required: boolean
  scan_age_sec: number
  odom_age_sec: number
  battery_age_sec: number
  localization_age_sec: number
}

export interface WarehouseLocalization {
  localized: boolean
  state: number
  state_label: string
  position_variance: number
  yaw_variance: number
  data_age_sec: number
  map_id: string
  map_checksum: string
}

export interface WarehouseHardware {
  mode: number
  mode_label: string
  profile_name: string
  ready: boolean
  capabilities: string[]
  missing_requirements: string[]
  error_code: string
  error_message: string
}

export interface WarehouseRecovery {
  state: number
  state_label: string
  mission_id: string
  stage: string
  strategy: string
  attempt: number
  maximum_attempts: number
  trigger_error_code: number
  reason: string
}

export interface WarehouseFault {
  fault_type: string
  value: number
  active: boolean
}

export interface WarehouseTransportFault {
  target: string
  fault_type: string
  active: boolean
  value: number
  duration_sec: number
  remaining_sec: number
  seed: number
  received_count: number
  forwarded_count: number
  dropped_count: number
  duplicated_count: number
}

export interface WarehouseMetrics {
  mission_id: string
  final_state: string
  error_code: number
  duration_sec: number
  distance_m: number
  safety_event_count: number
  retry_count: number
  scenario_name: string
  recovery_count: number
  transport_dropped_count: number
}

export interface WarehouseActor {
  id: number
  kind: 'forklift' | 'pedestrian'
  x: number
  y: number
  yaw: number
  radius: number
  name: string
}

export interface WarehouseConsoleMission {
  active: boolean
  feedback: { stage: string; progress: number; x: number; y: number } | null
  result: { success: boolean; final_state: string; message: string } | null
  stamp: number | null
}

export interface WarehouseBridgeSnapshot {
  odom: WarehousePose | null
  ground_truth: WarehousePose | null
  battery: WarehouseBattery | null
  mission: WarehouseMission | null
  safety: WarehouseSafety | null
  localization: WarehouseLocalization | null
  hardware: WarehouseHardware | null
  recovery: WarehouseRecovery | null
  fault: WarehouseFault | null
  transport_fault: WarehouseTransportFault | null
  metrics: WarehouseMetrics | null
  system_metrics: {
    node_name: string
    process_cpu_sec: number
    resident_memory_mib: number
    publish_frequency_hz: number
  } | null
  scenario_name: string
  dynamic_obstacle_enabled: boolean
  collision_count: number
  actors: WarehouseActor[]
  nodes: string[]
  ages: Record<string, number>
  rates: Record<string, number>
  console_mission: WarehouseConsoleMission | null
}

export interface WarehouseShelf {
  id: string
  x: number
  y: number
  width: number
  height: number
}

export interface WarehouseStation {
  id: string
  kind: 'charger' | 'receiving' | 'pickup' | 'dropoff' | 'buffer'
  name: string
  x: number
  y: number
}

export interface WarehouseMapLayout {
  origin_x: number
  origin_y: number
  width: number
  height: number
  resolution: number
  shelves: WarehouseShelf[]
  stations: WarehouseStation[]
  scenario_obstacles: Record<string, { x: number; y: number; width: number; height: number }[]>
}

export interface WarehouseMissionPose {
  x: number
  y: number
  theta: number
}

export interface WarehouseMissionPreset {
  pickup: WarehouseMissionPose
  dropoff: WarehouseMissionPose
  charger: WarehouseMissionPose
}

export interface WarehouseResources {
  warehouse_rss_mib: number
  warehouse_cpu_pct: number
  warehouse_procs: number
  system_mem_pct: number
  system_avail_gib: number
}

export interface WarehouseWindowStatus {
  active: boolean
  preset?: string
  duration?: number
  remaining?: number
}

export interface WarehouseAuditEntry {
  time: number
  action: string
  target: string
  ok: boolean
  message: string
}

export interface WarehouseEvidenceFile {
  name: string
  path: string
}

export interface WarehouseJobIteration {
  iteration: number
  passed: boolean
  final_state: string
  duration_sec: number
  collisions: number
  safety_latched: boolean
  safety_reason: string
  message: string
  reasons: string[]
  resources?: WarehouseResources
  rates?: Record<string, number>
  localization?: WarehouseLocalization | null
}

export interface WarehouseJobSummary {
  id: string
  kind: string
  title: string
  status: string
  params: Record<string, unknown>
  progress: number
  stage: string
  started_at: number
  finished_at: number | null
  duration_sec: number | null
  summary: Record<string, unknown>
  evidence: WarehouseEvidenceFile[]
  error: string | null
}

export interface WarehouseJob extends WarehouseJobSummary {
  iterations: WarehouseJobIteration[]
  logs: string[]
}

export interface WarehouseJobsResponse {
  active_id: string | null
  jobs: WarehouseJobSummary[]
}

export interface WarehouseScenario {
  id: string
  name: string
  description: string
  category: 'standard' | 'abnormal'
  warehouse_scenario: string
  fault: { fault_type: string; value?: number; duration_sec?: number } | null
  transport_fault: { target?: string; fault_type: string; value?: number; duration_sec?: number } | null
  mission: Record<string, unknown> | null
  expected: Record<string, unknown>
  path: string
}

export interface WarehouseStatus {
  enabled: boolean
  workspace: string
  install_ready: boolean
  scenarios_ready: boolean
  ros_domain_id: number
  backend: string
  backends: string[]
  default_backend: string
  default_scenario: string
  shift_scenarios: string[]
  business_faults: string[]
  transport_targets: string[]
  transport_faults: string[]
  abnormal_types: string[]
  stress_kinds: string[]
  mission_presets: Record<string, WarehouseMissionPreset>
  map: WarehouseMapLayout
  stack: Record<string, unknown> | null
  running: boolean
  bridge_active: boolean
  bridge: WarehouseBridgeSnapshot | null
  bridge_error: { code: string; params: Record<string, unknown> } | null
  resources: WarehouseResources
  window: WarehouseWindowStatus
  window_presets: { id: string; default_duration: number }[]
  job: WarehouseJob | null
  latest_job: WarehouseJobSummary | null
  jobs_count: number
  audit: WarehouseAuditEntry[]
}

export interface WarehouseMapSnapshot {
  odom: WarehousePose | null
  ground_truth: WarehousePose | null
  scan_points: number[][]
  global_path: number[][]
  local_path: number[][]
  trail: number[][]
  actors: WarehouseActor[]
  scenario_name: string
  dynamic_obstacle_enabled: boolean
  collision_count: number
  fault: WarehouseFault | null
  safety: WarehouseSafety | null
  mission: WarehouseMission | null
  localization: WarehouseLocalization | null
}
