// 仓储移动机器人仿真接口封装（全部走控制台同源 /api/warehouse/*）
import { request } from '@/http'
import type {
  WarehouseJob, WarehouseJobSummary, WarehouseJobsResponse,
  WarehouseMapSnapshot, WarehouseScenario, WarehouseStatus,
} from './types'

const get = <T>(path: string) => request<T>('GET', path)
const post = <T>(path: string, body?: unknown) => request<T>('POST', path, body ?? {})

export const warehouseApi = {
  status: () => get<WarehouseStatus>('/api/warehouse/status'),
  map: () => get<WarehouseMapSnapshot>('/api/warehouse/map'),
  start: (body: Record<string, unknown>) => post<{ stack: unknown; backend: string; scenario: string }>('/api/warehouse/start', body),
  stop: () => post<{ stopped: unknown[] }>('/api/warehouse/stop'),
  resetSimulation: () => post<Record<string, unknown>>('/api/warehouse/reset/simulation'),
  resetSafety: () => post<Record<string, unknown>>('/api/warehouse/reset/safety'),
  resetLocalization: () => post<Record<string, unknown>>('/api/warehouse/reset/localization'),
  switchScenario: (scenario: string) => post<Record<string, unknown>>('/api/warehouse/scenario/switch', { scenario }),
  setDynamicObstacle: (enabled: boolean) => post<Record<string, unknown>>('/api/warehouse/dynamic-obstacle', { enabled }),

  missionStart: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/warehouse/mission/start', body),
  missionControl: (command: 'pause' | 'resume' | 'cancel') => post<Record<string, unknown>>('/api/warehouse/mission/control', { command }),
  missionCancel: () => post<Record<string, unknown>>('/api/warehouse/mission/cancel'),

  applyFault: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/warehouse/faults/apply', body),
  clearFault: () => post<Record<string, unknown>>('/api/warehouse/faults/clear'),
  applyTransportFault: (body: Record<string, unknown>) => post<Record<string, unknown>>('/api/warehouse/faults/transport/apply', body),
  clearTransportFault: () => post<Record<string, unknown>>('/api/warehouse/faults/transport/clear'),
  setSafety: (input: 'emergency_stop' | 'bumper', active: boolean) => post<Record<string, unknown>>('/api/warehouse/faults/safety', { input, active }),
  startWindow: (preset: string, duration: number) => post<Record<string, unknown>>('/api/warehouse/faults/window', { preset, duration }),
  cancelWindow: () => post<Record<string, unknown>>('/api/warehouse/faults/window/cancel'),

  scenarios: () => get<{ scenarios: WarehouseScenario[]; scenarios_dir: string }>('/api/warehouse/scenarios'),
  runScenario: (scenarioId: string) => post<WarehouseJob>('/api/warehouse/scenarios/run', { scenario_id: scenarioId }),
  runAbnormal: (body: Record<string, unknown>) => post<WarehouseJob>('/api/warehouse/abnormal/run', body),
  runReliability: (body: Record<string, unknown>) => post<WarehouseJob>('/api/warehouse/reliability/run', body),
  runStress: (body: Record<string, unknown>) => post<WarehouseJob>('/api/warehouse/stress/run', body),
  runPerformance: (body: Record<string, unknown>) => post<WarehouseJob>('/api/warehouse/performance/run', body),

  jobs: () => get<WarehouseJobsResponse>('/api/warehouse/jobs'),
  job: (id: string) => get<WarehouseJob>(`/api/warehouse/jobs/${id}`),
  cancelJob: (id: string) => post<WarehouseJob>(`/api/warehouse/jobs/${id}/cancel`),
  deleteJob: (id: string) => request<{ deleted: string }>('DELETE', `/api/warehouse/jobs/${id}`),
  evidenceUrl: (path: string) => `/api/warehouse/evidence?path=${encodeURIComponent(path)}`,
}

export type { WarehouseJobSummary }
