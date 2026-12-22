import { VisionService } from './vision-service'
import { FleetService } from './fleet/service'
import { RealVehicle, SimulatedVehicle } from './fleet/adapters'
import type { FleetCommand } from '../shared/fleet'
import { PatrolService } from './patrol-service'
import type { PatrolPlan } from '../shared/patrol'
import { patrolGoal } from '../shared/patrol-goal'
import { statfsSync } from 'node:fs'
import { createVideoResponse } from './video-protocol'
import { BagService } from './bag-service'
import { MonitorService } from './monitor-service'
import type { MonitorKind } from '../shared/monitor'
import { app, BrowserWindow, dialog, ipcMain, session, shell, protocol } from 'electron'
import { mkdir, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir, release, arch } from 'node:os'
import { EnvironmentService } from './environment-service'
import { ExportService } from './export-service'
import { terminalTaskStatuses } from '../shared/navigation'
import type { AppInfo } from '../shared/desktop-api'
import { RobotService } from './robot-service'
import type { DriveCommand } from '../shared/robot'
import { RegionService } from './region-service'
import type { RegionSave } from '../shared/regions'
import type { ParkingPose } from '../shared/regions'
import type { NavigationGoal } from '../shared/navigation'
import type { ChassisParameterKey } from '../shared/desktop-api'
import { CameraService } from './camera-service'
import { InspectionService } from './inspection-service'
import { BackupService } from './backup-service'
import type { BackupRoute } from '../shared/backup'

protocol.registerSchemesAsPrivileged([
  {
    scheme: 'fanmao-video',
    privileges: {
      standard: true,
      secure: true,
      stream: true,
      supportFetchAPI: true,
      corsEnabled: true,
    },
  },
])

// Retain the existing profile and single-instance lock across the brand rename.
app.setPath('userData', join(app.getPath('appData'), 'fishos-desktop'))
app.setName('fanmao_bot')
process.env.FANMAO_CAMERA_SOCKET ||= join(
  tmpdir(),
  `fanmao-${process.getuid?.() ?? 'user'}`,
  `camera-${process.pid}.sock`,
)

let mainWindow: BrowserWindow | null = null
const devUrl = !app.isPackaged ? process.env.ELECTRON_RENDERER_URL : undefined
let quitting = false
let allowClose = false
let closePrompt = false
let regionsDirty = false
const chassisParameterKeys: ChassisParameterKey[] = [
  'pid_kp',
  'pid_ki',
  'pid_kd',
  'pid_outlimit',
  'wheel_distance',
  'wheel_diameter',
  'reducate_ration',
  'pulse_ration',
]
// Python and shell resources must be real files outside app.asar. Preserve the
// repository root layout so Python packages can resolve scripts and configs.
const runtimeRoot = app.isPackaged
  ? join(process.resourcesPath, 'runtime')
  : join(__dirname, '../../..')
const environment = new EnvironmentService(runtimeRoot, app.getPath('userData'))
const monitor = new MonitorService(runtimeRoot)
const bags = new BagService(
  runtimeRoot,
  join(app.getPath('userData'), 'recordings'),
  join(__dirname, 'video-recorder-worker.js'),
)
const regions = new RegionService(runtimeRoot)
const fleet = new FleetService(
  join(app.getPath('userData'), 'fleet.json'),
  (vehicle, index) =>
    vehicle.mode === 'simulated'
      ? new SimulatedVehicle(vehicle, index)
      : new RealVehicle(runtimeRoot, app.getPath('userData'), vehicle),
  (state) => {
    if (
      mainWindow &&
      !mainWindow.isDestroyed() &&
      !mainWindow.webContents.isDestroyed() &&
      !mainWindow.webContents.mainFrame.isDestroyed()
    )
      mainWindow.webContents.send('fleet:state', state)
  },
)
const inspection = new InspectionService(runtimeRoot)
const exportsService = new ExportService(runtimeRoot)
const backup = new BackupService(runtimeRoot)
const camera = new CameraService(
  join(__dirname, 'camera-worker.js'),
  (state) => {
    if (mainWindow && !mainWindow.isDestroyed() && !mainWindow.webContents.isDestroyed())
      mainWindow.webContents.send('camera:state', state)
  },
  (frame) => {
    if (mainWindow && !mainWindow.isDestroyed() && !mainWindow.webContents.isDestroyed())
      mainWindow.webContents.send('camera:frame', frame)
  },
)
const vision = new VisionService(runtimeRoot, app.getPath('userData'), (state) => {
  if (mainWindow && !mainWindow.isDestroyed() && !mainWindow.webContents.isDestroyed())
    mainWindow.webContents.send('vision:state', state)
})
let patrolVisionTask = ''
let navigationVisionTask = ''
const robot = new RobotService(
  runtimeRoot,
  (state) => {
    if (state.navigation) bags.observe(state.navigation)
    if (
      ['starting', 'live'].includes(vision.state.status) &&
      (state.bridge !== 'ready' || vision.sourceIp !== state.config?.cameraIp)
    )
      vision.stop()
    if (
      navigationVisionTask &&
      (state.navigation.task?.id !== navigationVisionTask ||
        terminalTaskStatuses.includes(state.navigation.task.status))
    ) {
      vision.stop('navigation')
      navigationVisionTask = ''
    }
    if (
      patrolVisionTask &&
      (state.navigation.task?.id !== patrolVisionTask ||
        terminalTaskStatuses.includes(state.navigation.task.status))
    ) {
      vision.stop('patrol')
      patrolVisionTask = ''
    }
    if (state.bridge === 'error') bags.interrupt('设备服务异常，录制已结束，请检查导航任务状态')
    if (camera.state.ip && (state.bridge !== 'ready' || camera.state.ip !== state.config?.cameraIp))
      camera.stop()
    if (mainWindow && !mainWindow.webContents.isDestroyed())
      mainWindow.webContents.send('robot:state', state)
  },
  (map) => {
    if (mainWindow && !mainWindow.webContents.isDestroyed())
      mainWindow.webContents.send('mapping:map', map)
  },
)

const patrol = new PatrolService(join(app.getPath('userData'), 'patrol.json'), {
  available: async () => !(await bags.state()).active,
  check: (plan) => {
    const state = robot.state
    const nav = state.navigation
    if (quitting || environment.busy || backup.busy) return '应用退出、环境安装或备份期间不能巡检'
    if (state.bridge !== 'ready' || !state.connected) return '请先连接底盘'
    if (!state.odom.fresh || !state.odom.valid || !state.scan.fresh || !state.scan.valid)
      return '底盘或雷达数据无效、过期'
    if (state.armed || ['starting', 'running', 'stopping'].includes(state.mapping.status))
      return '请先停止遥控或建图'
    if (!nav.confirmed || nav.status !== 'ready') return '请先启动导航并人工确认定位'
    if (nav.mapPath !== plan.goal.path || nav.mapRevision !== plan.goal.mapRevision)
      return '计划地图与当前定位地图或版本不一致'
    const own = patrol.state().runs.find((r) => r.status === 'running' || r.status === 'starting')
    if (nav.task && !terminalTaskStatuses.includes(nav.task.status) && nav.task.id !== own?.taskId)
      return '已有其他导航任务执行中'
    if (nav.blockReason) return nav.blockReason
    if (state.battery?.low) return '电池电量低，请先充电'
    if (plan.goal.waypoints?.some((w) => w.capture) || plan.video || plan.vision) {
      if (!state.config?.cameraIp) return '计划需要摄像头，请先发现摄像头地址'
    }
    return ''
  },
  start: async (plan) => {
    const goal = patrolGoal(plan)
    regions.requireAllowed(plan.goal.path)
    const document = await regions.load(plan.goal.path)
    if (document.revision !== plan.goal.revision || document.mapRevision !== plan.goal.mapRevision)
      throw Error('地图或区域已修改，请重新保存巡检计划')
    if (plan.bag) {
      const disk = statfsSync(app.getPath('userData'))
      if (disk.bavail * disk.bsize < 1024 * 1024 * 1024)
        throw Error('录制前需要至少 1 GB 可用磁盘空间')
    }
    const reason = patrolCheck(plan)
    if (reason) throw Error(reason)
    const previous = await bags.state()
    if (previous.active) throw Error('已有录制正在运行或收尾，请稍候')
    await bags.configure(plan.bag, plan.video)
    try {
      await bags.start(goal, document.frame, document.regions, robot.state.config?.cameraIp ?? '')
      const latest = patrolCheck(plan)
      if (latest || quitting) throw Error(latest || '应用正在退出')
      const id = await robot.sendNavigationGoal(goal)
      bags.attach(id)
      if (plan.vision) {
        try {
          vision.start('patrol', robot.state.config?.cameraIp ?? '')
          patrolVisionTask = id
        } catch {
          /* Vision is observational; navigation remains under its existing guards. */
        }
      }
      return id
    } catch (error) {
      await bags.stop()
      throw error
    }
  },
  task: (id) =>
    robot.state.navigation.task?.id === id
      ? robot.state.navigation.task
      : (robot.state.navigation.history.find((t) => t.id === id) ?? null),
  cancel: async (id) => {
    if (robot.state.navigation.task?.id === id) await robot.cancelNavigation()
  },
  skip: async (id) => {
    if (robot.state.navigation.task?.id === id) await robot.navigationRouteAction('skip')
  },
})
function patrolCheck(plan: PatrolPlan): string {
  const state = robot.state
  if (quitting || environment.busy || backup.busy || !state.connected || state.bridge !== 'ready')
    return '设备未连接或应用正忙'
  if (
    !state.odom.fresh ||
    !state.odom.valid ||
    !state.scan.fresh ||
    !state.scan.valid ||
    state.battery?.low ||
    !state.navigation.confirmed ||
    state.navigation.status !== 'ready'
  )
    return '传感器或定位未就绪'
  if (
    state.navigation.mapPath !== plan.goal.path ||
    state.navigation.mapRevision !== plan.goal.mapRevision
  )
    return '当前导航地图与计划不一致'
  if (state.navigation.task && !terminalTaskStatuses.includes(state.navigation.task.status))
    return '已有导航任务执行中'
  if (state.armed || ['starting', 'running', 'stopping'].includes(state.mapping.status))
    return '遥控或建图正在运行'
  return state.navigation.blockReason || ''
}

function confirmDiscard(proceed: () => void): void {
  if (!mainWindow || closePrompt) return
  closePrompt = true
  robot.halt()
  void dialog
    .showMessageBox(mainWindow, {
      type: 'warning',
      title: '内容尚未保存',
      message: `退出会丢失当前未保存的${regionsDirty ? '区域编辑' : '地图'}。`,
      detail: '选择“返回保存”后，可在对应页面保存内容。',
      buttons: ['返回保存', '放弃并退出'],
      defaultId: 0,
      cancelId: 0,
    })
    .then(({ response }) => {
      closePrompt = false
      if (response === 1) {
        allowClose = true
        proceed()
      }
    })
    .catch(() => {
      closePrompt = false
    })
}

function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 840,
    minWidth: 960,
    minHeight: 680,
    title: 'fanmao_bot',
    icon: devUrl
      ? join(__dirname, '../../src/renderer/public/fanmao-logo.png')
      : join(__dirname, '../renderer/fanmao-logo.png'),
    backgroundColor: '#f5f7fa',
    show: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: join(__dirname, '../preload/index.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
    },
  })

  mainWindow.once('ready-to-show', () => mainWindow?.show())
  mainWindow.on('blur', () => robot.stop())
  mainWindow.on('close', (event) => {
    robot.halt()
    if (!allowClose && (robot.state.mapping.unsaved || regionsDirty)) {
      event.preventDefault()
      confirmDiscard(() => mainWindow?.close())
    }
  })
  mainWindow.webContents.on('render-process-gone', () => {
    void fleet.command({ type: 'stop-all' }).catch(() => {})
    patrol.arm(false)
    bags.interrupt('界面进程异常，录制已结束')
    monitor.stop()
    camera.stop()
    vision.stop()
    robot.halt()
  })
  mainWindow.on('unresponsive', () => {
    void fleet.command({ type: 'stop-all' }).catch(() => {})
    patrol.arm(false)
    camera.stop()
    vision.stop()
    robot.halt()
  })
  mainWindow.webContents.on('did-start-loading', () => {
    patrol.arm(false)
    bags.interrupt('界面重新加载，录制已结束')
    monitor.stop()
    camera.stop()
    vision.stop()
    robot.halt()
  })
  mainWindow.webContents.on('will-prevent-unload', (event) => {
    // The renderer blocks reloads with pending edits. An explicitly confirmed
    // window close may proceed through the same beforeunload guard.
    if (allowClose) event.preventDefault()
  })
  mainWindow.on('closed', () => {
    monitor.stop()
    mainWindow = null
    vision.stop()
    camera.stop()
  })
  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  mainWindow.webContents.on('will-navigate', (event) => event.preventDefault())

  if (devUrl) void mainWindow.loadURL(devUrl)
  else void mainWindow.loadFile(join(__dirname, '../renderer/index.html'))
}

if (!app.requestSingleInstanceLock()) {
  app.quit()
} else {
  app.on('second-instance', () => {
    if (mainWindow?.isMinimized()) mainWindow.restore()
    mainWindow?.show()
    mainWindow?.focus()
  })

  void app.whenReady().then(() => {
    protocol.handle('fanmao-video', (request) =>
      createVideoResponse(request, (id, file) => bags.videoFile(id, file)),
    )
    session.defaultSession.setPermissionRequestHandler((_contents, _permission, callback) =>
      callback(false),
    )
    session.defaultSession.setPermissionCheckHandler(() => false)
    session.defaultSession.webRequest.onHeadersReceived((details, callback) => {
      const csp = [
        "default-src 'self'",
        `script-src 'self'${devUrl ? " 'unsafe-inline'" : ''}`,
        `style-src 'self'${devUrl ? " 'unsafe-inline'" : ''}`,
        "img-src 'self' data:",
        "media-src 'self' fanmao-video:",
        `connect-src 'self'${devUrl ? ` ${new URL(devUrl).origin.replace('http:', 'ws:')}` : ''}`,
        "object-src 'none'",
        "base-uri 'none'",
      ].join('; ')
      callback({
        responseHeaders: { ...details.responseHeaders, 'Content-Security-Policy': [csp] },
      })
    })

    ipcMain.handle('app:get-info', (event): AppInfo => {
      if (!mainWindow || event.senderFrame !== mainWindow.webContents.mainFrame) {
        throw new Error('Unsupported IPC sender')
      }
      return { name: app.getName(), version: app.getVersion(), platform: process.platform }
    })

    const trusted = (event: Electron.IpcMainEvent | Electron.IpcMainInvokeEvent) => {
      if (!mainWindow || event.senderFrame !== mainWindow.webContents.mainFrame)
        throw new Error('Unsupported IPC sender')
    }
    const photoId = (id: unknown): string => {
      if (typeof id !== 'string' || !id.length || id.length > 192) throw new Error('无效的照片标识')
      return id
    }
    const requireBackupIdle = (installing = false) => {
      if (fleet.hasRealSessions()) throw Error('请先断开车队实车会话')
      if (!installing && environment.busy) throw new Error('正在安装运行环境，请稍候')
      const state = robot.state
      if (
        regionsDirty ||
        state.mapping.unsaved ||
        state.mapping.saving ||
        ['starting', 'running', 'stopping'].includes(state.mapping.status) ||
        state.navigation.mapPath ||
        !['idle', 'error'].includes(state.navigation.status) ||
        state.armed
      )
        throw new Error('请先保存地图和区域、停止遥控，并关闭建图与导航环境')
    }
    ipcMain.handle(
      'monitor:snapshot',
      (event, selection: { kind: MonitorKind; name: string } | null, refresh: boolean) => {
        trusted(event)
        if (environment.busy) throw new Error('正在安装运行环境，请稍候')
        return monitor.read(selection, refresh === true)
      },
    )
    ipcMain.handle('bag:state', (event) => {
      trusted(event)
      return bags.state()
    })
    ipcMain.handle('bag:configure', (event, enabled: boolean, videoEnabled?: boolean) => {
      trusted(event)
      return bags.configure(enabled, videoEnabled)
    })
    ipcMain.handle('bag:stop', (event) => {
      trusted(event)
      return bags.stop()
    })
    ipcMain.handle('bag:cancel-replay', (event) => {
      trusted(event)
      bags.cancelReplay()
    })
    ipcMain.handle('bag:read', (event, id: string) => {
      trusted(event)
      return bags.replay(id)
    })
    ipcMain.handle('bag:delete', (event, id: string) => {
      trusted(event)
      return bags.remove(id)
    })
    ipcMain.handle('bag:import', async (event) => {
      trusted(event)
      const result = await dialog.showOpenDialog({
        title: '导入录制：选择含 metadata.yaml 的 bag 目录',
        properties: ['openDirectory'],
      })
      return result.canceled ? null : bags.transfer(null, result.filePaths[0])
    })
    ipcMain.handle('bag:export', async (event, id: string) => {
      trusted(event)
      const result = await dialog.showOpenDialog({
        title: '选择录制导出位置',
        properties: ['openDirectory', 'createDirectory'],
      })
      if (result.canceled) return null
      await bags.transfer(id, result.filePaths[0])
      return result.filePaths[0]
    })
    ipcMain.handle('monitor:stop', (event) => {
      trusted(event)
      monitor.stop()
    })
    ipcMain.handle('monitor:export', async (event) => {
      trusted(event)
      if (!mainWindow || !monitor.snapshot) throw new Error('请先读取运行监视数据')
      const snapshot = structuredClone(monitor.snapshot)
      const result = await dialog.showSaveDialog(mainWindow, {
        title: '导出运行监视快照',
        defaultPath: `fanmao-ros-monitor-${Date.now()}.json`,
        filters: [{ name: 'JSON 快照', extensions: ['json'] }],
        properties: ['showOverwriteConfirmation'],
      })
      if (result.canceled || !result.filePath) return null
      await writeFile(
        result.filePath,
        JSON.stringify(
          {
            version: app.getVersion(),
            mode: 'read-only',
            note: '消息数组和目录可能截断；已发现资源不等于运行正常。',
            snapshot,
          },
          null,
          2,
        ),
        { mode: 0o600 },
      )
      return result.filePath
    })
    ipcMain.handle('environment:check', (event) => {
      trusted(event)
      return environment.check()
    })
    ipcMain.handle('environment:state', (event) => {
      trusted(event)
      return environment.state()
    })
    ipcMain.handle('environment:install', async (event) => {
      trusted(event)
      requireBackupIdle(true)
      if (robot.state.connected || robot.state.bridge === 'starting')
        throw new Error('请先断开设备连接，再安装运行环境')
      if (vision.state.status === 'installing') throw Error('视觉环境安装中，请稍候')
      return environment.install(() => {
        requireBackupIdle(true)
        if (robot.state.connected || robot.state.bridge === 'starting')
          throw new Error('请先断开设备连接')
      })
    })
    ipcMain.handle('backup:export', async (event, paths: string[], routes: BackupRoute[]) => {
      trusted(event)
      requireBackupIdle()
      if (!mainWindow) return null
      if (!Array.isArray(paths) || paths.length < 1 || paths.length > 100)
        throw new Error('请选择 1～100 张地图')
      paths.forEach((path) => regions.requireAllowed(path))
      return backup.exclusive(async () => {
        const result = await dialog.showSaveDialog(mainWindow!, {
          title: '导出地图与路线备份',
          defaultPath: `fanmao-maps-${new Date().toISOString().slice(0, 10)}.zip`,
          properties: ['showOverwriteConfirmation'],
          filters: [{ name: 'fanmao_bot 地图与路线备份', extensions: ['zip'] }],
        })
        if (result.canceled || !result.filePath) return null
        requireBackupIdle()
        return backup.export(paths, routes, result.filePath)
      })
    })
    ipcMain.handle('backup:choose', async (event) => {
      trusted(event)
      requireBackupIdle()
      if (!mainWindow) return null
      return backup.exclusive(async () => {
        const result = await dialog.showOpenDialog(mainWindow!, {
          title: '预览地图与路线备份',
          properties: ['openFile'],
          filters: [{ name: 'fanmao_bot 地图与路线备份', extensions: ['zip'] }],
        })
        if (result.canceled || !result.filePaths[0]) return null
        return backup.inspect(result.filePaths[0])
      })
    })
    ipcMain.handle('backup:restore', async (event, token: string) => {
      trusted(event)
      requireBackupIdle()
      if (typeof token !== 'string' || token.length > 64) throw new Error('无效的备份标识')
      return backup.exclusive(async () => {
        const result = await backup.restore(token)
        result.maps.forEach((path) => regions.allowFile(path))
        return result
      })
    })
    const exportBundle = (kind: 'diagnostic' | 'report', taskId?: string) =>
      exportsService.exclusive(async () => {
        if (!mainWindow) return null
        const selection = await dialog.showSaveDialog(mainWindow, {
          title: kind === 'diagnostic' ? '导出诊断包' : '导出巡检报告',
          defaultPath: join(app.getPath('documents'), `fanmao-${kind}-${Date.now()}.zip`),
          filters: [{ name: 'ZIP 压缩包', extensions: ['zip'] }],
          properties: ['showOverwriteConfirmation'],
        })
        if (selection.canceled || !selection.filePath) return null
        // Only IDs come from the renderer; snapshots and output paths are owned by main.
        const state = structuredClone(robot.state)
        if (kind === 'report') {
          const task = state.navigation.history.find((item) => item.id === taskId)
          const active = state.navigation.task
          if (
            (task && !terminalTaskStatuses.includes(task.status)) ||
            (active && active.id === taskId && !terminalTaskStatuses.includes(active.status))
          )
            throw new Error('请等待任务结束后再导出报告')
          return exportsService.write({
            method: kind,
            destination: selection.filePath,
            taskId,
            task,
            domainId: state.config?.domainId ?? 0,
          })
        }
        return exportsService.write({
          method: kind,
          destination: selection.filePath,
          state,
          camera: structuredClone(camera.state),
          environment: {
            appVersion: app.getVersion(),
            platform: process.platform,
            kernel: release(),
            architecture: arch(),
            electron: process.versions.electron,
            node: process.versions.node,
            capturedAt: new Date().toISOString(),
          },
        })
      })
    ipcMain.handle('exports:diagnostic', (event) => {
      trusted(event)
      return exportBundle('diagnostic')
    })
    ipcMain.handle('exports:report', (event, taskId: unknown) => {
      trusted(event)
      if (typeof taskId !== 'string' || !taskId.length || taskId.length > 128)
        throw new Error('无效的任务标识')
      return exportBundle('report', taskId)
    })
    ipcMain.handle('inspection:photos', (event, taskId: string) => {
      trusted(event)
      if (typeof taskId !== 'string' || !taskId.length || taskId.length > 128)
        throw new Error('无效的任务标识')
      return inspection.list(taskId)
    })
    ipcMain.handle('inspection:read-photo', (event, id: string) => {
      trusted(event)
      return inspection.read(photoId(id))
    })
    ipcMain.handle('inspection:reveal-photo', async (event, id: string) => {
      trusted(event)
      shell.showItemInFolder(await inspection.reveal(photoId(id)))
    })
    ipcMain.handle('vision:state', (event) => {
      trusted(event)
      return vision.state
    })
    ipcMain.handle('vision:check', (event) => {
      trusted(event)
      return vision.check()
    })
    ipcMain.handle('vision:install', (event, device: 'cpu' | 'gpu') => {
      trusted(event)
      if (robot.state.connected || robot.state.navigation.mapPath || environment.busy)
        throw Error('请先断开设备并关闭导航环境后安装')
      vision.install(device)
    })
    ipcMain.handle('vision:start', (event, device: 'auto' | 'cpu' | 'gpu', taskId?: string) => {
      trusted(event)
      if (robot.state.bridge !== 'ready') throw Error('请先连接设备')
      if (
        taskId &&
        (robot.state.navigation.task?.id !== taskId ||
          terminalTaskStatuses.includes(robot.state.navigation.task.status))
      )
        throw Error('导航任务已结束')
      vision.start(taskId ? 'navigation' : 'preview', robot.state.config?.cameraIp ?? '', device)
      if (taskId) navigationVisionTask = taskId
      if (camera.state.status === 'idle') camera.start(robot.state.config?.cameraIp ?? '')
    })
    ipcMain.handle('vision:stop', (event) => {
      trusted(event)
      vision.stop()
      navigationVisionTask = ''
      patrolVisionTask = ''
    })
    ipcMain.handle('camera:state', (event) => {
      trusted(event)
      return camera.state
    })
    ipcMain.handle('camera:start', (event) => {
      trusted(event)
      if (robot.state.bridge !== 'ready') throw new Error('设备服务尚未就绪')
      camera.start(robot.state.config?.cameraIp ?? '')
    })
    ipcMain.handle('camera:stop', (event) => {
      trusted(event)
      camera.stop()
    })
    ipcMain.on('camera:ack', (event, session: number, sequence: number, valid: boolean) => {
      try {
        trusted(event)
        camera.acknowledge(session, sequence, valid === true)
      } catch {
        // Ignore stale acknowledgments from a disposed frame or unsupported sender.
      }
    })
    ipcMain.handle('robot:get-state', (event) => {
      trusted(event)
      return robot.state
    })
    ipcMain.handle('diagnostics:get-incident', (event, id: string) => {
      trusted(event)
      if (typeof id !== 'string' || id.length > 64) throw new Error('无效的故障记录标识')
      return robot.getFaultIncident(id)
    })
    ipcMain.handle('chassis-config:read', (event, key: ChassisParameterKey) => {
      trusted(event)
      if (!mainWindow?.isFocused()) throw new Error('请在当前窗口读取底盘参数')
      if (!chassisParameterKeys.includes(key)) throw new Error('该底盘参数不在白名单中')
      return robot.readChassisParameter(key)
    })
    ipcMain.handle('chassis-config:write', (event, key: ChassisParameterKey, value: number) => {
      trusted(event)
      if (!mainWindow?.isFocused()) throw new Error('请在当前窗口明确写入底盘参数')
      if (
        !chassisParameterKeys.includes(key) ||
        typeof value !== 'number' ||
        !Number.isFinite(value)
      )
        throw new Error('无效的底盘参数写入请求')
      return robot.writeChassisParameter(key, value)
    })
    ipcMain.handle('devices:discover', (event) => {
      trusted(event)
      return robot.discoverDeviceAddresses()
    })
    ipcMain.handle('robot:connect', async (event) => {
      trusted(event)
      if (fleet.hasRealSessions()) throw Error('车队实车会话正在使用，请先在车队管理中断开')
      await environment.state()
      if (environment.busy || vision.state.status === 'installing')
        throw new Error('环境安装期间不能连接设备，请等待安装完成')
      return robot.connect()
    })
    ipcMain.handle('robot:disconnect', (event) => {
      trusted(event)
      camera.stop()
      return robot.disconnect()
    })
    ipcMain.handle('robot:arm', (event) => {
      trusted(event)
      if (backup.busy) throw new Error('备份或恢复中，请稍候')
      if (environment.busy) throw new Error('正在安装运行环境，请稍候')
      return robot.arm(() => mainWindow?.isFocused() === true)
    })
    ipcMain.handle('robot:stop', (event) => {
      trusted(event)
      return robot.stopAndConfirm()
    })
    ipcMain.on('robot:drive', (event, command: DriveCommand) => {
      try {
        trusted(event)
        robot.drive(command, mainWindow?.isFocused() === true)
      } catch {
        robot.stop()
      }
    })
    ipcMain.handle('mapping:get-map', (event) => {
      trusted(event)
      return robot.map
    })
    ipcMain.handle('mapping:start', (event, discardUnsaved: unknown) => {
      trusted(event)
      if (backup.busy) throw new Error('备份或恢复中，请稍候')
      if (environment.busy) throw new Error('正在安装运行环境，请稍候')
      return robot.startMapping(discardUnsaved === true)
    })
    ipcMain.handle('mapping:stop', (event) => {
      trusted(event)
      return robot.stopMapping()
    })
    ipcMain.handle('mapping:save', (event, name: string) => {
      trusted(event)
      return robot.saveMap(name)
    })
    ipcMain.handle('mapping:open-folder', async (event) => {
      trusted(event)
      const directory = robot.state.mapping.mapsDirectory
      if (!directory) throw new Error('地图目录尚未就绪')
      await mkdir(directory, { recursive: true })
      const error = await shell.openPath(directory)
      if (error) throw new Error(error)
    })
    ipcMain.handle('regions:list-maps', (event) => {
      trusted(event)
      return regions.list()
    })
    const chooseMapFile = async (owner: BrowserWindow) => {
      const result = await dialog.showOpenDialog(owner, {
        title: '选择已保存的地图 YAML',
        properties: ['openFile'],
        filters: [{ name: '地图 YAML', extensions: ['yaml', 'yml'] }],
      })
      const path = result.canceled ? null : result.filePaths[0]
      if (path) regions.allowFile(path)
      return path
    }
    ipcMain.handle('regions:choose-map', (event) => {
      trusted(event)
      return mainWindow ? chooseMapFile(mainWindow) : null
    })
    ipcMain.handle('regions:load', (event, path: string) => {
      trusted(event)
      return regions.load(path)
    })
    ipcMain.handle('regions:save', (event, document: RegionSave) => {
      trusted(event)
      if (backup.busy) throw new Error('备份或恢复中，请稍候')
      if (environment.busy) throw new Error('正在安装运行环境，请稍候')
      return regions.save(document)
    })
    ipcMain.on('regions:dirty', (event, dirty: unknown) => {
      trusted(event)
      regionsDirty = dirty === true
    })
    ipcMain.handle(
      'navigation:start',
      (event, path: string, revision: string, automatic: unknown) => {
        trusted(event)
        if (backup.busy) throw new Error('备份或恢复中，请稍候')
        if (environment.busy) throw new Error('正在安装运行环境，请稍候')
        regions.requireAllowed(path)
        return robot.startNavigation(path, revision, automatic === true)
      },
    )
    ipcMain.handle('navigation:auto-localize', (event) => {
      trusted(event)
      return robot.autoLocalize()
    })
    ipcMain.handle('navigation:initial-pose', (event, pose: ParkingPose) => {
      trusted(event)
      return robot.setInitialPose(pose)
    })
    ipcMain.handle('navigation:confirm', (event) => {
      trusted(event)
      return robot.confirmLocalization()
    })
    ipcMain.handle('navigation:goal', async (event, goal: NavigationGoal) => {
      trusted(event)
      if (patrol.state().runs.some((r) => ['starting', 'running'].includes(r.status)))
        throw Error('请先取消当前自动巡检')
      if (!mainWindow?.isFocused()) throw new Error('请在当前窗口明确下发导航任务')
      regions.requireAllowed(goal?.path)
      const document = await regions.load(goal.path)
      await bags.start(goal, document.frame, document.regions, robot.state.config?.cameraIp ?? '')
      try {
        if (quitting || !mainWindow?.isFocused()) throw new Error('请保持当前窗口聚焦后下发任务')
        const id = await robot.sendNavigationGoal(goal)
        bags.attach(id)
        return id
      } catch (error) {
        await bags.stop()
        throw error
      }
    })
    ipcMain.handle('navigation:pause-route', (event) => {
      trusted(event)
      return robot.pauseNavigationRoute()
    })
    ipcMain.handle('navigation:resume-route', (event) => {
      trusted(event)
      return robot.resumeNavigationRoute()
    })
    ipcMain.handle('navigation:route-action', (event, action: 'retry' | 'skip') => {
      trusted(event)
      if (!mainWindow?.isFocused()) throw new Error('请在当前窗口确认巡航操作')
      if (!['retry', 'skip'].includes(action)) throw new Error('无效巡航操作')
      return robot.navigationRouteAction(action)
    })
    ipcMain.handle('navigation:cancel', (event) => {
      trusted(event)
      return robot.cancelNavigation()
    })
    ipcMain.handle('navigation:stop', (event) => {
      trusted(event)
      return robot.stopNavigation()
    })

    ipcMain.handle('patrol:state', (event) => {
      trusted(event)
      return patrol.state()
    })
    ipcMain.handle('patrol:save', (event, plan: PatrolPlan) => {
      trusted(event)
      regions.requireAllowed(plan?.goal?.path)
      return patrol.save(plan)
    })
    ipcMain.handle('patrol:remove', (event, id: string) => {
      trusted(event)
      return patrol.remove(id)
    })
    ipcMain.handle('patrol:arm', (event, enabled: boolean) => {
      trusted(event)
      if (typeof enabled !== 'boolean') throw Error('开关无效')
      if (enabled && !mainWindow?.isFocused()) throw Error('请在当前窗口确认启用')
      return patrol.arm(enabled)
    })
    ipcMain.handle('patrol:run', (event, id: string) => {
      trusted(event)
      if (!mainWindow?.isFocused()) throw Error('请在当前窗口下发巡检')
      return patrol.run(id)
    })
    ipcMain.handle('patrol:cancel', (event) => {
      trusted(event)
      return patrol.cancel()
    })
    ipcMain.handle('fleet:state', (event) => {
      trusted(event)
      return fleet.state()
    })
    ipcMain.handle('fleet:command', (event, command: FleetCommand) => {
      trusted(event)
      if (!command || JSON.stringify(command).length > 100000) throw Error('车队请求无效或过大')
      const controlsReal =
        fleet.state().vehicles.some((v) => v.mode === 'real') ||
        (command.type === 'vehicle-save' && command.vehicle?.mode === 'real')
      if (command.type !== 'stop-all' && (quitting || (controlsReal && !mainWindow?.isFocused())))
        throw Error('请在当前窗口操作车队')
      if (command.type !== 'stop-all' && (backup.busy || environment.busy))
        throw Error('备份或环境安装中，请稍候')
      if (
        command.type === 'connect' &&
        fleet.state().vehicles.find((v) => v.id === command.id)?.mode === 'real' &&
        (robot.state.connected ||
          robot.state.navigation.mapPath ||
          robot.state.mapping.status === 'running')
      )
        throw Error('请先关闭原单车导航环境并断开设备，避免重复控制')
      return fleet.command(command)
    })
    ipcMain.handle('fleet:map', async (event, savedPath?: string) => {
      trusted(event)
      const owner = mainWindow
      const mode = fleet.mode()
      if (!owner?.isFocused()) throw Error('请在当前窗口选择场地地图')
      const requireIdle = () => {
        if (quitting || owner.isDestroyed()) throw Error('车队窗口已关闭')
        if (backup.busy) throw Error('备份或恢复中，请稍候再选择场地地图')
        if (environment.busy) throw Error('正在安装运行环境，请稍候再选择场地地图')
      }
      requireIdle()
      const path = savedPath === undefined ? await chooseMapFile(owner) : savedPath
      if (path === null) return null
      // Check again after a native dialog, which can outlive a busy-state change.
      requireIdle()
      const document = await regions.load(path)
      requireIdle()
      return fleet.useMap(document, mode)
    })
    createWindow()
    fleet.begin()
    robot.start()
    patrol.begin()
    app.on('activate', () => {
      if (BrowserWindow.getAllWindows().length === 0) createWindow()
    })
  })
}

app.on('before-quit', (event) => {
  if (quitting) return
  event.preventDefault()
  if (!allowClose && mainWindow && (robot.state.mapping.unsaved || regionsDirty)) {
    confirmDiscard(() => app.quit())
    return
  }
  quitting = true
  vision.stop()
  patrol.stop()
  monitor.stop()
  camera.stop()
  void Promise.allSettled([robot.shutdown(), bags.shutdown(), fleet.shutdown()]).finally(() =>
    app.quit(),
  )
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit()
})
