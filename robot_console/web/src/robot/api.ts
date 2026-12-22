// 实车控制 REST 接口（后端 robot_console/robot_routes.py → fishos-main 适配层）。
import { ApiError, request } from '@/http'
import type {
  BackupExport, BackupPreview, BackupRestore, BackupRoute, CameraState, ChassisParameterKey,
  ChassisParameterResult, DriveCommand, EnvironmentJob, EnvironmentReport, FaultIncident,
  MapEntry, MapFrame, MonitorKind, MonitorSnapshot, NavigationGoal, ParkingPose,
  RegionDocument, RegionSave, RobotSnapshot, SavedMap,
} from './types'

const post = <T>(path: string, body?: unknown) => request<T>('POST', path, body)

export const robotApi = {
  state: () => request<RobotSnapshot>('GET', '/api/robot/state'),
  startBridge: () => post<RobotSnapshot>('/api/robot/bridge/start'),
  stopBridge: () => post<RobotSnapshot>('/api/robot/bridge/stop'),
  connect: () => post<{ ok: boolean }>('/api/robot/connect'),
  disconnect: () => post<{ ok: boolean }>('/api/robot/disconnect'),
  discover: () => post<{ ok: boolean }>('/api/robot/devices/discover'),

  arm: () => post<{ session: string }>('/api/robot/arm'),
  drive: (command: DriveCommand) => post<{ accepted: boolean }>('/api/robot/drive', command),
  stop: () => post<{ ok: boolean }>('/api/robot/stop'),

  map: () => request<{ map: MapFrame | null }>('GET', '/api/robot/map'),
  startMapping: (discardUnsaved = false) =>
    post<{ ok: boolean }>('/api/robot/mapping/start', { discard_unsaved: discardUnsaved }),
  stopMapping: () => post<{ ok: boolean }>('/api/robot/mapping/stop'),
  saveMap: (name: string) => post<{ saved: SavedMap }>('/api/robot/mapping/save', { name }),

  regionMaps: () => request<MapEntry[]>('GET', '/api/robot/regions/maps'),
  allowRegionMap: (path: string) => post<{ path: string }>('/api/robot/regions/allow', { path }),
  loadRegions: (path: string) => post<RegionDocument>('/api/robot/regions/load', { path }),
  saveRegions: (document: RegionSave) => post<RegionDocument>('/api/robot/regions/save', document),

  startNavigation: (path: string, mapRevision: string, autoLocalize = false) =>
    post<{ ok: boolean }>('/api/robot/navigation/start', { path, mapRevision, autoLocalize }),
  autoLocalize: () => post<{ ok: boolean }>('/api/robot/navigation/auto-localize'),
  initialPose: (pose: ParkingPose) => post<{ ok: boolean }>('/api/robot/navigation/initial-pose', { pose }),
  confirmLocalization: () => post<{ ok: boolean }>('/api/robot/navigation/confirm'),
  sendGoal: (goal: NavigationGoal) => post<{ id: string }>('/api/robot/navigation/goal', goal),
  pauseRoute: () => post<{ ok: boolean }>('/api/robot/navigation/pause'),
  resumeRoute: () => post<{ ok: boolean }>('/api/robot/navigation/resume'),
  routeAction: (action: 'retry' | 'skip') =>
    post<{ ok: boolean }>('/api/robot/navigation/route-action', { action }),
  cancelNavigation: () => post<{ ok: boolean }>('/api/robot/navigation/cancel'),
  stopNavigation: () => post<{ ok: boolean }>('/api/robot/navigation/stop'),

  incident: (id: string) => request<FaultIncident>('GET', `/api/robot/incidents/${encodeURIComponent(id)}`),
  readChassisParameter: (key: ChassisParameterKey) =>
    post<ChassisParameterResult>('/api/robot/chassis-config/read', { key }),
  writeChassisParameter: (key: ChassisParameterKey, value: number) =>
    post<ChassisParameterResult>('/api/robot/chassis-config/write', { key, value }),

  cameraState: () => request<CameraState>('GET', '/api/robot/camera/state'),
  startCamera: (ip?: string) => post<CameraState>('/api/robot/camera/start', ip ? { ip } : {}),
  stopCamera: () => post<CameraState>('/api/robot/camera/stop'),

  monitorSnapshot: (selection: { kind: MonitorKind; name: string } | null, refresh = false) =>
    post<MonitorSnapshot>('/api/robot/monitor/snapshot', { selection, refresh }),
  stopMonitor: () => post<{ ok: boolean }>('/api/robot/monitor/stop'),

  environment: () => request<EnvironmentReport>('GET', '/api/robot/environment'),
  environmentState: () => request<EnvironmentJob>('GET', '/api/robot/environment/state'),
  installEnvironment: () => post<EnvironmentJob>('/api/robot/environment/install'),

  backupExport: (paths: string[], routes: BackupRoute[], destination: string) =>
    post<BackupExport>('/api/robot/backup/export', { paths, routes, destination }),
  backupPreview: (path: string) => post<BackupPreview>('/api/robot/backup/preview', { path }),
  backupRestore: (token: string) => post<BackupRestore>('/api/robot/backup/restore', { token }),
}

/** 后端 fishos 适配层返回的错误文字（fishos 原话），其他错误交给现有 errorText。 */
export function fishosError(e: unknown): string | null {
  if (e instanceof ApiError && e.coded.code === 'fishos_error') {
    return String(e.coded.params.message ?? '')
  }
  return null
}
