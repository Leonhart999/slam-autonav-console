import type { NavigationGoal, NavigationTask } from './navigation'
export interface PatrolPlan {
  id: string
  name: string
  enabled: boolean
  stationNames?: string[]
  parking?: { regionId: string; name: string }
  goal: NavigationGoal
  schedule: { kind: 'daily' | 'interval' | 'once'; times: string[]; minutes: number; at: string }
  limit: number
  failure: 'abort' | 'skip'
  bag: boolean
  video: boolean
  vision?: boolean
  count: number
  lastSlot: string
  nextAt: number | null
}
export interface PatrolRun {
  id: string
  planId: string
  name: string
  trigger: 'scheduled' | 'manual'
  startedAt: number
  endedAt: number | null
  status: 'starting' | 'running' | 'succeeded' | 'failed' | 'cancelled' | 'interrupted' | 'blocked'
  message: string
  taskId: string | null
  task: NavigationTask | null
}
export interface PatrolState {
  armed: boolean
  plans: PatrolPlan[]
  runs: PatrolRun[]
  error: string
}
