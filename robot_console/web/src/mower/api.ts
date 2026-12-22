// 割草机器人仿真接口封装（全部走控制台同源的 /api/mower/*）
import { request } from '@/http'
import type {
  MowerJob, MowerJobSummary, MowerJobsResponse, MowerMapSnapshot, MowerScenario, MowerStatus,
} from './types'

const get = <T>(path: string) => request<T>('GET', path)
const post = <T>(path: string, body?: unknown) => request<T>('POST', path, body ?? {})

export const mowerApi = {
  status: () => get<MowerStatus>('/api/mower/status'),
  map: () => get<MowerMapSnapshot>('/api/mower/map'),
  start: (body: Record<string, unknown>) => post<{ stack: unknown; model: string; backend: string }>('/api/mower/start', body),
  stop: () => post<{ stack: unknown }>('/api/mower/stop'),
  resetSimulation: () => post<Record<string, unknown>>('/api/mower/reset/simulation'),
  resetSafety: () => post<Record<string, unknown>>('/api/mower/reset/safety'),
  setBattery: (percentage: number) => post<Record<string, unknown>>('/api/mower/battery', { percentage }),

  plan: (body: Record<string, unknown>) => post<{
    success: boolean; message: string; lane_count: number; estimated_distance: number; path: number[][]
  }>('/api/mower/plan', body),
  missionStart: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/mower/mission/start', body),
  missionControl: (command: string) => post<Record<string, unknown>>('/api/mower/mission/control', { command }),
  missionCancel: () => post<Record<string, unknown>>('/api/mower/mission/cancel'),

  faultSensor: (sensor: string, enabled: boolean) => post<Record<string, unknown>>('/api/mower/faults/sensor', { sensor, enabled }),
  faultSafety: (input: string, active: boolean) => post<Record<string, unknown>>('/api/mower/faults/safety', { input, active }),
  faultLocalization: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/mower/faults/localization', body),
  faultPerception: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/mower/faults/perception', body),
  faultWindow: (preset: string, duration: number) => post<Record<string, unknown>>('/api/mower/faults/window', { preset, duration }),
  faultWindowCancel: () => post<Record<string, unknown>>('/api/mower/faults/window/cancel'),
  obstacleManage: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/mower/obstacles/manage', body),
  obstacleReset: () => post<Record<string, unknown>>('/api/mower/obstacles/reset'),
  voice: (action: string) => post<Record<string, unknown>>('/api/mower/voice', { action }),

  scenarios: () => get<{ scenarios: MowerScenario[]; fault_types: string[]; scenarios_dir: string }>('/api/mower/scenarios'),
  runScenario: (scenarioId: string) => post<MowerJob>('/api/mower/scenarios/run', { scenario_id: scenarioId }),
  runAbnormal: (body: Record<string, unknown>) => post<MowerJob>('/api/mower/abnormal/run', body),
  runReliability: (body: Record<string, unknown>) => post<MowerJob>('/api/mower/reliability/run', body),
  runStress: (body: Record<string, unknown>) => post<MowerJob>('/api/mower/stress/run', body),
  runPerformance: (body: Record<string, unknown>) => post<MowerJob>('/api/mower/performance/run', body),

  jobs: () => get<MowerJobsResponse>('/api/mower/jobs'),
  job: (id: string) => get<MowerJob>(`/api/mower/jobs/${id}`),
  cancelJob: (id: string) => post<MowerJob>(`/api/mower/jobs/${id}/cancel`),
  deleteJob: (id: string) => request<{ deleted: string }>('DELETE', `/api/mower/jobs/${id}`),
  evidenceUrl: (path: string) => `/api/mower/evidence?path=${encodeURIComponent(path)}`,
}

export type { MowerJobSummary }
