// 实车控制的数据结构：与 fishos-main/desktop_app/src/shared/* 对应（设备桥接 JSON 保持 camelCase）。

export interface SensorState {
  fresh: boolean
  valid: boolean
  ageMs: number | null
  stampSkewMs?: number
  hz: number
}

export interface BatteryState {
  status: 'waiting' | 'live' | 'stale' | 'invalid' | 'absent' | 'ambiguous'
  voltage: number | null
  percentage: number | null
  powerStatus: number
  low?: boolean
  topic: string | null
  ageMs: number | null
  history?: { time: number; voltage: number; percentage: number | null }[]
}

export interface RobotConfig {
  workspace: string
  robotIp: string
  robotIpSource?: 'discovery' | 'config' | 'unknown'
  robotDiscoveryMessage?: string
  localIp: string
  lidarIp: string
  lidarIpSource: 'connection' | 'config' | 'unknown'
  cameraIp: string
  cameraIpSource: 'discovery' | 'config' | 'unknown'
  discovering: boolean
  discoveryMessage: string
  agentPort: number
  domainId: number
}

export interface ScanView {
  stampMs: number
  points: [number, number, boolean][]
  nearestIndex: number | null
}

export interface RobotState {
  bridge: 'starting' | 'ready' | 'error'
  connected: boolean
  battery?: BatteryState
  config: RobotConfig | null
  odom: SensorState
  scan: SensorState
  pose: { x: number; y: number; yaw: number; linear: number; angular: number } | null
  nearest: number | null
  scanFilter?: { enabled: boolean; ignoredPoints: number; rawNearest: number | null }
  scanView?: ScanView | null
  armed: boolean
  canArm: boolean
  blockReason: string
  stopReason: string
  command: { linear: number; angular: number }
  services: Record<'agent' | 'lidar', 'stopped' | 'owned' | 'external' | 'failed'>
  limits: { linear: number; angular: number; clearance: number }
  logs: { time: string; message: string }[]
  mapping: MappingState
  navigation: NavigationState
  incidents?: FaultIncidentSummary[]
  incidentError?: string
}

export interface DriveCommand {
  session: string
  sequence: number
  linear: number
  angular: number
  sentAt: number
}

export interface MapFrame {
  revision: number
  contentId: string
  width: number
  height: number
  resolution: number
  origin: { x: number; y: number; yaw: number }
  image: string
}

export interface SavedMap {
  name: string
  path: string
  savedAt: string
  contentId: string
}

export interface MappingState {
  status: 'idle' | 'starting' | 'running' | 'stopping' | 'stopped' | 'error'
  error: string
  unsaved: boolean
  saving: boolean
  hasMap: boolean
  mapFresh: boolean
  mapAgeMs: number | null
  pose: { x: number; y: number; yaw: number } | null
  mapsDirectory: string
  lastSaved: SavedMap | null
  startBlockReason: string
}

export type Point = [number, number]
export interface ParkingPose { x: number; y: number; yaw: number }

export interface Region {
  id: string
  name: string
  polygon: Point[]
  target: ParkingPose | null
  kind?: 'work' | 'keepout' | 'speed'
  speedPercent?: number
}

export interface MapEntry { path: string; name: string; modified: number }

export interface RegionDocument {
  path: string
  regionsPath: string
  mapRevision: string
  revision: string
  mapSignature: string
  frame: MapFrame
  regions: Region[]
  issues: string[]
}

export type RegionSave = Pick<RegionDocument, 'path' | 'mapRevision' | 'revision' | 'regions'>
export type RegionMode = 'pan' | 'draw' | 'edit' | 'target'

export type TaskStatus =
  | 'preparing' | 'enabling' | 'sending' | 'running' | 'dwell' | 'pausing' | 'paused'
  | 'route_blocked' | 'cancelling' | 'succeeded' | 'cancelled' | 'failed' | 'timed_out'
  | 'interrupted'

export const terminalTaskStatuses: TaskStatus[] = ['succeeded', 'cancelled', 'failed', 'timed_out', 'interrupted']

export interface NavigationTask {
  id: string
  name: string
  mapPath: string
  mapRevision?: string
  status: TaskStatus
  target: ParkingPose | null
  timeout: number
  startedAt: number
  endedAt: number | null
  distance: number | null
  elapsed: number
  recoveries: number
  message: string
  routeChecking?: boolean
  routeId?: string
  routeName?: string
  totalTimeout?: number
  pausedSeconds?: number
  dwellRemaining?: number
  stations?: { name: string; regionId?: string; target: ParkingPose; dwell: number }[]
  stationResults?: {
    cycle: number; index: number; name: string; outcome: string; elapsed: number
    endedAt: number; message: string
    photo?: { id: string; path: string; uploadStatus: string }
  }[]
  routeLength?: number
  waypointIndex?: number
  routeCycle?: number
  routeRepeat?: number
}

export interface NavigationGoalWaypoint {
  regionId: string
  dwell: number
  capture?: boolean
  yaw?: number
}

export interface NavigationGoal {
  path: string
  mapRevision: string
  revision: string
  regionName?: string
  regionId?: string
  target?: ParkingPose
  timeout: number
  routeId?: string
  routeName?: string
  totalTimeout?: number
  waypoints?: NavigationGoalWaypoint[]
  repeat?: number
}

export interface NavigationVisualization {
  taskId: string | null
  trail: { x: number; y: number; breakBefore: boolean }[]
  trailTruncated: boolean
  travelled: number
  planUpdates: number
  planLength: number | null
  planAgeMs: number | null
  localPath: Point[]
  localFresh: boolean
  localAgeMs: number | null
  events: { id: number; time: number; kind: 'phase' | 'path' | 'gap'; message: string }[]
}

export interface NavigationState {
  status: 'idle' | 'preparing' | 'starting_localization' | 'localizing' | 'starting_navigation'
    | 'ready' | 'stopping' | 'error'
  error: string
  autoStatus: 'idle' | 'waiting' | 'requesting' | 'searching' | 'review' | 'failed'
  autoMessage: string
  mapPath: string | null
  mapRevision: string | null
  filterRevision?: string | null
  confirmed: boolean
  pose: ParkingPose | null
  visualization?: NavigationVisualization
  scanPoints: Point[]
  path: Point[]
  canConfirm: boolean
  localizationReason: string
  canNavigate: boolean
  blockReason: string
  task: NavigationTask | null
  history: NavigationTask[]
  historyError: string
}

export interface FaultIncidentSummary {
  id: string
  time: number
  task: { name: string; status: string; message: string; recoveries: number }
}

export interface FaultIncident {
  id: string
  time: number
  task: {
    name: string; status: string; message: string; mapPath: string | null
    target: ParkingPose | null; startedAt: number; endedAt: number | null
    elapsed: number; distance: number | null; recoveries: number
  }
  snapshot: {
    capturedAt: number
    pose: { x: number; y: number; yaw: number; linear: number; angular: number } | null
    odom: SensorState
    scan: SensorState
    nearest: number | null
    rawNearest: number | null
    battery: BatteryState | null
    command: { linear: number; angular: number }
    scanPoints: [number, number, boolean][]
    path: { x: number; y: number }[]
    logs: { time: string; message: string }[]
  }
  timeline: {
    time: number
    pose: { x: number; y: number; yaw: number; linear: number; angular: number } | null
    odom: SensorState
    scan: SensorState
    nearest: number | null
    linear: number
    angular: number
    batteryVoltage: number | null
    navigationStatus: string
    taskStatus: string | null
    taskMessage: string
    recoveries: number
    distance: number | null
  }[]
}

export type MonitorKind = 'node' | 'topic' | 'service' | 'action'

export interface MonitorResource {
  kind: MonitorKind
  name: string
  types: string[]
  publishers: number | null
  subscribers: number | null
}

export interface MonitorEndpoint { node: string; role: string; qos?: Record<string, string | number> }

export interface MonitorDetail {
  resource: MonitorResource
  endpoints: MonitorEndpoint[]
  relations: { kind: MonitorKind; name: string; types: string[]; role: string }[]
  error: string
}

export interface MonitorSample {
  topic: string
  type: string
  receivedAt: number | null
  ageMs: number | null
  count: number
  hz: number
  trend: { time: number; hz: number }[]
  message: unknown
  error: string
}

export interface MonitorSnapshot {
  capturedAt: number
  graphAt: number
  domainId: number
  resources: MonitorResource[]
  detail: MonitorDetail | null
  sample: MonitorSample | null
  truncated: boolean
  error: string
}

export type EnvironmentAction = 'system' | 'ros' | 'nav' | 'agent' | 'lidar' | 'interfaces'

export interface EnvironmentReport {
  context?: { label: string; detail: string }[]
  supported: boolean
  system: string
  workspace: string
  checkedAt: string
  items: {
    id: string
    label: string
    status: 'ready' | 'missing'
    action: EnvironmentAction
    detail: string
  }[]
}

export interface EnvironmentJob {
  progress?: { step: number; total: number; label: string }
  status: 'idle' | 'running' | 'success' | 'error'
  message: string
  log: string
  logPath?: string
}

export interface BackupRoute {
  id: string
  name: string
  mapPath: string
  mapRevision: string
  revision: string
  waypoints: { regionId: string; name: string; dwell: number; capture?: boolean; yaw?: number }[]
  repeat: number
  timeout: number
  totalTimeout: number
}

export interface BackupSummary {
  maps: { name: string; regions: number; routes: number }[]
  routeCount: number
  warnings: string[]
  createdAt: string
}

export interface BackupPreview extends BackupSummary { token: string; filename: string }
export interface BackupExport extends BackupSummary { path: string }
export interface BackupRestore { directory: string; maps: string[]; routes: BackupRoute[]; warnings: string[] }

export type ChassisParameterKey =
  | 'pid_kp' | 'pid_ki' | 'pid_kd' | 'pid_outlimit'
  | 'wheel_distance' | 'wheel_diameter' | 'reducate_ration' | 'pulse_ration'

export interface ChassisParameterResult {
  success: boolean
  key: ChassisParameterKey
  value: string
  restartRequired: boolean
  message: string
}

export type RobotProcess = 'stopped' | 'starting' | 'ready' | 'error'

export interface RobotAvailability {
  ok: boolean
  root: string
  launcher: string
  workspace: string
  maps_dir: string
  data_dir: string
  missing: string[]
}

export interface CameraState {
  session: number
  status: 'idle' | 'connecting' | 'live' | 'interrupted' | 'error'
  ip: string
  message: string
  fps: number
  lastFrameAt: number | null
}

export function initialCameraState(): CameraState {
  return { session: 0, status: 'idle', ip: '', message: '', fps: 0, lastFrameAt: null }
}

export interface RobotSnapshot {
  state: RobotState
  map?: MapFrame | null
  camera?: CameraState
  process: RobotProcess
  error: string
  started: boolean
  available: RobotAvailability
  stderr?: string[]
}

export function initialRobotState(): RobotState {
  return {
    bridge: 'starting', connected: false, config: null,
    odom: { fresh: false, valid: false, ageMs: null, hz: 0 },
    scan: { fresh: false, valid: false, ageMs: null, hz: 0 },
    pose: null, nearest: null, armed: false, canArm: false,
    blockReason: '正在加载设备服务', stopReason: '遥控未启用',
    command: { linear: 0, angular: 0 },
    services: { agent: 'stopped', lidar: 'stopped' },
    limits: { linear: 0.1, angular: 0.4, clearance: 0.1 },
    logs: [],
    mapping: {
      status: 'idle', error: '', unsaved: false, saving: false, hasMap: false, mapFresh: false,
      mapAgeMs: null, pose: null, mapsDirectory: '', lastSaved: null,
      startBlockReason: '请先连接设备',
    },
    navigation: {
      status: 'idle', error: '', autoStatus: 'idle', autoMessage: '', mapPath: null,
      mapRevision: null, confirmed: false, pose: null, scanPoints: [], path: [],
      canConfirm: false, localizationReason: '请先启动定位',
      canNavigate: false, blockReason: '请先启动定位导航环境', task: null, history: [],
      historyError: '',
    },
    incidents: [], incidentError: '',
  }
}
