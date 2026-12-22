import { mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { randomUUID } from 'node:crypto'
import type { PatrolPlan, PatrolRun, PatrolState } from '../shared/patrol'
import type { NavigationTask } from '../shared/navigation'

const terminal = new Set(['succeeded', 'failed', 'timed_out', 'cancelled', 'interrupted'])
interface Dependencies {
  check: (plan: PatrolPlan) => string
  available?: () => Promise<boolean>
  start: (plan: PatrolPlan) => Promise<string>
  task: (id: string) => NavigationTask | null
  cancel: (id: string) => Promise<void>
  skip: (id: string) => Promise<void>
}
// Local wall-clock schedules never replay missed slots after restart or suspend.
export class PatrolService {
  private data: PatrolState = { armed: false, plans: [], runs: [], error: '' }
  private busy = false
  private actionPending = false
  private cancelRequested = false
  private queue: { planId: string; slot: string }[] = []
  private lastTick: number
  private timer?: NodeJS.Timeout
  constructor(
    private file: string,
    private deps: Dependencies,
    private clock = Date.now,
  ) {
    this.lastTick = clock()
    try {
      const parsed = JSON.parse(readFileSync(file, 'utf8'))
      if (!Array.isArray(parsed.plans) || !Array.isArray(parsed.runs))
        throw Error('巡检配置格式无效')
      this.data.plans = parsed.plans.map((p: PatrolPlan) => this.validate(p))
      this.data.runs = parsed.runs.slice(0, 200).map((r: PatrolRun) => {
        if (!r || typeof r.id !== 'string' || typeof r.startedAt !== 'number')
          throw Error('巡检记录格式无效')
        return ['starting', 'running'].includes(r.status)
          ? {
              ...r,
              status: 'interrupted' as const,
              endedAt: clock(),
              message: '应用重启，本次执行中断；不会自动恢复',
            }
          : r
      })
      this.persist()
    } catch (e) {
      if ((e as NodeJS.ErrnoException).code !== 'ENOENT')
        this.data.error = `巡检存储读取失败，已保留原文件：${String(e)}`
    }
  }
  state(): PatrolState {
    return structuredClone(this.data)
  }
  begin() {
    this.timer ??= setInterval(
      () =>
        void this.tick().catch(async (e) => {
          this.data.armed = false
          this.queue = []
          this.data.error = String(e)
          const run = this.active()
          if (run?.taskId) {
            try {
              await this.deps.cancel(run.taskId)
            } catch {
              /* the existing robot watchdog still handles transport loss */
            }
          }
        }),
      1000,
    )
  }
  private persist() {
    if (this.data.error) throw Error(this.data.error)
    mkdirSync(dirname(this.file), { recursive: true })
    writeFileSync(
      this.file + '.tmp',
      JSON.stringify({ plans: this.data.plans, runs: this.data.runs }),
      { mode: 0o600 },
    )
    renameSync(this.file + '.tmp', this.file)
  }
  private validate(p: PatrolPlan): PatrolPlan {
    if (
      !p ||
      typeof p.name !== 'string' ||
      !p.name.trim() ||
      p.name.length > 48 ||
      typeof p.enabled !== 'boolean' ||
      typeof p.id !== 'string' ||
      !Number.isInteger(p.count) ||
      p.count < 0 ||
      typeof p.lastSlot !== 'string' ||
      (p.stationNames !== undefined &&
        (!Array.isArray(p.stationNames) ||
          p.stationNames.length > 20 ||
          !p.stationNames.every((n) => typeof n === 'string' && n.length <= 128))) ||
      (p.parking !== undefined &&
        (!p.parking ||
          typeof p.parking.regionId !== 'string' ||
          !p.parking.regionId ||
          typeof p.parking.name !== 'string' ||
          p.parking.name.length > 128)) ||
      !p.goal ||
      typeof p.goal.path !== 'string' ||
      typeof p.goal.mapRevision !== 'string' ||
      typeof p.goal.revision !== 'string' ||
      !Array.isArray(p.goal.waypoints) ||
      p.goal.waypoints.length < 2 ||
      p.goal.waypoints.length > 20 ||
      !p.goal.waypoints.every(
        (w) =>
          w &&
          typeof w.regionId === 'string' &&
          Number.isFinite(w.dwell) &&
          w.dwell >= 0 &&
          w.dwell <= 300 &&
          (w.capture === undefined || typeof w.capture === 'boolean') &&
          (w.yaw === undefined || (Number.isFinite(w.yaw) && Math.abs(w.yaw) <= Math.PI)),
      ) ||
      !Number.isFinite(p.goal.timeout) ||
      p.goal.timeout < 10 ||
      p.goal.timeout > 1800 ||
      !Number.isFinite(p.goal.totalTimeout) ||
      p.goal.totalTimeout! < 10 ||
      p.goal.totalTimeout! > 86400 ||
      !Number.isInteger(p.limit) ||
      p.limit < 1 ||
      p.limit > 1000 ||
      !['abort', 'skip'].includes(p.failure) ||
      typeof p.bag !== 'boolean' ||
      typeof p.video !== 'boolean' ||
      (p.vision !== undefined && typeof p.vision !== 'boolean') ||
      (p.video && !p.bag) ||
      !p.schedule ||
      !['daily', 'interval', 'once'].includes(p.schedule.kind) ||
      !Array.isArray(p.schedule.times) ||
      p.schedule.times.length > 24 ||
      (p.schedule.kind === 'daily' &&
        (!p.schedule.times.length ||
          !p.schedule.times.every((t) => /^([01]\d|2[0-3]):[0-5]\d$/.test(t)))) ||
      (p.schedule.kind === 'interval' &&
        (!Number.isInteger(p.schedule.minutes) ||
          p.schedule.minutes < 1 ||
          p.schedule.minutes > 10080)) ||
      (p.schedule.kind === 'once' && !Number.isFinite(Date.parse(p.schedule.at)))
    )
      throw Error('巡检计划参数无效')
    return structuredClone(p)
  }
  save(input: PatrolPlan) {
    const p = this.validate(input)
    if (
      p.parking &&
      p.goal.waypoints!.length >= 20 &&
      p.goal.waypoints!.at(-1)?.regionId !== p.parking.regionId
    )
      throw Error('返回停车点后不能超过 20 个站点')
    const old = this.data.plans.find((x) => x.id === p.id)
    if (!old && this.data.plans.length >= 100) throw Error('最多保存 100 项计划')
    const active = this.active()
    if (active?.planId === p.id || this.busy) throw Error('计划正在执行或启动，不能修改')
    p.id = old?.id ?? randomUUID()
    p.name = p.name.trim()
    p.goal = { ...p.goal, repeat: 1, routeName: p.name }
    p.count = old?.count ?? 0
    p.lastSlot = old?.lastSlot ?? ''
    p.nextAt = p.schedule.kind === 'interval' ? this.clock() + p.schedule.minutes * 60000 : null
    this.queue = this.queue.filter((q) => q.planId !== p.id)
    this.data.plans = [...this.data.plans.filter((x) => x.id !== p.id), p]
    this.persist()
    return this.state()
  }
  remove(id: string) {
    if (this.active()?.planId === id || this.busy) throw Error('请先取消当前巡检')
    this.queue = this.queue.filter((q) => q.planId !== id)
    this.data.plans = this.data.plans.filter((p) => p.id !== id)
    this.persist()
    return this.state()
  }
  arm(enabled: boolean) {
    if (enabled && this.data.error) throw Error(this.data.error)
    if (enabled && !this.data.plans.some((p) => p.enabled && p.count < p.limit))
      throw Error('没有可执行的启用计划')
    if (enabled) {
      for (const p of this.data.plans.filter((p) => p.enabled && p.count < p.limit)) {
        const reason = this.deps.check(p)
        if (reason) throw Error(reason)
      }
      this.lastTick = this.clock()
      this.data.plans.forEach((p) => {
        if (p.schedule.kind === 'interval') p.nextAt = this.clock() + p.schedule.minutes * 60000
      })
    } else this.queue = []
    this.data.armed = enabled
    return this.state()
  }
  private active() {
    return this.data.runs.find((r) => r.status === 'starting' || r.status === 'running')
  }
  async run(id: string, trigger: 'manual' | 'scheduled' = 'manual') {
    if (this.busy || this.active()) throw Error('已有巡检执行中，请等待完成')
    const p = this.data.plans.find((p) => p.id === id)
    if (!p) throw Error('巡检计划不存在')
    if (p.count >= p.limit) throw Error('已达到执行次数上限')
    if (this.data.error) throw Error(this.data.error)
    const reason = this.deps.check(p)
    const run: PatrolRun = {
      id: randomUUID(),
      planId: id,
      name: p.name,
      trigger,
      startedAt: this.clock(),
      endedAt: reason ? this.clock() : null,
      status: reason ? 'blocked' : 'starting',
      message: reason,
      taskId: null,
      task: null,
    }
    this.data.runs.unshift(run)
    this.data.runs = this.data.runs.slice(0, 200)
    this.persist()
    if (reason) return this.state()
    this.busy = true
    this.cancelRequested = false
    try {
      run.taskId = await this.deps.start(p)
      run.status = 'running'
      p.count++
      if (this.cancelRequested) {
        await this.deps.cancel(run.taskId)
        run.message = '用户已请求取消并停车'
      }
    } catch (e) {
      run.status = 'failed'
      run.message = String(e)
      run.endedAt = this.clock()
    } finally {
      this.busy = false
      this.persist()
    }
    return this.state()
  }
  async cancel() {
    this.arm(false)
    if (this.busy) {
      this.cancelRequested = true
      return this.state()
    }
    const r = this.active()
    if (r) {
      await this.deps.cancel(r.taskId!)
      r.message = '用户已请求取消并停车'
      this.persist()
    }
    return this.state()
  }
  async tick() {
    const now = this.clock()
    if (now < this.lastTick || now - this.lastTick > 90000) {
      this.data.armed = false
      this.cancelRequested = true
      const run = this.active()
      if (run?.taskId) {
        await this.deps.cancel(run.taskId)
        run.message = '系统休眠或时间跳变，已暂停调度并请求停车'
      }
      this.queue = []
      this.lastTick = now
      this.data.plans.forEach((p) => {
        if (p.schedule.kind === 'interval') p.nextAt = now + p.schedule.minutes * 60000
      })
      return
    }
    const previous = this.lastTick
    this.lastTick = now
    const active = this.active()
    if (active?.taskId && !this.actionPending) {
      const task = this.deps.task(active.taskId)
      if (task) {
        const changed =
          active.task?.status !== task.status ||
          active.task?.waypointIndex !== task.waypointIndex ||
          JSON.stringify(active.task?.stationResults) !== JSON.stringify(task.stationResults)
        active.task = structuredClone(task)
        if (changed && !terminal.has(task.status)) this.persist()
        if (terminal.has(task.status)) {
          active.status =
            task.status === 'succeeded'
              ? 'succeeded'
              : task.status === 'cancelled'
                ? 'cancelled'
                : 'failed'
          active.message = task.message
          active.endedAt = task.endedAt ?? now
          this.persist()
        } else {
          const p = this.data.plans.find((p) => p.id === active.planId)!
          const reason = this.deps.check(p)
          if (reason || (task.status === 'route_blocked' && !task.routeChecking)) {
            this.actionPending = true
            try {
              if (
                !reason &&
                task.status === 'route_blocked' &&
                p.failure === 'skip' &&
                !task.routeChecking
              )
                await this.deps.skip(active.taskId)
              else {
                this.arm(false)
                await this.deps.cancel(active.taskId)
                active.message = reason || '单站失败，已请求停车并终止巡检'
              }
            } finally {
              this.actionPending = false
            }
          }
        }
      } else if (now - active.startedAt > 15000) {
        this.arm(false)
        active.status = 'interrupted'
        active.endedAt = now
        active.message = '任务状态丢失，调度已暂停，请核对实车停车状态'
        this.persist()
      }
    }
    if (!this.data.armed || this.busy) return
    let changed = false
    for (const p of this.data.plans) {
      if (!p.enabled || p.count >= p.limit) continue
      let slot = ''
      if (p.schedule.kind === 'daily') {
        const d = new Date(now)
        const time = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
        if (
          Math.floor(previous / 60000) !== Math.floor(now / 60000) &&
          p.schedule.times.includes(time)
        )
          slot = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()} ${time}`
      } else if (p.schedule.kind === 'interval' && now >= (p.nextAt ?? Infinity)) {
        slot = String(p.nextAt)
        p.nextAt = now + p.schedule.minutes * 60000
      } else if (p.schedule.kind === 'once') {
        const at = Date.parse(p.schedule.at)
        if (at > previous && at <= now) slot = p.schedule.at
      }
      if (slot && slot !== p.lastSlot) {
        p.lastSlot = slot
        if (!this.queue.some((q) => q.planId === p.id)) this.queue.push({ planId: p.id, slot })
        changed = true
      }
    }
    if (changed) this.persist()
    if (
      !this.active() &&
      this.queue.length &&
      (!this.deps.available || (await this.deps.available()))
    ) {
      if (!this.data.armed || this.busy || this.active() || !this.queue.length) return
      const next = this.queue.shift()!
      const p = this.data.plans.find((p) => p.id === next.planId)
      if (p?.enabled && p.count < p.limit) await this.run(p.id, 'scheduled')
    }
  }
  stop() {
    if (this.timer) clearInterval(this.timer)
    this.timer = undefined
    if (!this.data.error) {
      try {
        this.persist()
      } catch (e) {
        this.data.error = String(e)
      }
    }
    this.data.armed = false
    this.cancelRequested = true
    this.queue = []
  }
}
