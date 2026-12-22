// 四足机器狗仿真接口封装（全部走控制台同源 /api/quadruped/*）
import { request } from '@/http'
import type {
  QuadrupedJob,
  QuadrupedJobsResponse,
  QuadrupedMapSnapshot,
  QuadrupedScenario,
  QuadrupedStatus,
} from './types'

const get = <T>(path: string) => request<T>('GET', path)
const post = <T>(path: string, body?: unknown) => request<T>('POST', path, body ?? {})

export const quadrupedApi = {
  status: () => get<QuadrupedStatus>('/api/quadruped/status'),
  map: () => get<QuadrupedMapSnapshot>('/api/quadruped/map'),
  start: (body: Record<string, unknown>) => post<QuadrupedStatus>('/api/quadruped/start', body),
  stop: () => post<{ stopped: string[]; running: boolean }>('/api/quadruped/stop'),
  setModel: (model: string) => post<{ model: string }>('/api/quadruped/model', { model }),
  setState: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/quadruped/state', body),
  recover: () => post<Record<string, unknown>>('/api/quadruped/recover'),
  estop: () => post<Record<string, unknown>>('/api/quadruped/estop'),
  setTerrain: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/quadruped/terrain', body),
  applyEndurance: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/quadruped/endurance/preset', body),
  resetEndurance: () => post<Record<string, unknown>>('/api/quadruped/endurance/reset'),

  missionStart: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/quadruped/mission/start', body),
  missionControl: (command: 'pause' | 'resume' | 'cancel') => post<Record<string, unknown>>('/api/quadruped/mission/control', { command }),
  missionCancel: () => post<Record<string, unknown>>('/api/quadruped/mission/cancel'),

  injectFault: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/quadruped/faults/inject', body),
  clearFault: (autoRecover = false) => post<Record<string, unknown>>('/api/quadruped/faults/clear', { auto_recover: autoRecover }),
  startWindow: (preset: string, duration: number) => post<Record<string, unknown>>('/api/quadruped/faults/window', { preset, duration }),
  cancelWindow: () => post<Record<string, unknown>>('/api/quadruped/faults/window/cancel'),

  scenarios: () => get<{ scenarios: QuadrupedScenario[]; scenarios_dir: string }>('/api/quadruped/scenarios'),
  runScenario: (body: { scenario_id?: string; scenario_ids?: string[]; kind_filter?: string }) =>
    post<QuadrupedJob>('/api/quadruped/scenarios/run', body),
  runAbnormal: (body: Record<string, unknown>) => post<QuadrupedJob>('/api/quadruped/abnormal/run', body),
  runReliability: (body: Record<string, unknown>) => post<QuadrupedJob>('/api/quadruped/reliability/run', body),
  runStress: (body: Record<string, unknown>) => post<QuadrupedJob>('/api/quadruped/stress/run', body),
  runPerformance: (body: Record<string, unknown>) => post<QuadrupedJob>('/api/quadruped/performance/run', body),

  jobs: () => get<QuadrupedJobsResponse>('/api/quadruped/jobs'),
  job: (id: string) => get<QuadrupedJob>(`/api/quadruped/jobs/${id}`),
  cancelJob: (id: string) => post<QuadrupedJob>(`/api/quadruped/jobs/${id}/cancel`),
  deleteJob: (id: string) => request<{ deleted: string }>('DELETE', `/api/quadruped/jobs/${id}`),
  evidenceUrl: (path: string) => `/api/quadruped/evidence?path=${encodeURIComponent(path)}`,
}
