import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process'
import { createInterface } from 'node:readline'
import { join } from 'node:path'
import { stripVTControlCharacters } from 'node:util'
import {
  initialRobotState,
  type DriveCommand,
  type FaultIncident,
  type RobotState,
} from '../shared/robot'
import type { MapFrame, SavedMap } from '../shared/mapping'
import type { NavigationGoal } from '../shared/navigation'
import type { ParkingPose } from '../shared/regions'
import type { ChassisParameterKey, ChassisParameterResult } from '../shared/desktop-api'

export class RobotService {
  state: RobotState = structuredClone(initialRobotState)
  map: MapFrame | null = null
  private child: ChildProcessWithoutNullStreams | null = null
  private sequence = 0
  private lastState = 0
  private generation = 0
  private closing = false
  private watchdog: NodeJS.Timeout | null = null
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (error: Error) => void; timer: NodeJS.Timeout }
  >()

  constructor(
    private root: string,
    private changed: (state: RobotState) => void,
    private mapChanged: (map: MapFrame | null) => void,
    private runtime: { environment?: NodeJS.ProcessEnv; launcher?: string } = {},
  ) {}

  start(): void {
    if (this.child || this.closing) return
    this.map = null
    this.mapChanged(null)
    this.state = { ...this.state, bridge: 'starting', blockReason: '正在加载 ROS 设备服务' }
    this.changed(this.state)
    this.lastState = Date.now()
    const child = spawn(
      'bash',
      [join(this.root, this.runtime.launcher || 'tools/run-backend.sh')],
      {
        cwd: this.root,
        stdio: ['pipe', 'pipe', 'pipe'],
        env: {
          ...process.env,
          ...this.runtime.environment,
          PYTHONUNBUFFERED: '1',
          RCUTILS_LOGGING_USE_STDOUT: '0',
        },
      },
    )
    this.child = child
    const stdout = createInterface({ input: child.stdout })
    const stderr = createInterface({ input: child.stderr })
    stdout.on('line', (line) => {
      try {
        const message = JSON.parse(line)
        if (message.type === 'state') {
          this.lastState = Date.now()
          this.state = message.state as RobotState
          this.changed(this.state)
        } else if (message.type === 'map') {
          this.map = message.map as MapFrame | null
          this.mapChanged(this.map)
        } else if (message.type === 'reply') {
          const request = this.pending.get(message.id)
          if (!request) return
          this.pending.delete(message.id)
          clearTimeout(request.timer)
          if (message.error) request.reject(new Error(message.error))
          else request.resolve(message.result)
        }
      } catch {
        this.log(line)
      }
    })
    stderr.on('line', (line) => this.log(line))
    child.stdin.on('error', () => this.fail('设备服务通信中断'))
    child.on('error', (error) => this.fail(`设备服务启动失败：${error.message}`))
    child.once('exit', (code) => {
      this.child = null
      stdout.close()
      stderr.close()
      if (this.watchdog) clearInterval(this.watchdog)
      this.watchdog = null
      this.fail(`设备服务已退出（${code ?? 'signal'}）；请查看下方日志并重新连接`)
      for (const request of this.pending.values()) {
        clearTimeout(request.timer)
        request.reject(new Error('设备服务已退出'))
      }
      this.pending.clear()
    })
    this.watchdog = setInterval(() => {
      if (Date.now() - this.lastState > (this.state.bridge === 'starting' ? 15000 : 1500)) {
        this.halt()
        this.fail('设备服务无响应，遥控已锁定；请检查小车是否停稳')
      } else if (this.state.bridge === 'ready') {
        try {
          this.send('navigation.heartbeat', { sentAt: Date.now() })
        } catch {
          /* Bridge offline. */
        }
      }
    }, 300)
  }

  private log(message: string): void {
    this.state = {
      ...this.state,
      logs: [
        ...this.state.logs,
        {
          time: new Date().toLocaleTimeString('zh-CN'),
          message: stripVTControlCharacters(message).slice(-600),
        },
      ].slice(-12),
    }
    this.changed(this.state)
  }

  private fail(reason: string): void {
    this.state = {
      ...this.state,
      bridge: 'error',
      armed: false,
      canArm: false,
      connected: false,
      blockReason: reason,
      pose: null,
      nearest: null,
      odom: { ...this.state.odom, fresh: false },
      scan: { ...this.state.scan, fresh: false },
      command: { linear: 0, angular: 0 },
      mapping: {
        ...this.state.mapping,
        mapFresh: false,
        pose: null,
        status: this.state.mapping.status === 'idle' ? 'idle' : 'error',
        error: reason,
      },
      navigation: {
        ...this.state.navigation,
        status: this.state.navigation.status === 'idle' ? 'idle' : 'error',
        pose: null,
        scanPoints: [],
        canNavigate: false,
        canConfirm: false,
        confirmed: false,
        error: reason,
        blockReason: reason,
      },
    }
    this.changed(this.state)
  }

  private send(method: string, params: unknown = {}, id?: number): void {
    if (!this.child?.stdin.writable) throw new Error('设备服务尚未就绪')
    this.child.stdin.write(JSON.stringify({ method, params, id }) + '\n')
  }

  private request<T>(
    method: string,
    params: unknown = {},
    timeout = 15000,
    haltOnTimeout = true,
  ): Promise<T> {
    const id = ++this.sequence
    return new Promise<T>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id)
        if (haltOnTimeout) this.halt()
        reject(new Error('设备操作超时，请检查连接'))
      }, timeout)
      this.pending.set(id, { resolve: (value) => resolve(value as T), reject, timer })
      try {
        this.send(method, params, id)
      } catch (error) {
        clearTimeout(timer)
        this.pending.delete(id)
        reject(error)
      }
    })
  }

  discoverDeviceAddresses(): Promise<void> {
    return this.request('devices.discover')
  }

  getFaultIncident(id: string): Promise<FaultIncident> {
    return this.request<FaultIncident>('diagnostics.get-incident', { id }, 5000, false)
  }

  readChassisParameter(key: ChassisParameterKey): Promise<ChassisParameterResult> {
    return this.request<ChassisParameterResult>('chassis-config.read', { key }, 7000, false)
  }

  writeChassisParameter(key: ChassisParameterKey, value: number): Promise<ChassisParameterResult> {
    return this.request<ChassisParameterResult>('chassis-config.write', { key, value }, 7000, false)
  }

  async connect(): Promise<void> {
    this.start()
    const deadline = Date.now() + 15000
    while (this.state.bridge === 'starting' && Date.now() < deadline) {
      await new Promise((resolve) => setTimeout(resolve, 50))
    }
    if (this.state.bridge !== 'ready') throw new Error(this.state.blockReason)
    await this.request('connect')
  }

  async disconnect(): Promise<void> {
    this.halt()
    if (this.child) await this.request('disconnect')
  }

  async startNavigation(path: string, mapRevision: string, autoLocalize = false): Promise<void> {
    if (this.state.bridge !== 'ready') throw new Error('设备服务未就绪')
    this.stop()
    await this.request('navigation.start', { path, mapRevision, autoLocalize })
  }

  autoLocalize(): Promise<void> {
    return this.request('navigation.auto-localize')
  }

  setInitialPose(pose: ParkingPose): Promise<void> {
    return this.request('navigation.initial-pose', { pose })
  }
  confirmLocalization(): Promise<void> {
    return this.request('navigation.confirm')
  }
  sendNavigationGoal(goal: NavigationGoal): Promise<string> {
    if (this.state.bridge !== 'ready') return Promise.reject(new Error('设备服务未就绪'))
    return this.request('navigation.goal', { ...goal, sentAt: Date.now() })
  }
  pauseNavigationRoute(): Promise<void> {
    return this.request('navigation.pause')
  }
  resumeNavigationRoute(): Promise<void> {
    return this.request('navigation.resume')
  }
  navigationRouteAction(action: 'retry' | 'skip'): Promise<void> {
    return this.request('navigation.route-action', { action })
  }
  cancelNavigation(): Promise<void> {
    return this.request('navigation.cancel')
  }
  stopNavigation(): Promise<void> {
    return this.request('navigation.stop')
  }

  halt(): void {
    this.stop()
    try {
      this.send('navigation.cancel')
    } catch {
      /* Backend heartbeat also stops navigation. */
    }
  }

  async startMapping(discardUnsaved: boolean): Promise<void> {
    if (this.state.bridge !== 'ready') throw new Error('设备服务未就绪')
    this.stop()
    await this.request('mapping.start', { discardUnsaved })
  }

  async stopMapping(): Promise<void> {
    this.stop()
    await this.request('mapping.stop')
  }

  async saveMap(name: string): Promise<SavedMap> {
    if (typeof name !== 'string' || name.length > 64) throw new Error('地图名称无效')
    this.stop()
    return this.request('mapping.save', { name }, 60000)
  }

  async arm(isFocused: () => boolean): Promise<string> {
    if (!isFocused() || this.state.bridge !== 'ready') throw new Error('请在当前窗口启用遥控')
    const generation = this.generation
    const session = await this.request<string>('arm', { sentAt: Date.now() })
    if (generation !== this.generation || !isFocused()) {
      this.stop()
      throw new Error('窗口状态已改变，请重新启用遥控')
    }
    return session
  }

  drive(command: DriveCommand, focused: boolean): void {
    if (
      !focused ||
      this.state.bridge !== 'ready' ||
      !command ||
      typeof command.session !== 'string' ||
      command.session.length !== 32 ||
      !Number.isSafeInteger(command.sequence) ||
      command.sequence < 0 ||
      ![command.linear, command.angular, command.sentAt].every(Number.isFinite) ||
      Math.abs(command.linear) > 0.1 ||
      Math.abs(command.angular) > 0.4 ||
      Date.now() - command.sentAt > 300 ||
      command.sentAt - Date.now() > 100
    ) {
      this.stop()
      return
    }
    try {
      this.send('drive', command)
    } catch {
      this.stop()
    }
  }

  // Explicit UI stops wait for the bridge reply; lifecycle/watchdog stops remain best-effort.
  stopAndConfirm(): Promise<void> {
    this.generation++
    return this.request('stop', {}, 3000)
  }

  stop(): void {
    this.generation++
    try {
      this.send('stop')
    } catch {
      /* Already offline; the bridge watchdog handles loss. */
    }
  }

  async shutdown(): Promise<void> {
    this.closing = true
    if (this.watchdog) clearInterval(this.watchdog)
    const child = this.child
    if (!child) return
    this.halt()
    try {
      this.send('shutdown')
    } catch {
      child.kill('SIGTERM')
    }
    await new Promise<void>((resolve) => {
      const timer = setTimeout(() => {
        child.kill('SIGTERM')
        resolve()
      }, 6500)
      child.once('exit', () => {
        clearTimeout(timer)
        resolve()
      })
    })
  }
}
