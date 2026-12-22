import type { VideoStatus, ReplayVideo } from './bag-video'
import type { MapFrame } from './mapping'
import type { NavigationGoal, TaskStatus } from './navigation'
import type { ParkingPose, Point, Region } from './regions'
export interface BagEvent {
  time: number
  message: string
}
export interface BagRecord {
  id: string
  name: string
  createdAt: number
  video?: VideoStatus
  taskId: string | null
  taskStatus?: TaskStatus
  status: 'recording' | 'finalizing' | 'complete' | 'interrupted' | 'error'
  duration: number
  size: number
  error: string
  events: BagEvent[]
  goal?: NavigationGoal
  regions?: Region[]
  map?: MapFrame | null
}
export interface BagState {
  videoEnabled?: boolean
  enabled: boolean
  active: BagRecord | null
  records: BagRecord[]
}
export interface ReplayFrame {
  poseAt?: number | null
  scanAt?: number | null
  odomAt?: number | null
  time: number
  pose: ParkingPose | null
  path: Point[]
  scan: Point[]
  linear: number | null
  angular: number | null
}
export interface BagReplay {
  video?: ReplayVideo
  startedAt?: number
  duration: number
  frames: ReplayFrame[]
  map: MapFrame | null
  warnings: string[]
  topics: { name: string; type: string; count: number }[]
}
