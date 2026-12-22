import type { VisionState } from './vision'
import type { FleetCommand, FleetState } from './fleet'
import type { PatrolPlan, PatrolState } from './patrol'
import type { BagState, BagReplay } from './bag'
import type { MonitorKind, MonitorSnapshot } from './monitor'
import type { EnvironmentJob, EnvironmentReport } from './environment'
import type { DriveCommand, FaultIncident, RobotState } from './robot'
import type { MapFrame, SavedMap } from './mapping'
import type { MapEntry, RegionDocument, RegionSave } from './regions'
import type { ParkingPose } from './regions'
import type { NavigationGoal } from './navigation'
import type { CameraState, CameraFrame } from './camera'
import type { BundleExport } from './export'
import type { InspectionPhotos } from './inspection'
import type { BackupExport, BackupPreview, BackupRestore, BackupRoute } from './backup'

export type ChassisParameterKey =
  | 'pid_kp'
  | 'pid_ki'
  | 'pid_kd'
  | 'pid_outlimit'
  | 'wheel_distance'
  | 'wheel_diameter'
  | 'reducate_ration'
  | 'pulse_ration'
export interface ChassisParameterResult {
  success: boolean
  key: ChassisParameterKey
  value: string
  restartRequired: boolean
  message: string
}

export interface AppInfo {
  name: string
  version: string
  platform: string
}

// Expose explicit capabilities only; never expose raw ipcRenderer or shell execution.
export interface DesktopApi {
  getFleetState: () => Promise<FleetState>
  fleetCommand: (command: FleetCommand) => Promise<FleetState>
  chooseFleetMap: (savedPath?: string) => Promise<FleetState | null>
  onFleetState: (listener: (state: FleetState) => void) => () => void
  getVisionState: () => Promise<VisionState>
  checkVision: () => Promise<{ ready: boolean; message: string; providers?: string[] }>
  installVision: (device: 'cpu' | 'gpu') => Promise<void>
  startVision: (device?: 'auto' | 'cpu' | 'gpu', taskId?: string) => Promise<void>
  stopVision: () => Promise<void>
  onVisionState: (listener: (state: VisionState) => void) => () => void
  getPatrolState: () => Promise<PatrolState>
  savePatrolPlan: (plan: PatrolPlan) => Promise<PatrolState>
  removePatrolPlan: (id: string) => Promise<PatrolState>
  armPatrol: (enabled: boolean) => Promise<PatrolState>
  runPatrol: (id: string) => Promise<PatrolState>
  cancelPatrol: () => Promise<PatrolState>
  getBagState: () => Promise<BagState>
  configureBag: (enabled: boolean, videoEnabled?: boolean) => Promise<void>
  stopBag: () => Promise<void>
  cancelBagReplay: () => Promise<void>
  readBag: (id: string) => Promise<BagReplay>
  importBag: () => Promise<string | null>
  exportBag: (id: string) => Promise<string | null>
  deleteBag: (id: string) => Promise<void>
  getMonitorSnapshot: (
    selection: { kind: MonitorKind; name: string } | null,
    refresh?: boolean,
  ) => Promise<MonitorSnapshot>
  stopMonitor: () => Promise<void>
  exportMonitorSnapshot: () => Promise<string | null>
  checkEnvironment: () => Promise<EnvironmentReport>
  getEnvironmentInstallState: () => Promise<EnvironmentJob>
  installEnvironment: () => Promise<EnvironmentJob>
  exportDiagnosticBundle: () => Promise<BundleExport | null>
  exportInspectionReport: (taskId: string) => Promise<BundleExport | null>
  exportMapBackup: (paths: string[], routes: BackupRoute[]) => Promise<BackupExport | null>
  chooseMapBackup: () => Promise<BackupPreview | null>
  restoreMapBackup: (token: string) => Promise<BackupRestore>
  getAppInfo: () => Promise<AppInfo>
  getRobotState: () => Promise<RobotState>
  getFaultIncident: (id: string) => Promise<FaultIncident>
  readChassisParameter: (key: ChassisParameterKey) => Promise<ChassisParameterResult>
  writeChassisParameter: (
    key: ChassisParameterKey,
    value: number,
  ) => Promise<ChassisParameterResult>
  onRobotState: (listener: (state: RobotState) => void) => () => void
  connectRobot: () => Promise<void>
  disconnectRobot: () => Promise<void>
  discoverDeviceAddresses: () => Promise<void>
  getCameraState: () => Promise<CameraState>
  startCamera: () => Promise<void>
  stopCamera: () => Promise<void>
  onCameraState: (listener: (state: CameraState) => void) => () => void
  onCameraFrame: (listener: (frame: CameraFrame) => void) => () => void
  acknowledgeCameraFrame: (session: number, sequence: number, valid: boolean) => void
  armTeleop: () => Promise<string>
  drive: (command: DriveCommand) => void
  stopRobot: () => Promise<void>
  getMap: () => Promise<MapFrame | null>
  onMap: (listener: (map: MapFrame | null) => void) => () => void
  startMapping: (discardUnsaved?: boolean) => Promise<void>
  stopMapping: () => Promise<void>
  saveMap: (name: string) => Promise<SavedMap>
  openMapsFolder: () => Promise<void>
  listRegionMaps: () => Promise<MapEntry[]>
  chooseRegionMap: () => Promise<string | null>
  loadRegions: (path: string) => Promise<RegionDocument>
  saveRegions: (document: RegionSave) => Promise<RegionDocument>
  setRegionsDirty: (dirty: boolean) => void
  startNavigation: (path: string, mapRevision: string, autoLocalize?: boolean) => Promise<void>
  autoLocalize: () => Promise<void>
  setInitialPose: (pose: ParkingPose) => Promise<void>
  confirmLocalization: () => Promise<void>
  sendNavigationGoal: (goal: NavigationGoal) => Promise<string>
  pauseNavigationRoute: () => Promise<void>
  resumeNavigationRoute: () => Promise<void>
  navigationRouteAction: (action: 'retry' | 'skip') => Promise<void>
  cancelNavigation: () => Promise<void>
  stopNavigation: () => Promise<void>
  listInspectionPhotos: (taskId: string) => Promise<InspectionPhotos>
  readInspectionPhoto: (id: string) => Promise<string>
  revealInspectionPhoto: (id: string) => Promise<void>
}
