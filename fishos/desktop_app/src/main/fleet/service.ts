import { randomUUID } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import type { FleetAdapter } from './adapters'
import { demoConfiguration, simulatedVehicles } from './demo'
import { clearOf, validPose, validatePlan, validateVehicle } from './validation'
import {
  fleetTerminal,
  type FleetCommand,
  type FleetState,
  type FleetMode,
  type FleetVehicle,
  type FleetRun,
  type FleetLaneRun,
  type FleetLease,
} from '../../shared/fleet'
import type { RegionDocument } from '../../shared/regions'

export type AdapterFactory = (v: FleetVehicle, index: number) => FleetAdapter
const empty = (mode: FleetMode = 'real'): FleetState => ({
  version: 1,
  mode,
  enabled: false,
  error: '',
  vehicles: [],
  map: null,
  stations: [],
  resources: [],
  plans: [],
  runs: [],
  leases: [],
  events: [],
  runtime: [],
})
const isFleetMode = (mode: unknown): mode is FleetMode => mode === 'real' || mode === 'simulated'

export class FleetService {
  private data = empty()
  private inactive: FleetState | null = null
  private adapters = new Map<string, FleetAdapter>()
  private timer?: NodeJS.Timeout
  private ticking = false
  private changing = false
  private closed = false
  private lastTick: number
  private clockJumpPending = false
  private dirty = false
  constructor(
    private file: string,
    private factory: AdapterFactory,
    private changed: (s: FleetState) => void = () => {},
    private clock = Date.now,
  ) {
    this.lastTick = clock()
    if (existsSync(file)) {
      try {
        const raw = readFileSync(file, 'utf8')
        if (raw.length > 128_000_000) throw Error('车队状态文件过大')
        const { inactive, ...active } = JSON.parse(raw) as FleetState & { inactive?: FleetState }
        this.data = this.restore(active)
        if (inactive) {
          this.inactive = this.restore(inactive)
          if (this.inactive.mode === this.data.mode) throw Error('车队模式重复')
        }
      } catch (e) {
        this.data = empty()
        this.data.error = `车队状态无法读取，保留原文件：${String(e)}`
      }
    }
  }
  private restore(saved: FleetState): FleetState {
    if (
      saved.version !== 1 ||
      ![
        saved.vehicles,
        saved.plans,
        saved.stations,
        saved.resources,
        saved.runs,
        saved.leases,
        saved.events,
      ].every(Array.isArray)
    )
      throw Error('车队状态格式不兼容')
    if (
      saved.vehicles.length > 20 ||
      saved.plans.length > 50 ||
      saved.runs.length > 200 ||
      saved.events.length > 500
    )
      throw Error('车队状态超过容量限制')
    saved.vehicles.forEach((v) => validateVehicle(v, saved.vehicles))
    saved.stations.forEach((s) => validPose(s.pose))
    const mode =
      saved.mode ??
      saved.vehicles[0]?.mode ??
      saved.plans[0]?.mode ??
      (saved.map?.path === 'demo' ? 'simulated' : 'real')
    if (!isFleetMode(mode) || saved.vehicles.some((v) => v.mode !== mode))
      throw Error('车队模式与车辆登记不一致')
    const data = { ...saved, mode, enabled: false, runtime: [], error: '' }
    for (const run of data.runs) {
      if (!fleetTerminal.has(run.status)) {
        run.status = 'interrupted'
        run.message = '客户端已重启，任务不自动恢复，请核对车辆和区域'
        run.endedAt = this.clock()
      }
    }
    data.leases.forEach((l) => {
      l.uncertain = true
    })
    return data
  }
  state(): FleetState {
    return structuredClone({
      ...this.data,
      runtime: this.data.vehicles.map((v) => {
        const adapter = this.adapters.get(v.id)
        if (adapter) return { ...adapter.snapshot(), sessionActive: true }
        return {
          id: v.id,
          connected: false,
          ready: false,
          pose: null,
          battery: null,
          message: '尚未连接',
        }
      }),
    })
  }
  hasRealSessions() {
    return this.data.vehicles.some((v) => v.mode === 'real' && this.adapters.has(v.id))
  }
  begin() {
    if (!this.timer)
      this.timer = setInterval(() => {
        void this.tick().catch((e) => this.fault(String(e)))
      }, 200)
  }
  private adapter(id: string) {
    let adapter = this.adapters.get(id)
    if (!adapter) {
      const index = this.data.vehicles.findIndex((v) => v.id === id)
      if (index < 0) throw Error('车辆不存在')
      adapter = this.factory(this.data.vehicles[index], index)
      this.adapters.set(id, adapter)
    }
    return adapter
  }
  private event(runId: string, from: string, to: string, message: string) {
    this.data.events.unshift({ id: randomUUID(), runId, from, to, message, at: this.clock() })
    this.data.events = this.data.events.slice(0, 500)
    this.dirty = true
  }
  private persist() {
    if (this.data.error) throw Error(this.data.error)
    try {
      mkdirSync(dirname(this.file), { recursive: true })
      writeFileSync(
        this.file + '.tmp',
        JSON.stringify({ ...this.data, enabled: false, runtime: [], inactive: this.inactive }),
        { mode: 0o600 },
      )
      renameSync(this.file + '.tmp', this.file)
      this.dirty = false
    } catch (e) {
      this.fault(`车队状态保存失败：${String(e)}`)
      throw e
    }
  }
  private fault(message: string) {
    this.data.error = message
    this.data.enabled = false
    for (const run of this.data.runs.filter((r) => !fleetTerminal.has(r.status)))
      this.interrupt(run, message)
    this.changed(this.state())
  }
  private busy() {
    return this.data.runs.some((r) => !fleetTerminal.has(r.status))
  }
  private vehicleBusy(id: string) {
    return (
      this.data.runs.some(
        (r) => !fleetTerminal.has(r.status) && r.lanes.some((l) => l.vehicleId === id),
      ) || this.data.leases.some((l) => l.vehicleId === id)
    )
  }
  mode() {
    return this.data.mode
  }
  private async switchMode(mode: FleetMode) {
    if (!isFleetMode(mode)) throw Error('车队模式无效')
    if (mode === this.data.mode) return
    if (this.busy() || this.ticking) throw Error('请先结束当前车队的订单，再切换模式')
    if (this.hasRealSessions()) throw Error('请先断开车队实车，再进入模拟工作区')
    await Promise.all([...this.adapters.values()].map((adapter) => adapter.shutdown()))
    if (this.closed) throw Error('车队服务已关闭')
    this.adapters.clear()
    const next = this.inactive ?? empty(mode)
    this.inactive = { ...this.data, enabled: false, runtime: [] }
    this.data = next
  }
  private async connectVehicle(id: string) {
    const map = this.data.map
    const existing = this.adapters.get(id)
    if (this.data.mode === 'simulated' && map?.path !== 'demo' && !existing?.snapshot().connected) {
      const station = this.data.stations.find((s) =>
        this.data.resources.every((region) => clearOf(s.pose, region)),
      )
      if (!map || !station) throw Error('请先导入场地，并保留至少一个位于所有共享区域外的停车站点')
      await this.adapter(id).prepare(map, station.pose)
    }
    await this.adapter(id).connect()
  }
  async useMap(document: RegionDocument, expectedMode = this.data.mode) {
    if (this.closed || expectedMode !== this.data.mode)
      throw Error('车队工作区已切换，请重新选择地图')
    if (this.busy() || this.data.leases.length || this.changing || this.ticking || this.data.error)
      throw Error('请先结束任务并核对释放区域，再切换场地')
    if (this.data.vehicles.some((v) => this.adapters.get(v.id)?.snapshot().connected))
      throw Error('切换场地前请先断开车队车辆')
    const stations = document.regions
      .filter((r) => r.target && (r.kind ?? 'work') === 'work')
      .map((r) => ({ id: r.id, name: r.name, pose: r.target! }))
    if (expectedMode === 'simulated' && !stations.length)
      throw Error('请先在「区域管理」为这张地图保存至少一个带停车位的工作区域')
    const unchanged =
      this.data.map?.path === document.path &&
      this.data.map.mapRevision === document.mapRevision &&
      this.data.map.revision === document.revision
    this.changing = true
    try {
      this.data.map = {
        path: document.path,
        mapRevision: document.mapRevision,
        revision: document.revision,
        frame: document.frame,
        resourceOptions: document.regions
          .filter((r) => (r.kind ?? 'work') === 'work')
          .map((r) => ({ id: r.id, name: r.name, polygon: r.polygon })),
      }
      this.data.stations = stations
      if (!unchanged) {
        this.data.resources = []
        this.data.plans = []
      }
      this.data.enabled = false
      if (expectedMode === 'simulated') {
        if (!this.data.vehicles.length) this.data.vehicles = simulatedVehicles()
        for (const v of this.data.vehicles) await this.connectVehicle(v.id)
      }
      this.persist()
      return this.state()
    } finally {
      this.changing = false
      this.changed(this.state())
    }
  }
  async command(c: FleetCommand): Promise<FleetState> {
    if (!c || typeof c !== 'object' || this.closed) throw Error('车队服务不可用')
    // Stop is synchronous before any outstanding connection/navigation request.
    if (c.type === 'stop-all') {
      this.data.enabled = false
      for (const r of this.data.runs.filter((r) => !fleetTerminal.has(r.status)))
        this.interrupt(r, '用户终止编排并请求所有车辆停车', 'cancelled')
      await Promise.allSettled([...this.adapters.values()].map((a) => a.cancel()))
      if (!this.data.error) this.persist()
      return this.state()
    }
    if (this.data.error) throw Error(this.data.error)
    if (this.changing) throw Error('正在处理车队操作，请稍候')
    if (this.ticking && ['demo', 'clear-demo', 'vehicle-save', 'vehicle-remove'].includes(c.type))
      throw Error('执行器正在处理步骤，请稍后修改车队配置')
    this.changing = true
    try {
      if (c.type === 'switch-mode') {
        await this.switchMode(c.mode)
      } else if (c.type === 'sim-connect-all' || c.type === 'sim-disconnect-all') {
        if (this.data.mode !== 'simulated') throw Error('请先进入模拟工作区')
        if (c.type === 'sim-connect-all') {
          for (const v of this.data.vehicles) await this.connectVehicle(v.id)
        } else {
          if (this.busy() || this.ticking) throw Error('请先结束所有模拟订单')
          await Promise.all([...this.adapters.values()].map((adapter) => adapter.disconnect()))
        }
      } else if (c.type === 'sim-place') {
        const station = this.data.stations.find((s) => s.id === c.stationId)
        if (this.data.mode !== 'simulated' || !this.data.map || !station)
          throw Error('请选择有效的模拟站点')
        if (this.busy() || this.ticking) throw Error('请先结束所有订单，再调整模拟车辆位置')
        const adapter = this.adapters.get(c.id)
        if (!adapter?.snapshot().connected) throw Error('请先连接这台模拟车')
        await adapter.prepare(this.data.map, station.pose)
      } else if (c.type === 'clear-demo') {
        if (this.busy() || this.data.leases.length || this.data.mode !== 'simulated')
          throw Error('请先结束模拟任务并核对区域占用')
        await Promise.all([...this.adapters.values()].map((a) => a.shutdown()))
        this.adapters.clear()
        this.data = empty('simulated')
      } else if (c.type === 'demo') {
        if (
          this.busy() ||
          this.data.leases.length ||
          [...this.adapters.values()].some((a) => a.snapshot().connected)
        )
          throw Error('请先结束任务、释放区域并断开已有车辆，再载入演示')
        const simulation = this.data.mode === 'simulated' ? this.data : this.inactive
        if (simulation?.vehicles.length || simulation?.map)
          throw Error('模拟工作区已有场景，请先清空')
        if (this.data.mode !== 'simulated') await this.switchMode('simulated')
        Object.assign(this.data, demoConfiguration())
        this.data.runs = []
        this.data.events = []
        this.data.enabled = false
        for (const v of this.data.vehicles) await this.adapter(v.id).connect()
        this.event('', '系统', '工作站', '五车模拟场景已载入；不会连接实车')
      } else if (c.type === 'resources-set') {
        if (this.busy() || this.data.leases.length) throw Error('请先结束订单并核对所有区域占用')
        if (
          !Array.isArray(c.ids) ||
          c.ids.length > 100 ||
          c.ids.some((id) => !this.data.map?.resourceOptions?.some((r) => r.id === id))
        )
          throw Error('共享区域选择无效')
        const resources = this.data.map!.resourceOptions!.filter((r) => c.ids.includes(r.id))
        if (
          this.data.mode === 'simulated' &&
          this.data.map?.path !== 'demo' &&
          resources.length &&
          !this.data.stations.some((s) => resources.every((r) => clearOf(s.pose, r)))
        )
          throw Error('请选择至少一个位于所有共享区域外的停车站点作为模拟车起点')
        this.data.resources = resources
      } else if (c.type === 'vehicle-save') {
        if (this.busy() || this.data.leases.length)
          throw Error('请先结束订单并核对区域，再修改车辆登记')
        validateVehicle(c.vehicle, this.data.vehicles)
        if (c.vehicle.mode !== this.data.mode)
          throw Error('实车与模拟车辆不能混合登记，请切换到对应工作区')
        if (this.vehicleBusy(c.vehicle.id) || this.adapters.get(c.vehicle.id)?.snapshot().connected)
          throw Error('车辆执行中或仍连接，请先结束任务并断开')
        const old = this.adapters.get(c.vehicle.id)
        if (old) {
          await old.shutdown()
          this.adapters.delete(c.vehicle.id)
        }
        this.data.vehicles = [
          ...this.data.vehicles.filter((v) => v.id !== c.vehicle.id),
          structuredClone(c.vehicle),
        ]
      } else if (c.type === 'vehicle-remove') {
        if (this.busy() || this.data.leases.length)
          throw Error('请先结束订单并核对区域，再移除车辆')
        if (this.vehicleBusy(c.id) || this.adapters.get(c.id)?.snapshot().connected)
          throw Error('请先结束任务、释放占用并断开车辆')
        if (this.data.plans.some((p) => p.lanes.some((l) => l.vehicleId === c.id)))
          throw Error('请先修改引用该车辆的流程')
        await this.adapters.get(c.id)?.shutdown()
        this.adapters.delete(c.id)
        this.data.vehicles = this.data.vehicles.filter((v) => v.id !== c.id)
      } else if (c.type === 'connect') {
        await this.connectVehicle(c.id)
      } else if (c.type === 'disconnect') {
        for (const r of this.data.runs.filter(
          (r) => !fleetTerminal.has(r.status) && r.lanes.some((l) => l.vehicleId === c.id),
        ))
          this.interrupt(r, '车辆断开，需核对区域占用')
        await this.adapter(c.id).disconnect()
        if (this.data.vehicles.find((v) => v.id === c.id)?.mode === 'real') {
          await this.adapter(c.id).shutdown()
          this.adapters.delete(c.id)
        }
      } else if (
        c.type === 'prepare' ||
        c.type === 'localize-confirm' ||
        c.type === 'navigation-stop'
      ) {
        for (const run of this.data.runs) {
          if (fleetTerminal.has(run.status) || !run.lanes.some((lane) => lane.vehicleId === c.id))
            continue
          if (c.type === 'navigation-stop' || this.data.mode !== 'real')
            throw Error('请先结束该车正在参与的订单')
          if (run.status !== 'paused') throw Error('请先暂停该车正在参与的订单，再重新定位')
          if (run.lanes.some((lane) => lane.phase === 'stopping' || lane.taskId !== null))
            throw Error('请等待所有参与车辆停车确认后再重新定位')
        }
        if (c.type === 'prepare') {
          if (!this.data.map || this.data.map.path === 'demo') throw Error('请先载入实际地图')
          validPose(c.pose)
          await this.adapter(c.id).prepare(this.data.map, c.pose)
        } else if (c.type === 'navigation-stop') await this.adapter(c.id).stopNavigation()
        else await this.adapter(c.id).confirm()
      } else if (c.type === 'plan-save') {
        if (c.plan.mode !== this.data.mode) throw Error('流程模式必须与当前工作区一致')
        validatePlan(c.plan, this.data)
        const p = structuredClone(c.plan)
        p.id ||= randomUUID()
        if (this.data.plans.length >= 50 && !this.data.plans.some((p0) => p0.id === p.id))
          throw Error('最多保存 50 个流程')
        this.data.plans = [...this.data.plans.filter((x) => x.id !== p.id), p]
      } else if (c.type === 'plan-remove') {
        this.data.plans = this.data.plans.filter((p) => p.id !== c.id)
      } else if (c.type === 'enqueue') {
        const plan = this.data.plans.find((p) => p.id === c.planId)
        if (!plan || plan.mode !== this.data.mode) throw Error('当前工作区没有该流程')
        validatePlan(plan, this.data)
        if (!Number.isInteger(c.priority) || c.priority < 0 || c.priority > 9)
          throw Error('优先级应为 0～9')
        if (this.data.runs.filter((r) => !fleetTerminal.has(r.status)).length >= 20)
          throw Error('待执行及运行中的订单最多 20 个')
        const run: FleetRun = {
          id: randomUUID(),
          name: plan.name,
          plan: structuredClone(plan),
          map: this.data.map
            ? {
                path: this.data.map.path,
                mapRevision: this.data.map.mapRevision,
                revision: this.data.map.revision,
              }
            : null,
          stations: structuredClone(this.data.stations),
          status: 'queued',
          priority: c.priority,
          createdAt: this.clock(),
          startedAt: null,
          endedAt: null,
          message: '等待调度和可用车辆',
          lanes: [],
          signals: [],
        }
        this.data.runs.unshift(run)
        let historySlots = 200 - this.data.runs.filter((r) => !fleetTerminal.has(r.status)).length
        this.data.runs = this.data.runs.filter(
          (r) => !fleetTerminal.has(r.status) || historySlots-- > 0,
        )
        this.event(run.id, '工作站', '调度', '订单已入队')
      } else if (c.type === 'dispatch') {
        if (typeof c.enabled !== 'boolean') throw Error('调度开关无效')
        this.data.enabled = c.enabled
      } else if (c.type === 'run') {
        const r = this.data.runs.find((r) => r.id === c.id)
        if (!r || fleetTerminal.has(r.status)) throw Error('订单已结束或不存在')
        if (c.action === 'cancel') this.interrupt(r, '用户取消订单，区域需核对', 'cancelled')
        else if (c.action === 'pause') {
          if (r.status !== 'running') throw Error('仅运行中的订单可以暂停；排队订单可取消')
          this.pause(r, '用户暂停订单')
        } else if (c.action === 'resume') {
          if (r.status !== 'paused' || r.lanes.some((l) => l.phase === 'stopping'))
            throw Error('请等待停车确认后再继续')
          if (r.lanes.some((l) => !this.adapter(l.vehicleId).snapshot().ready))
            throw Error('所有参与车辆需重新就绪')
          r.status = 'running'
          r.message = '继续执行'
          this.event(r.id, '工作站', '调度', '继续订单')
          r.lanes
            .filter((l) => l.phase === 'waiting')
            .forEach((l) => {
              l.stepStartedAt = this.clock()
            })
        } else throw Error('订单操作无效')
      } else if (c.type === 'confirm') {
        const r = this.data.runs.find((r) => r.id === c.runId),
          lane = r?.lanes.find((l) => l.laneId === c.laneId)
        const step = r?.plan.lanes.find((l) => l.id === c.laneId)?.steps[lane?.cursor ?? -1]
        if (
          r?.status !== 'running' ||
          !lane ||
          lane.phase !== 'confirm' ||
          step?.kind !== 'confirm' ||
          step.id !== c.stepId
        )
          throw Error('确认步骤已失效，请刷新订单')
        this.event(r.id, '操作员', lane.vehicleId, `已确认：${step.name}`)
        this.advance(lane)
      } else if (c.type === 'release') {
        const lease = this.data.leases.find((l) => l.resourceId === c.resourceId)
        if (!lease || !c.acknowledged) throw Error('请明确确认已核对区域')
        if (this.data.runs.some((r) => r.id === lease.runId && !fleetTerminal.has(r.status)))
          throw Error('请先结束占用该区域的订单')
        if (!this.regionClear(lease)) throw Error('车辆位置未知、未就绪或仍在区域内，不能释放')
        this.data.leases = this.data.leases.filter((l) => l !== lease)
        this.event(lease.runId, '操作员', '调度', '人工核对并释放区域')
      } else throw Error('不支持的车队操作')
      this.persist()
      return this.state()
    } finally {
      this.changing = false
      this.changed(this.state())
    }
  }
  private advance(lane: FleetLaneRun) {
    lane.cursor++
    lane.phase = 'ready'
    lane.taskId = null
    lane.stepStartedAt = null
    lane.remaining = null
    lane.message = ''
    this.dirty = true
  }
  private pause(run: FleetRun, message: string) {
    run.status = 'paused'
    run.message = message
    for (const l of run.lanes) {
      if (l.phase === 'navigating') {
        l.phase = 'stopping'
        void this.adapter(l.vehicleId)
          .cancel()
          .catch(() => {})
      }
    }
    this.event(run.id, '调度', '工作站', message)
  }
  private interrupt(
    run: FleetRun,
    message: string,
    status: 'failed' | 'cancelled' | 'interrupted' = 'interrupted',
  ) {
    run.status = status
    run.endedAt = this.clock()
    run.message = message
    for (const lane of run.lanes) {
      if (lane.vehicleId)
        void this.adapters
          .get(lane.vehicleId)
          ?.cancel()
          .catch(() => {})
    }
    this.data.leases
      .filter((l) => l.runId === run.id)
      .forEach((l) => {
        l.uncertain = true
      })
    this.event(run.id, '调度', '工作站', message)
  }
  private regionClear(lease: FleetLease) {
    const region = this.data.resources.find((r) => r.id === lease.resourceId)
    const owner = this.data.vehicles.find((v) => v.id === lease.vehicleId)
    if (!region || !owner) return false
    return this.data.vehicles
      .filter((v) => v.mode === owner.mode)
      .every((v) => {
        const rt = this.adapters.get(v.id)?.snapshot()
        return rt?.connected && clearOf(rt.pose, region)
      })
  }
  async tick() {
    if (this.closed || this.data.error) return
    // Keep observing the timer while an asynchronous command or navigation step is pending.
    const now = this.clock()
    const gap = now - this.lastTick
    this.lastTick = now
    if (gap < 0 || gap > 10000) this.clockJumpPending = true
    if (this.ticking || this.changing) return
    this.ticking = true
    try {
      this.adapters.forEach((a) => a.tick(now))
      if (this.clockJumpPending) {
        this.clockJumpPending = false
        this.data.enabled = false
        for (const r of this.data.runs.filter((r) => r.status === 'running'))
          this.pause(r, '主机休眠或时间跳变，已暂停并请求停车')
      }
      // Reconcile pause cancellation before any resume or reassignment.
      for (const r of this.data.runs)
        for (const l of r.lanes.filter((l) => l.phase === 'stopping')) {
          const a = this.adapter(l.vehicleId),
            task = l.taskId ? a.task(l.taskId) : null
          if (task && task.status !== 'running' && a.snapshot().connected) {
            l.phase = 'ready'
            l.taskId = null
            l.stepStartedAt = null
            this.dirty = true
          }
        }
      if (this.data.enabled) {
        const occupied = new Set(
          this.data.runs
            .filter((r) => !fleetTerminal.has(r.status))
            .flatMap((r) => r.lanes.map((l) => l.vehicleId)),
        )
        this.data.leases.forEach((l) => occupied.add(l.vehicleId))
        // Cancelled navigation is also busy until the vehicle confirms stopping.
        for (const r of this.data.runs.filter((r) => fleetTerminal.has(r.status)))
          for (const l of r.lanes) {
            if (l.taskId && this.adapters.get(l.vehicleId)?.task(l.taskId)?.status === 'running')
              occupied.add(l.vehicleId)
          }
        const queued = this.data.runs
          .filter((r) => r.status === 'queued')
          .sort((a, b) => b.priority - a.priority || a.createdAt - b.createdAt)
        for (const run of queued) {
          const selected: string[] = []
          const fixed = new Set(
            run.plan.lanes.filter((l) => l.vehicleId !== 'auto').map((l) => l.vehicleId),
          )
          for (const role of run.plan.lanes) {
            const vehicle = this.data.vehicles.find(
              (v) =>
                v.mode === run.plan.mode &&
                (role.vehicleId === 'auto' || role.vehicleId === v.id) &&
                (role.vehicleId !== 'auto' || !fixed.has(v.id)) &&
                !occupied.has(v.id) &&
                !selected.includes(v.id) &&
                this.adapters.get(v.id)?.snapshot().ready,
            )
            if (!vehicle) break
            selected.push(vehicle.id)
          }
          if (selected.length !== run.plan.lanes.length) continue
          run.status = 'running'
          run.startedAt = now
          run.message = '已分配车辆'
          run.lanes = run.plan.lanes.map((l, i) => ({
            laneId: l.id,
            vehicleId: selected[i],
            cursor: 0,
            phase: 'ready',
            message: '',
            taskId: null,
            stepStartedAt: null,
            remaining: null,
          }))
          selected.forEach((id) => occupied.add(id))
          this.event(run.id, '调度', selected.join('、'), '分配角色并开始执行')
          // Persist dispatch intent before issuing movement.
          this.persist()
        }
      }
      for (const run of this.data.runs.filter((r) => r.status === 'running')) {
        if (now - run.startedAt! > run.plan.timeout * 1000) {
          this.interrupt(run, '订单超时，已请求停车并保留区域占用', 'failed')
          continue
        }
        if (run.lanes.some((l) => !this.adapter(l.vehicleId).snapshot().ready)) {
          this.pause(run, '车辆状态异常或定位失效，已暂停全部参与车辆')
          continue
        }
        for (const lane of run.lanes) {
          if (run.status !== 'running') break
          await this.step(run, lane, now)
        }
        if (run.status === 'running' && run.lanes.every((l) => l.phase === 'done')) {
          run.status = 'succeeded'
          run.endedAt = now
          run.message = '所有角色已完成'
          this.event(run.id, '调度', '工作站', '订单完成')
        }
      }
      if (this.dirty) this.persist()
      this.changed(this.state())
    } finally {
      this.ticking = false
    }
  }
  private async step(run: FleetRun, lane: FleetLaneRun, now: number) {
    const role = run.plan.lanes.find((l) => l.id === lane.laneId)!,
      step = role.steps[lane.cursor]
    if (!step) {
      lane.phase = 'done'
      return
    }
    const adapter = this.adapter(lane.vehicleId)
    lane.message = step.name
    if (step.kind === 'navigate') {
      if (!run.map) {
        this.interrupt(run, '订单地图缺失', 'failed')
        return
      }
      if (lane.phase === 'ready') {
        const station = run.stations.find((s) => s.id === step.stationId)!
        const blocked = this.data.resources.find(
          (r) =>
            !clearOf(station.pose, r) &&
            !this.data.leases.some(
              (l) =>
                l.resourceId === r.id &&
                l.runId === run.id &&
                l.laneId === lane.laneId &&
                !l.uncertain,
            ),
        )
        if (blocked) {
          lane.message = `目标位于${blocked.name}，请在导航前增加申请区域步骤`
          this.interrupt(run, lane.message, 'failed')
          return
        }
        lane.phase = 'navigating'
        lane.stepStartedAt = now
        this.event(run.id, '调度', lane.vehicleId, `开始：${step.name}`)
        this.persist()
        try {
          lane.taskId = await adapter.navigate(
            station,
            run.map,
            `${run.id}:${lane.laneId}:${step.id}`,
          )
          if (run.status !== 'running') {
            lane.phase = 'stopping'
            await adapter.cancel()
          }
          this.dirty = true
        } catch (e) {
          this.interrupt(run, `导航下发失败：${String(e)}`, 'failed')
        }
      } else if (lane.phase === 'navigating' && lane.taskId) {
        const task = adapter.task(lane.taskId)
        if (task?.status === 'succeeded') {
          this.event(run.id, lane.vehicleId, '调度', `完成：${step.name}`)
          this.advance(lane)
        } else if (task && task.status !== 'running')
          this.interrupt(run, task.message || '车辆任务终止', 'failed')
        else if (!task && now - lane.stepStartedAt! > 15000)
          this.interrupt(run, '导航任务状态丢失', 'failed')
      }
    } else if (step.kind === 'wait') {
      if (lane.stepStartedAt === null) {
        lane.stepStartedAt = now
        lane.remaining = step.seconds
        this.dirty = true
      } else if (lane.phase === 'waiting')
        lane.remaining = Math.max(0, lane.remaining! - Math.max(0, now - lane.stepStartedAt) / 1000)
      lane.stepStartedAt = now
      lane.phase = 'waiting'
      if (lane.remaining === 0) this.advance(lane)
    } else if (step.kind === 'confirm') lane.phase = 'confirm'
    else if (step.kind === 'emit') {
      if (!run.signals.includes(step.signal)) {
        run.signals.push(step.signal)
        this.event(run.id, lane.vehicleId, '调度', `事件：${step.signal}`)
      }
      this.advance(lane)
    } else if (step.kind === 'await') {
      lane.phase = 'waiting'
      lane.message = `等待事件：${step.signal}`
      if (run.signals.includes(step.signal)) {
        this.event(run.id, '调度', lane.vehicleId, `已确认事件：${step.signal}`)
        this.advance(lane)
      }
    } else if (step.kind === 'acquire') {
      lane.phase = 'waiting'
      const current = this.data.leases.find((l) => l.resourceId === step.resourceId)
      if (current) {
        lane.message = current.uncertain
          ? '区域占用待人工核对'
          : `等待 ${current.vehicleId} 释放区域`
        return
      }
      const lease: FleetLease = {
        resourceId: step.resourceId,
        runId: run.id,
        laneId: lane.laneId,
        vehicleId: lane.vehicleId,
        uncertain: false,
      }
      if (!this.regionClear(lease)) {
        lane.message = '区域内有车辆或车辆位置未知，保持等待'
        return
      }
      this.data.leases.push(lease)
      this.event(run.id, '调度', lane.vehicleId, '已授予区域占用')
      this.advance(lane)
    } else if (step.kind === 'release') {
      const lease = this.data.leases.find(
        (l) => l.resourceId === step.resourceId && l.runId === run.id && l.laneId === lane.laneId,
      )
      if (!lease || lease.uncertain || !this.regionClear(lease)) {
        lane.message = '等待所有车辆确认离开区域'
        lane.phase = 'waiting'
        return
      }
      this.data.leases = this.data.leases.filter((l) => l !== lease)
      this.event(run.id, lane.vehicleId, '调度', '已确认退出并释放区域')
      this.advance(lane)
    }
  }
  async shutdown() {
    this.closed = true
    if (this.timer) clearInterval(this.timer)
    this.data.enabled = false
    for (const r of this.data.runs.filter((r) => !fleetTerminal.has(r.status)))
      this.interrupt(r, '客户端退出，订单中断并请求停车')
    try {
      if (!this.data.error) this.persist()
    } finally {
      await Promise.allSettled([...this.adapters.values()].map((a) => a.shutdown()))
    }
  }
}
