import type { ParkingPose, Point } from './regions'

export type TaskStatus =
  | 'preparing'
  | 'enabling'
  | 'sending'
  | 'running'
  | 'dwell'
  | 'pausing'
  | 'paused'
  | 'route_blocked'
  | 'cancelling'
  | 'succeeded'
  | 'cancelled'
  | 'failed'
  | 'timed_out'
  | 'interrupted'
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
    cycle: number
    index: number
    name: string
    outcome: string
    elapsed: number
    endedAt: number
    message: string
    photo?: { id: string; path: string; uploadStatus: string }
  }[]
  routeLength?: number
  waypointIndex?: number
  routeCycle?: number
  routeRepeat?: number
}
export interface NavigationGoal {
  path: string
  mapRevision: string
  revision: string
  regionName?: string
  target?: ParkingPose
  timeout: number
  routeId?: string
  routeName?: string
  totalTimeout?: number
  waypoints?: { regionId: string; dwell: number; capture?: boolean; yaw?: number }[]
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
  status:
    | 'idle'
    | 'preparing'
    | 'starting_localization'
    | 'localizing'
    | 'starting_navigation'
    | 'ready'
    | 'stopping'
    | 'error'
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
export const terminalTaskStatuses: TaskStatus[] = [
  'succeeded',
  'cancelled',
  'failed',
  'timed_out',
  'interrupted',
]
export const initialNavigationState: NavigationState = {
  status: 'idle',
  error: '',
  autoStatus: 'idle',
  autoMessage: '',
  mapPath: null,
  mapRevision: null,
  confirmed: false,
  pose: null,
  scanPoints: [],
  path: [],
  canConfirm: false,
  localizationReason: '请先启动定位',
  canNavigate: false,
  blockReason: '请先启动定位导航环境',
  task: null,
  history: [],
  historyError: '',
}
