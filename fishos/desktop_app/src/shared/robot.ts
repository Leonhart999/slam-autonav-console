import { initialMappingState, type MappingState } from './mapping'
import { initialNavigationState, type NavigationState } from './navigation'

export interface SensorState {
  fresh: boolean
  valid: boolean
  ageMs: number | null
  /** A recently received valid sample has an out-of-range timestamp. Positive means ahead of ROS time. */
  stampSkewMs?: number
  hz: number
}

export interface RobotState {
  bridge: 'starting' | 'ready' | 'error'
  connected: boolean
  battery?: {
    status: 'waiting' | 'live' | 'stale' | 'invalid' | 'absent' | 'ambiguous'
    voltage: number | null
    percentage: number | null
    powerStatus: number
    low?: boolean
    topic: string | null
    ageMs: number | null
    history?: { time: number; voltage: number; percentage: number | null }[]
  }
  config: {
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
  } | null
  odom: SensorState
  scan: SensorState
  pose: { x: number; y: number; yaw: number; linear: number; angular: number } | null
  nearest: number | null
  scanFilter?: { enabled: boolean; ignoredPoints: number; rawNearest: number | null }
  scanView?: {
    stampMs: number
    points: [number, number, boolean][]
    nearestIndex: number | null
  } | null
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

export interface FaultIncidentSummary {
  id: string
  time: number
  task: Pick<FaultIncident['task'], 'name' | 'status' | 'message' | 'recoveries'>
}

export interface FaultIncident {
  id: string
  time: number
  task: {
    name: string
    status: string
    message: string
    mapPath: string | null
    target: { x: number; y: number; yaw: number } | null
    startedAt: number
    endedAt: number | null
    elapsed: number
    distance: number | null
    recoveries: number
  }
  snapshot: {
    capturedAt: number
    pose: { x: number; y: number; yaw: number; linear: number; angular: number } | null
    odom: SensorState
    scan: SensorState
    nearest: number | null
    rawNearest: number | null
    battery: RobotState['battery']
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

export interface DriveCommand {
  session: string
  sequence: number
  linear: number
  angular: number
  sentAt: number
}

export const initialRobotState: RobotState = {
  bridge: 'starting',
  connected: false,
  config: null,
  odom: { fresh: false, valid: false, ageMs: null, hz: 0 },
  scan: { fresh: false, valid: false, ageMs: null, hz: 0 },
  pose: null,
  nearest: null,
  armed: false,
  canArm: false,
  blockReason: '正在加载设备服务',
  stopReason: '遥控未启用',
  command: { linear: 0, angular: 0 },
  services: { agent: 'stopped', lidar: 'stopped' },
  limits: { linear: 0.1, angular: 0.4, clearance: 0.1 },
  logs: [],
  mapping: initialMappingState,
  navigation: initialNavigationState,
  incidents: [],
  incidentError: '',
}
