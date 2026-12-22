import type { VisionState } from '../shared/vision'
import type { FleetState } from '../shared/fleet'
import { contextBridge, ipcRenderer } from 'electron'
import type { DesktopApi } from '../shared/desktop-api'
import type { RobotState } from '../shared/robot'
import type { MapFrame } from '../shared/mapping'
import type { CameraState, CameraFrame } from '../shared/camera'

const desktopApi: DesktopApi = {
  getFleetState: () => ipcRenderer.invoke('fleet:state'),
  fleetCommand: (command) => ipcRenderer.invoke('fleet:command', command),
  chooseFleetMap: (savedPath) => ipcRenderer.invoke('fleet:map', savedPath),
  onFleetState: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, state: FleetState) => listener(state)
    ipcRenderer.on('fleet:state', handler)
    return () => ipcRenderer.removeListener('fleet:state', handler)
  },
  getVisionState: () => ipcRenderer.invoke('vision:state'),
  checkVision: () => ipcRenderer.invoke('vision:check'),
  installVision: (device) => ipcRenderer.invoke('vision:install', device),
  startVision: (device = 'auto', taskId) => ipcRenderer.invoke('vision:start', device, taskId),
  stopVision: () => ipcRenderer.invoke('vision:stop'),
  onVisionState: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, state: VisionState) => listener(state)
    ipcRenderer.on('vision:state', handler)
    return () => ipcRenderer.removeListener('vision:state', handler)
  },
  getPatrolState: () => ipcRenderer.invoke('patrol:state'),
  savePatrolPlan: (plan) => ipcRenderer.invoke('patrol:save', plan),
  removePatrolPlan: (id) => ipcRenderer.invoke('patrol:remove', id),
  armPatrol: (enabled) => ipcRenderer.invoke('patrol:arm', enabled),
  runPatrol: (id) => ipcRenderer.invoke('patrol:run', id),
  cancelPatrol: () => ipcRenderer.invoke('patrol:cancel'),
  getBagState: () => ipcRenderer.invoke('bag:state'),
  configureBag: (enabled, videoEnabled) =>
    ipcRenderer.invoke('bag:configure', enabled, videoEnabled),
  stopBag: () => ipcRenderer.invoke('bag:stop'),
  cancelBagReplay: () => ipcRenderer.invoke('bag:cancel-replay'),
  readBag: (id) => ipcRenderer.invoke('bag:read', id),
  importBag: () => ipcRenderer.invoke('bag:import'),
  exportBag: (id) => ipcRenderer.invoke('bag:export', id),
  deleteBag: (id) => ipcRenderer.invoke('bag:delete', id),
  getMonitorSnapshot: (selection, refresh = false) =>
    ipcRenderer.invoke('monitor:snapshot', selection, refresh),
  stopMonitor: () => ipcRenderer.invoke('monitor:stop'),
  exportMonitorSnapshot: () => ipcRenderer.invoke('monitor:export'),
  checkEnvironment: () => ipcRenderer.invoke('environment:check'),
  getEnvironmentInstallState: () => ipcRenderer.invoke('environment:state'),
  installEnvironment: () => ipcRenderer.invoke('environment:install'),
  exportDiagnosticBundle: () => ipcRenderer.invoke('exports:diagnostic'),
  exportInspectionReport: (taskId) => ipcRenderer.invoke('exports:report', taskId),
  exportMapBackup: (paths, routes) => ipcRenderer.invoke('backup:export', paths, routes),
  chooseMapBackup: () => ipcRenderer.invoke('backup:choose'),
  restoreMapBackup: (token) => ipcRenderer.invoke('backup:restore', token),
  getAppInfo: () => ipcRenderer.invoke('app:get-info'),
  getRobotState: () => ipcRenderer.invoke('robot:get-state'),
  getFaultIncident: (id) => ipcRenderer.invoke('diagnostics:get-incident', id),
  readChassisParameter: (key) => ipcRenderer.invoke('chassis-config:read', key),
  writeChassisParameter: (key, value) => ipcRenderer.invoke('chassis-config:write', key, value),
  onRobotState: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, state: RobotState) => listener(state)
    ipcRenderer.on('robot:state', handler)
    return () => ipcRenderer.removeListener('robot:state', handler)
  },
  connectRobot: () => ipcRenderer.invoke('robot:connect'),
  disconnectRobot: () => ipcRenderer.invoke('robot:disconnect'),
  discoverDeviceAddresses: () => ipcRenderer.invoke('devices:discover'),
  getCameraState: () => ipcRenderer.invoke('camera:state'),
  startCamera: () => ipcRenderer.invoke('camera:start'),
  stopCamera: () => ipcRenderer.invoke('camera:stop'),
  onCameraState: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, state: CameraState) => listener(state)
    ipcRenderer.on('camera:state', handler)
    return () => ipcRenderer.removeListener('camera:state', handler)
  },
  onCameraFrame: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, frame: CameraFrame) => listener(frame)
    ipcRenderer.on('camera:frame', handler)
    return () => ipcRenderer.removeListener('camera:frame', handler)
  },
  acknowledgeCameraFrame: (session, sequence, valid) =>
    ipcRenderer.send('camera:ack', session, sequence, valid),
  armTeleop: () => ipcRenderer.invoke('robot:arm'),
  drive: (command) => ipcRenderer.send('robot:drive', command),
  stopRobot: () => ipcRenderer.invoke('robot:stop'),
  getMap: () => ipcRenderer.invoke('mapping:get-map'),
  onMap: (listener) => {
    const handler = (_event: Electron.IpcRendererEvent, map: MapFrame | null) => listener(map)
    ipcRenderer.on('mapping:map', handler)
    return () => ipcRenderer.removeListener('mapping:map', handler)
  },
  startMapping: (discardUnsaved = false) => ipcRenderer.invoke('mapping:start', discardUnsaved),
  stopMapping: () => ipcRenderer.invoke('mapping:stop'),
  saveMap: (name) => ipcRenderer.invoke('mapping:save', name),
  openMapsFolder: () => ipcRenderer.invoke('mapping:open-folder'),
  listRegionMaps: () => ipcRenderer.invoke('regions:list-maps'),
  chooseRegionMap: () => ipcRenderer.invoke('regions:choose-map'),
  loadRegions: (path) => ipcRenderer.invoke('regions:load', path),
  saveRegions: (document) => ipcRenderer.invoke('regions:save', document),
  setRegionsDirty: (dirty) => ipcRenderer.send('regions:dirty', dirty),
  startNavigation: (path, mapRevision, autoLocalize = false) =>
    ipcRenderer.invoke('navigation:start', path, mapRevision, autoLocalize),
  autoLocalize: () => ipcRenderer.invoke('navigation:auto-localize'),
  setInitialPose: (pose) => ipcRenderer.invoke('navigation:initial-pose', pose),
  confirmLocalization: () => ipcRenderer.invoke('navigation:confirm'),
  sendNavigationGoal: (goal) => ipcRenderer.invoke('navigation:goal', goal),
  pauseNavigationRoute: () => ipcRenderer.invoke('navigation:pause-route'),
  resumeNavigationRoute: () => ipcRenderer.invoke('navigation:resume-route'),
  navigationRouteAction: (action) => ipcRenderer.invoke('navigation:route-action', action),
  cancelNavigation: () => ipcRenderer.invoke('navigation:cancel'),
  stopNavigation: () => ipcRenderer.invoke('navigation:stop'),
  listInspectionPhotos: (taskId) => ipcRenderer.invoke('inspection:photos', taskId),
  readInspectionPhoto: (id) => ipcRenderer.invoke('inspection:read-photo', id),
  revealInspectionPhoto: (id) => ipcRenderer.invoke('inspection:reveal-photo', id),
}

contextBridge.exposeInMainWorld('desktop', desktopApi)
