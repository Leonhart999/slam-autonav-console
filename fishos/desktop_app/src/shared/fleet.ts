import type { ParkingPose, Point } from './regions'
import type { MapFrame } from './mapping'

export type FleetMode = 'simulated' | 'real'
export interface FleetVehicle {
  id: string
  name: string
  mode: FleetMode
  domainId: number
  agentPort: number
  lidarPort: number
  robotIp: string
  lidarIp: string
  workspace: string
}
export interface FleetStation {
  id: string
  name: string
  pose: ParkingPose
}
export interface FleetResource {
  id: string
  name: string
  polygon: Point[]
}
export interface FleetMap {
  path: string
  mapRevision: string
  revision: string
  frame?: MapFrame
  resourceOptions?: FleetResource[]
}
export type FleetStep =
  | { id: string; name: string; kind: 'navigate'; stationId: string }
  | { id: string; name: string; kind: 'wait'; seconds: number }
  | { id: string; name: string; kind: 'confirm' }
  | { id: string; name: string; kind: 'emit' | 'await'; signal: string }
  | { id: string; name: string; kind: 'acquire' | 'release'; resourceId: string }
export interface FleetLane {
  id: string
  name: string
  vehicleId: string
  steps: FleetStep[]
}
export interface FleetPlan {
  id: string
  name: string
  mode: FleetMode
  lanes: FleetLane[]
  timeout: number
}
export type FleetRunStatus =
  'queued' | 'running' | 'paused' | 'succeeded' | 'cancelled' | 'failed' | 'interrupted'
export interface FleetLaneRun {
  laneId: string
  vehicleId: string
  cursor: number
  phase: 'ready' | 'navigating' | 'waiting' | 'confirm' | 'done' | 'stopping'
  message: string
  taskId: string | null
  stepStartedAt: number | null
  remaining: number | null
}
export interface FleetRun {
  id: string
  name: string
  plan: FleetPlan
  map: FleetMap | null
  stations: FleetStation[]
  status: FleetRunStatus
  priority: number
  createdAt: number
  startedAt: number | null
  endedAt: number | null
  message: string
  lanes: FleetLaneRun[]
  signals: string[]
}
export interface FleetLease {
  resourceId: string
  runId: string
  laneId: string
  vehicleId: string
  uncertain: boolean
}
export interface FleetEvent {
  id: string
  runId: string
  at: number
  from: string
  to: string
  message: string
}
export interface FleetRuntime {
  id: string
  /** Whether the backend session is connected. */
  connected: boolean
  ready: boolean
  pose: ParkingPose | null
  battery: number | null
  message: string
  /** Verified hardware status for a real vehicle. */
  deviceStatus?: 'waiting' | 'online' | 'failed'
  sessionActive?: boolean
  canConfirm?: boolean
  scanPoints?: Point[]
}
export interface FleetState {
  version: 1
  mode: FleetMode
  enabled: boolean
  error: string
  vehicles: FleetVehicle[]
  map: FleetMap | null
  stations: FleetStation[]
  resources: FleetResource[]
  plans: FleetPlan[]
  runs: FleetRun[]
  leases: FleetLease[]
  events: FleetEvent[]
  runtime: FleetRuntime[]
}
export type FleetCommand =
  | { type: 'switch-mode'; mode: FleetMode }
  | { type: 'sim-connect-all' | 'sim-disconnect-all' }
  | { type: 'sim-place'; id: string; stationId: string }
  | { type: 'demo' }
  | { type: 'clear-demo' }
  | { type: 'vehicle-save'; vehicle: FleetVehicle }
  | { type: 'vehicle-remove'; id: string }
  | { type: 'connect' | 'disconnect'; id: string }
  | { type: 'prepare'; id: string; pose: ParkingPose }
  | { type: 'localize-confirm'; id: string }
  | { type: 'navigation-stop'; id: string }
  | { type: 'resources-set'; ids: string[] }
  | { type: 'plan-save'; plan: FleetPlan }
  | { type: 'plan-remove'; id: string }
  | { type: 'enqueue'; planId: string; priority: number }
  | { type: 'dispatch'; enabled: boolean }
  | { type: 'run'; id: string; action: 'pause' | 'resume' | 'cancel' }
  | { type: 'confirm'; runId: string; laneId: string; stepId: string }
  | { type: 'release'; resourceId: string; acknowledged: boolean }
  | { type: 'stop-all' }
export const fleetTerminal = new Set<FleetRunStatus>([
  'succeeded',
  'cancelled',
  'failed',
  'interrupted',
])
export const fleetStatusText: Record<FleetRunStatus, string> = {
  queued: '排队中',
  running: '运行中',
  paused: '已暂停',
  succeeded: '已完成',
  cancelled: '已取消',
  failed: '失败',
  interrupted: '已中断',
}
export const fleetStepText: Record<FleetStep['kind'], string> = {
  navigate: '导航到站',
  wait: '停留等待',
  confirm: '人工确认',
  emit: '发送事件',
  await: '等待事件',
  acquire: '申请区域',
  release: '释放区域',
}
