import { useEffect, useState } from 'react'
import {
  Plus,
  Play,
  Pause,
  Square,
  Layers,
  FlaskConical,
  Map,
  Check,
  AlertCircle,
  ChevronRight,
  FolderOpen,
  RefreshCw,
} from 'lucide-react'
import {
  fleetStatusText,
  fleetStepText,
  fleetTerminal,
  type FleetCommand,
  type FleetState,
  type FleetVehicle,
  type FleetPlan,
  type FleetRun,
  type FleetRuntime,
  type FleetLaneRun,
  type FleetStep,
} from '../../../../shared/fleet'
import type { MapEntry, ParkingPose } from '../../../../shared/regions'
import FleetMap from './FleetMap'
import { vehicleColors } from './palette'
import PlanEditor from './PlanEditor'
import VehicleEditor from './VehicleEditor'
const time = (n: number) => new Date(n).toLocaleTimeString('zh-CN', { hour12: false })
function vehicleOnline(rt: FleetRuntime | undefined) {
  return rt?.deviceStatus ? rt.deviceStatus === 'online' : !!rt?.connected
}
function vehicleStatus(
  rt: FleetRuntime | undefined,
  job: FleetRun | undefined,
  lane: FleetLaneRun | undefined,
  step: FleetStep | undefined,
) {
  if (rt?.deviceStatus === 'failed') return '连接故障'
  if (rt?.deviceStatus === 'waiting') return '连接中'
  if (!rt?.connected) return '离线'
  if (lane?.phase === 'stopping') return '停车中'
  if (job?.status === 'paused') return '已暂停'
  if (lane?.phase === 'done') return '角色完成'
  if (lane?.phase === 'confirm') return '待确认'
  if (lane?.phase === 'navigating') return '导航中'
  if (lane?.phase === 'waiting')
    return step?.kind === 'await' ? '等待事件' : step?.kind === 'acquire' ? '等待区域' : '作业中'
  return job ? '执行中' : rt.ready ? '空闲' : '未就绪'
}
export default function FleetPage() {
  const [state, setState] = useState<FleetState | null>(null),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  const [tab, setTab] = useState<'overview' | 'plans' | 'runs' | 'vehicles'>('overview'),
    [selected, setSelected] = useState(''),
    [runId, setRunId] = useState('')
  const [editingPlan, setEditingPlan] = useState<FleetPlan | 'new' | null>(null),
    [editingVehicle, setEditingVehicle] = useState<FleetVehicle | 'new' | null>(null)
  const [planId, setPlanId] = useState(''),
    [priority, setPriority] = useState(0),
    [filter, setFilter] = useState('all')
  const [poseDraft, setPoseDraft] = useState<{
    key: string
    values: Record<keyof ParkingPose, string>
  } | null>(null)
  const [pickingPoseKey, setPickingPoseKey] = useState<string | null>(null)
  const [savedMaps, setSavedMaps] = useState<MapEntry[] | null>(null)
  useEffect(() => {
    let active = true,
      observed = false
    if (!window.desktop.getFleetState) return
    const unsubscribe = window.desktop.onFleetState((s) => {
      observed = true
      if (active) setState(s)
    })
    void window.desktop
      .getFleetState()
      .then((s) => {
        if (active && !observed) setState(s)
      })
      .catch((e) => {
        if (active) setError(String(e))
      })
    return () => {
      active = false
      unsubscribe()
    }
  }, [])
  useEffect(() => {
    let active = true
    void window.desktop
      .listRegionMaps()
      .then((maps) => {
        if (active) setSavedMaps(maps)
      })
      .catch((e) => {
        if (!active) return
        setSavedMaps([])
        setError(String(e))
      })
    return () => {
      active = false
    }
  }, [])
  const command = async (c: FleetCommand) => {
    setBusy(true)
    setError('')
    try {
      const next = await window.desktop.fleetCommand(c)
      setState(next)
      return next
    } catch (e) {
      const message = e instanceof Error ? e.message : String(e)
      setError(message.replace(/^Error invoking remote method 'fleet:command': (?:Error: )?/, ''))
      throw e
    } finally {
      setBusy(false)
    }
  }
  const act = (c: FleetCommand) => {
    void command(c).catch(() => {})
  }
  const runMapAction = async (action: () => Promise<void>) => {
    setBusy(true)
    setError('')
    try {
      await action()
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  const chooseMap = (savedPath?: string) =>
    runMapAction(async () => {
      const next = await window.desktop.chooseFleetMap(savedPath)
      if (next) setState(next)
    })
  if (!state)
    return (
      <section className="panel fleet-loading">
        <h2>车队与编排</h2>
        <p role={error ? 'alert' : 'status'}>{error || '正在读取车队状态…'}</p>
      </section>
    )
  const currentVehicle = state.vehicles.find((v) => v.id === selected) ?? state.vehicles[0]
  const runtime = state.runtime.find((r) => r.id === currentVehicle?.id)
  const poseKey = JSON.stringify([currentVehicle?.id, state.map?.path, state.map?.mapRevision])
  const poseValues = poseDraft?.key === poseKey ? poseDraft.values : { x: '', y: '', yaw: '' }
  const pose = Object.values(poseValues).every(
    (value) => value.trim() && Number.isFinite(Number(value)),
  )
    ? { x: Number(poseValues.x), y: Number(poseValues.y), yaw: Number(poseValues.yaw) }
    : null
  const pickingPose = pickingPoseKey === poseKey
  const visibleRuns = state.runs.filter(
    (r) =>
      filter === 'all' ||
      (filter === 'active' ? !fleetTerminal.has(r.status) : fleetTerminal.has(r.status)),
  )
  const availableRuns = tab === 'runs' ? visibleRuns : state.runs
  const run =
    availableRuns.find((r) => r.id === runId) ??
    availableRuns.find((r) => !fleetTerminal.has(r.status)) ??
    availableRuns[0]
  const runEvents = state.events.filter((e) => !run || e.runId === run.id)
  const mode = state.mode
  const activeRuns = state.runs.filter((r) => !fleetTerminal.has(r.status))
  const chosenPlan = state.plans.find((p) => p.id === planId) ?? state.plans[0]
  const vehicleName = (id: string): string =>
    id
      .split('、')
      .map((part) => state.vehicles.find((v) => v.id === part)?.name ?? part)
      .join('、')
  const controlRun = (r: FleetRun) => (
    <div className="fleet-actions">
      {r.status === 'running' && (
        <button
          className="secondary-button"
          disabled={busy}
          onClick={() => act({ type: 'run', id: r.id, action: 'pause' })}
        >
          <Pause size={14} />
          暂停订单
        </button>
      )}
      {r.status === 'paused' && (
        <button
          className="primary-button"
          disabled={busy}
          onClick={() => act({ type: 'run', id: r.id, action: 'resume' })}
        >
          <Play size={14} />
          继续订单
        </button>
      )}
      {!fleetTerminal.has(r.status) && (
        <button
          className="stop-button"
          disabled={busy}
          onClick={() => act({ type: 'run', id: r.id, action: 'cancel' })}
        >
          取消订单
        </button>
      )}
    </div>
  )
  const timeline = run && (
    <section className="panel fleet-timeline" aria-label="订单角色执行步骤">
      <div className="panel-heading">
        <h2>{run.name}</h2>
        <span className={`fleet-status ${run.status}`}>{fleetStatusText[run.status]}</span>
        <span className="muted-text">{run.id.slice(0, 8)}</span>
        {controlRun(run)}
      </div>
      {run.message && run.message !== '已分配车辆' && (
        <p className="fleet-run-message">{run.message}</p>
      )}
      <div className="fleet-lane-grid">
        {run.plan.lanes.map((role) => {
          const lane = run.lanes.find((l) => l.laneId === role.id)
          const cursor = lane?.cursor ?? 0
          const current = role.steps[cursor]
          const ended = fleetTerminal.has(run.status)
          const colorIndex = state.vehicles.findIndex((v) => v.id === lane?.vehicleId)
          const progress = Math.min(cursor, role.steps.length)
          return (
            <div
              className="fleet-current-lane"
              key={role.id}
              style={{ borderLeftColor: vehicleColors[Math.max(0, colorIndex) % 5] }}
            >
              <div className="fleet-current-heading">
                <strong>{role.name}</strong>
                <span>{lane ? vehicleName(lane.vehicleId) : '等待分配车辆'}</span>
                <small>
                  {progress} / {role.steps.length} 已完成
                </small>
              </div>
              <progress
                aria-label={`${role.name}执行进度`}
                value={progress}
                max={Math.max(1, role.steps.length)}
              />
              <div className="fleet-current-step">
                <span className="fleet-node-kind">
                  {current ? `第 ${cursor + 1} 步 · ${fleetStepText[current.kind]}` : '全部步骤'}
                </span>
                <strong>{current?.name ?? '角色执行完成'}</strong>
                <span className="fleet-current-message">
                  {ended ? fleetStatusText[run.status] : lane?.message || '等待开始'}
                  {!ended && lane?.remaining != null
                    ? ` · 剩余 ${Math.ceil(lane.remaining)} 秒`
                    : ''}
                </span>
                {current && lane?.phase === 'confirm' && run.status === 'running' && (
                  <button
                    className="primary-button"
                    disabled={busy}
                    onClick={() =>
                      act({ type: 'confirm', runId: run.id, laneId: role.id, stepId: current.id })
                    }
                  >
                    确认完成
                  </button>
                )}
              </div>
              <div className="fleet-next-step">
                {ended
                  ? '订单已结束'
                  : role.steps[cursor + 1]
                    ? `下一步：${role.steps[cursor + 1].name}`
                    : current
                      ? '当前为最后一步'
                      : '全部步骤已完成'}
              </div>
            </div>
          )
        })}
      </div>
      <details className="fleet-full-flow" key={run.id}>
        <summary>
          完整流程 <span>{run.plan.lanes.reduce((n, l) => n + l.steps.length, 0)} 个步骤</span>
        </summary>
        {run.plan.lanes.map((role) => {
          const lane = run.lanes.find((l) => l.laneId === role.id)
          return (
            <div className="fleet-swimlane" key={role.id}>
              <strong className="fleet-lane-label">{role.name}</strong>
              <ol>
                {role.steps.map((s, si) => {
                  const done = !!lane && si < lane.cursor
                  const active = !!lane && si === lane.cursor && !fleetTerminal.has(run.status)
                  return (
                    <li
                      key={s.id}
                      className={`${done ? 'is-complete' : ''} ${active ? 'is-current' : ''}`}
                    >
                      <span className="fleet-node-kind">
                        {done ? <Check size={13} /> : si + 1} · {fleetStepText[s.kind]}
                      </span>
                      <strong>{s.name}</strong>
                      <small>
                        {active
                          ? lane.message
                          : done
                            ? '已完成'
                            : fleetTerminal.has(run.status)
                              ? '未执行'
                              : '待执行'}
                      </small>
                    </li>
                  )
                })}
              </ol>
            </div>
          )
        })}
      </details>
    </section>
  )
  return (
    <div className={`fleet-workspace fleet-view-${tab}`}>
      <div className="fleet-tabs" role="tablist" aria-label="车队模块">
        {(
          [
            ['overview', '车队总览'],
            ['plans', '任务编排'],
            ['runs', '执行记录'],
            ['vehicles', '车辆管理'],
          ] as const
        ).map(([id, label]) => (
          <button
            key={id}
            role="tab"
            id={`fleet-tab-${id}`}
            aria-controls="fleet-content"
            tabIndex={tab === id ? 0 : -1}
            aria-selected={tab === id}
            onClick={() => setTab(id)}
            onKeyDown={(event) => {
              const ids = ['overview', 'plans', 'runs', 'vehicles'] as const
              const offset = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0
              const next =
                event.key === 'Home'
                  ? 0
                  : event.key === 'End'
                    ? 3
                    : (ids.indexOf(tab) + offset + 4) % 4
              if (!offset && !['Home', 'End'].includes(event.key)) return
              event.preventDefault()
              setTab(ids[next])
              document.getElementById(`fleet-tab-${ids[next]}`)?.focus()
            }}
          >
            {label}
          </button>
        ))}
        <div className="fleet-mode fleet-actions">
          <span>{mode === 'simulated' ? '模拟工作区' : '实车工作区'}</span>
          <button
            className="secondary-button"
            disabled={busy}
            onClick={() => {
              void command({ type: 'switch-mode', mode: mode === 'real' ? 'simulated' : 'real' })
                .then(() => {
                  setSelected('')
                  setRunId('')
                  setPlanId('')
                  setFilter('all')
                })
                .catch(() => {})
            }}
          >
            {mode === 'real' ? '进入模拟工作区' : '返回实车工作区'}
          </button>
        </div>
      </div>
      {(error || state.error) && (
        <p role="alert" className="inline-message error">
          {error || state.error}
        </p>
      )}
      <div className="fleet-toolbar">
        <div className="fleet-counts">
          <strong>{state.vehicles.length} 台车辆</strong>
          <span>
            <i className="status-dot is-online" />
            {state.runtime.filter(vehicleOnline).length} 在线
          </span>
          <span>
            {
              state.runtime.filter(
                (r) =>
                  r.ready && !activeRuns.some((j) => j.lanes.some((l) => l.vehicleId === r.id)),
              ).length
            }{' '}
            空闲就绪
          </span>
          <span>{activeRuns.length} 个待完成订单</span>
        </div>
        <div className="fleet-actions">
          <button
            className={state.enabled ? 'secondary-button' : 'primary-button'}
            disabled={busy || !state.vehicles.length || !!state.error}
            onClick={() => act({ type: 'dispatch', enabled: !state.enabled })}
          >
            {state.enabled ? <Pause size={15} /> : <Play size={15} />}
            {state.enabled ? '暂停派单' : '启动派单'}
          </button>
          <button className="stop-button" onClick={() => act({ type: 'stop-all' })}>
            <Square size={14} />
            终止全部并停车
          </button>
        </div>
        {state.vehicles.length > 0 && tab === 'overview' && (
          <div className="fleet-dispatch-bar">
            <label>
              选择流程
              <select
                aria-label="选择下发流程"
                value={chosenPlan?.id ?? ''}
                onChange={(e) => setPlanId(e.target.value)}
              >
                {!state.plans.length && <option value="">请先创建流程</option>}
                {state.plans.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} · {p.lanes.length} 车角色
                  </option>
                ))}
              </select>
            </label>
            <label>
              优先级
              <select value={priority} onChange={(e) => setPriority(Number(e.target.value))}>
                <option value="0">普通</option>
                <option value="5">优先</option>
                <option value="9">紧急</option>
              </select>
            </label>
            <button
              className="primary-button"
              disabled={!chosenPlan || busy || !!state.error}
              onClick={() => {
                void command({ type: 'enqueue', planId: chosenPlan!.id, priority })
                  .then((s) => setRunId(s.runs[0]?.id ?? ''))
                  .catch(() => {})
              }}
            >
              <Plus size={16} />
              创建订单
            </button>
            <span className="fleet-dispatch-hint">
              {state.enabled
                ? '按优先级分配空闲车辆'
                : '派单已暂停，订单将先进入队列；运行中订单不受影响。'}
            </span>
          </div>
        )}
      </div>
      <div
        className="fleet-content"
        id="fleet-content"
        role="tabpanel"
        aria-labelledby={`fleet-tab-${tab}`}
      >
        {!state.vehicles.length && tab === 'overview' && (
          <section className="panel fleet-welcome">
            <Layers size={36} />
            <h2>{mode === 'simulated' ? '开始模拟任务编排' : '登记实车，开始车队作业'}</h2>
            <p>
              {mode === 'simulated'
                ? '导入已在区域管理中设置停车位的地图，或载入内置五车场景。模拟工作区独立保存地图、车辆、流程和订单。'
                : '登记车辆后，可选择场地地图并配置车辆连接与定位。没有实车时，可进入模拟工作区。'}
            </p>
            <div className="fleet-actions">
              {mode === 'simulated' ? (
                <>
                  <button
                    className="primary-button"
                    disabled={busy}
                    onClick={() => void chooseMap()}
                  >
                    <Map size={16} /> 导入模拟地图
                  </button>
                  {!state.map && (
                    <button
                      className="secondary-button"
                      disabled={busy}
                      onClick={() => act({ type: 'demo' })}
                    >
                      <FlaskConical size={16} /> 载入五车模拟场景
                    </button>
                  )}
                </>
              ) : (
                <button className="primary-button" onClick={() => setEditingVehicle('new')}>
                  <Plus size={16} /> 登记实车
                </button>
              )}
            </div>
          </section>
        )}
        {state.vehicles.length > 0 && tab === 'overview' && (
          <>
            <div className="fleet-overview-grid">
              <div className="fleet-map-column">
                <FleetMap
                  state={state}
                  selected={currentVehicle?.id ?? ''}
                  onSelect={setSelected}
                />
                <div className="fleet-execution-column">
                  {timeline}
                  <section className="panel fleet-events">
                    <div className="panel-heading">
                      <h2>协作消息</h2>
                      <span>{run ? '当前订单' : '最近消息'}</span>
                    </div>
                    <ol>
                      {runEvents.slice(0, 25).map((e) => (
                        <li key={e.id}>
                          <time>{time(e.at)}</time>
                          <div>
                            <strong>
                              {vehicleName(e.from)} → {vehicleName(e.to)}
                            </strong>
                            <p>{e.message}</p>
                          </div>
                        </li>
                      ))}
                    </ol>
                    {!runEvents.length && (
                      <p className="empty-line">创建并执行订单后，显示任务事件与确认记录。</p>
                    )}
                  </section>
                </div>
              </div>
              <aside className="fleet-inspector">
                <section className="panel">
                  <div className="panel-heading">
                    <h2>车辆与协作</h2>
                    <span>{state.vehicles.length} 台</span>
                  </div>
                  <div className="fleet-vehicle-list">
                    {state.vehicles.map((v, i) => {
                      const rt = state.runtime.find((r) => r.id === v.id),
                        job = activeRuns.find((r) => r.lanes.some((l) => l.vehicleId === v.id)),
                        lane = job?.lanes.find((l) => l.vehicleId === v.id),
                        step = job?.plan.lanes.find((l) => l.id === lane?.laneId)?.steps[
                          lane?.cursor ?? 0
                        ]
                      return (
                        <button
                          key={v.id}
                          className={currentVehicle?.id === v.id ? 'is-selected' : ''}
                          aria-pressed={currentVehicle?.id === v.id}
                          onClick={() => {
                            setSelected(v.id)
                            if (job) setRunId(job.id)
                          }}
                        >
                          <span
                            className="fleet-vehicle-number"
                            style={{ background: vehicleColors[i % 5] }}
                          >
                            {i + 1}
                          </span>
                          <span>
                            <strong>{v.name}</strong>
                            <small
                              title={
                                job && vehicleOnline(rt)
                                  ? `${job.name} · ${lane?.message || fleetStatusText[job.status]}`
                                  : rt?.message
                              }
                            >
                              {job && vehicleOnline(rt)
                                ? `${job.name} · ${lane?.message || fleetStatusText[job.status]}`
                                : rt?.ready
                                  ? '空闲，可接收任务'
                                  : rt?.message || '尚未连接'}
                            </small>
                          </span>
                          <span className={`fleet-online ${vehicleOnline(rt) ? 'online' : ''}`}>
                            {vehicleStatus(rt, job, lane, step)}
                          </span>
                        </button>
                      )
                    })}
                  </div>
                </section>
                <section className="panel fleet-resources">
                  <div className="panel-heading">
                    <h2>共享区域</h2>
                    <span>按步骤预约</span>
                  </div>
                  {!state.resources.length && (
                    <p className="empty-line">从区域管理载入工作区域后，可添加占用步骤。</p>
                  )}
                  {state.resources.map((r) => {
                    const lease = state.leases.find((l) => l.resourceId === r.id)
                    return (
                      <div className="fleet-resource-row" key={r.id}>
                        <span>{r.name}</span>
                        <strong className={lease?.uncertain ? 'warning-text' : ''}>
                          {lease
                            ? `${vehicleName(lease.vehicleId)} · ${lease.uncertain ? '待核对' : '占用'}`
                            : '空闲'}
                        </strong>
                        {lease?.uncertain && (
                          <button
                            className="text-button"
                            onClick={() => {
                              if (
                                window.confirm(
                                  `确认已核对「${r.name}」内没有车辆？系统还会检查车辆位置。`,
                                )
                              )
                                act({ type: 'release', resourceId: r.id, acknowledged: true })
                            }}
                          >
                            核对释放
                          </button>
                        )}
                      </div>
                    )
                  })}
                </section>
              </aside>
            </div>
          </>
        )}
        {tab === 'plans' && (
          <section className="panel fleet-plan-list">
            <div className="panel-heading">
              <h2>任务流程</h2>
              <span>角色并行 · 步骤串行 · 事件协作</span>
              <button
                className="primary-button"
                disabled={!state.map}
                onClick={() => setEditingPlan('new')}
              >
                <Plus size={16} />
                新建流程
              </button>
            </div>
            {!state.map ? (
              <p className="empty-line">
                请选择流程使用的场地地图。
                <button className="text-button" onClick={() => setTab('vehicles')}>
                  去车辆管理选择地图
                </button>
              </p>
            ) : (
              !state.stations.length && (
                <p className="empty-line">
                  当前地图还没有站点，可以先编排等待、事件和人工确认。要添加导航步骤，请在「区域管理」为工作区域设置停车位，然后在「车辆管理」重新载入地图。
                </p>
              )
            )}
            {state.plans.map((p) => (
              <article className="fleet-plan-row" key={p.id}>
                <div>
                  <h3>{p.name}</h3>
                  <p>
                    {p.mode === 'real' ? '实车' : '模拟'} · {p.lanes.length} 个角色 · {p.timeout}{' '}
                    秒超时
                  </p>
                  <div className="fleet-plan-roles">
                    {p.lanes.map((l) => (
                      <span key={l.id}>
                        {l.name}：{l.vehicleId === 'auto' ? '自动派车' : vehicleName(l.vehicleId)} ·{' '}
                        {l.steps.length} 步
                      </span>
                    ))}
                  </div>
                </div>
                <div className="fleet-actions">
                  <button className="secondary-button" onClick={() => setEditingPlan(p)}>
                    编辑流程
                  </button>
                  <button
                    className="text-button"
                    disabled={busy}
                    onClick={() => act({ type: 'plan-remove', id: p.id })}
                  >
                    删除
                  </button>
                </div>
              </article>
            ))}
          </section>
        )}
        {tab === 'runs' && (
          <div className="fleet-records">
            <section className="panel">
              <div className="panel-heading">
                <h2>订单记录</h2>
                <select
                  aria-label="筛选订单"
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  <option value="all">全部</option>
                  <option value="active">待完成</option>
                  <option value="ended">已结束</option>
                </select>
              </div>
              <div className="fleet-run-list">
                {visibleRuns.map((r) => (
                  <button
                    className={run?.id === r.id ? 'is-selected' : ''}
                    aria-pressed={run?.id === r.id}
                    key={r.id}
                    onClick={() => setRunId(r.id)}
                  >
                    <div>
                      <strong>{r.name}</strong>
                      <small>
                        {time(r.createdAt)} · 优先级 {r.priority} · {r.id.slice(0, 8)}
                      </small>
                    </div>
                    <span className={`fleet-status ${r.status}`}>{fleetStatusText[r.status]}</span>
                    <ChevronRight size={15} />
                  </button>
                ))}
              </div>
              {!visibleRuns.length && (
                <p className="empty-line">
                  {state.runs.length
                    ? '没有符合筛选条件的订单。'
                    : '尚无订单。流程下发后会在此保存执行记录。'}
                </p>
              )}
            </section>
            <div>
              {timeline}
              {!run && (
                <section className="panel">
                  <p className="empty-line">选择一条订单，查看执行步骤和通信记录。</p>
                </section>
              )}
              {run && (
                <section className="panel fleet-events">
                  <div className="panel-heading">
                    <h2>订单通信记录</h2>
                  </div>
                  <ol>
                    {state.events
                      .filter((e) => e.runId === run.id)
                      .map((e) => (
                        <li key={e.id}>
                          <time>{time(e.at)}</time>
                          <div>
                            <strong>
                              {vehicleName(e.from)} → {vehicleName(e.to)}
                            </strong>
                            <p>{e.message}</p>
                          </div>
                        </li>
                      ))}
                  </ol>
                </section>
              )}
            </div>
          </div>
        )}
        {tab === 'vehicles' && (
          <>
            <section className="panel fleet-management">
              <div className="panel-heading">
                <h2>车辆管理</h2>
                <div className="fleet-actions">
                  <button className="primary-button" onClick={() => setEditingVehicle('new')}>
                    <Plus size={15} />
                    登记车辆
                  </button>
                  {mode === 'simulated' && state.vehicles.length > 0 && (
                    <>
                      {state.runtime.some((v) => !v.connected) && (
                        <button
                          className="secondary-button"
                          disabled={busy || !state.map}
                          onClick={() => act({ type: 'sim-connect-all' })}
                        >
                          连接全部模拟车
                        </button>
                      )}
                      {state.runtime.some((v) => v.connected) && (
                        <button
                          className="secondary-button"
                          disabled={busy || activeRuns.length > 0}
                          onClick={() => act({ type: 'sim-disconnect-all' })}
                        >
                          断开全部模拟车
                        </button>
                      )}
                      <button
                        className="text-button"
                        disabled={busy}
                        onClick={() => {
                          if (window.confirm('清空当前模拟工作区的地图、车辆、流程和订单记录？'))
                            act({ type: 'clear-demo' })
                        }}
                      >
                        清空模拟场景
                      </button>
                    </>
                  )}
                </div>
              </div>
              <div className="region-map-toolbar">
                <label className="region-map-selector">
                  <span>已保存地图</span>
                  <select
                    aria-label="选择场地地图"
                    className="region-map-select"
                    value={state.map?.path ?? ''}
                    disabled={busy || !savedMaps?.length}
                    onChange={(event) => {
                      const path = event.target.value
                      if (path) void chooseMap(path)
                    }}
                  >
                    <option value="">
                      {savedMaps === null
                        ? '正在读取地图…'
                        : savedMaps.length
                          ? '请选择地图'
                          : '暂无已保存地图'}
                    </option>
                    {state.map && !savedMaps?.some((map) => map.path === state.map?.path) && (
                      <option value={state.map.path} disabled>
                        {state.map.path === 'demo' ? '仓储模拟场地' : state.map.path}
                      </option>
                    )}
                    {savedMaps?.map((map) => (
                      <option key={map.path} value={map.path}>
                        {map.name}
                      </option>
                    ))}
                  </select>
                </label>
                <div className="region-map-actions">
                  <button
                    className="secondary-button"
                    disabled={busy}
                    onClick={() => void chooseMap()}
                  >
                    <FolderOpen size={15} />
                    {mode === 'simulated' ? '导入模拟地图' : '打开地图文件'}
                  </button>
                  <button
                    className="secondary-button"
                    disabled={busy || savedMaps === null}
                    onClick={() =>
                      void runMapAction(async () =>
                        setSavedMaps(await window.desktop.listRegionMaps()),
                      )
                    }
                  >
                    <RefreshCw size={15} />
                    刷新列表
                  </button>
                </div>
              </div>
              <p className="fleet-run-message">
                当前场地：
                {state.map?.path === 'demo' ? '仓储模拟场地' : state.map?.path || '未选择'} ·{' '}
                {state.stations.length} 个站点 · {state.resources.length} 个共享区域
              </p>
              {!!state.map?.resourceOptions?.length && (
                <div className="fleet-resource-options">
                  <strong>选择需要互斥使用的共享区域</strong>
                  <p className="muted-text">
                    例如中转区或窄通道。导航进入选中区域前，需要在流程中申请占用。普通站点可不勾选。
                    {mode === 'simulated' &&
                      ' 请留一个共享区域外的停车站点。发车前可用「放置到站点」调整模拟车位置。'}
                  </p>
                  {state.map.resourceOptions.map((r) => (
                    <label key={r.id}>
                      <input
                        type="checkbox"
                        disabled={busy || activeRuns.length > 0}
                        checked={state.resources.some((x) => x.id === r.id)}
                        onChange={(e) =>
                          act({
                            type: 'resources-set',
                            ids: e.target.checked
                              ? [...state.resources.map((x) => x.id), r.id]
                              : state.resources.filter((x) => x.id !== r.id).map((x) => x.id),
                          })
                        }
                      />
                      {r.name}
                    </label>
                  ))}
                </div>
              )}
              {state.vehicles.map((v, i) => {
                const rt = state.runtime.find((r) => r.id === v.id),
                  canDisconnect = rt?.connected || (v.mode === 'real' && rt?.sessionActive),
                  job = activeRuns.find((r) => r.lanes.some((l) => l.vehicleId === v.id)),
                  lane = job?.lanes.find((l) => l.vehicleId === v.id),
                  step = job?.plan.lanes.find((l) => l.id === lane?.laneId)?.steps[
                    lane?.cursor ?? 0
                  ]
                return (
                  <article className="fleet-management-row" key={v.id}>
                    <span
                      className="fleet-vehicle-number"
                      style={{ background: vehicleColors[i % 5] }}
                    >
                      {i + 1}
                    </span>
                    <div className="fleet-vehicle-details">
                      <div className="fleet-vehicle-heading">
                        <h3>{v.name}</h3>
                        <span
                          className={`fleet-status ${rt?.deviceStatus === 'failed' ? 'failed' : vehicleOnline(rt) ? 'running' : ''}`}
                        >
                          {vehicleStatus(rt, job, lane, step)}
                        </span>
                      </div>
                      <p>
                        {job && vehicleOnline(rt)
                          ? `${job.name} · ${lane?.message || fleetStatusText[job.status]}`
                          : rt?.message || '尚未连接'}
                      </p>
                      <div className="fleet-vehicle-metadata">
                        <span>
                          {v.id} · {v.mode === 'real' ? '实车' : '模拟'}
                        </span>
                        {v.mode === 'real' && (
                          <>
                            <span>Domain {v.domainId}</span>
                            <span>Agent {v.agentPort}</span>
                            <span>雷达 {v.lidarPort}</span>
                          </>
                        )}
                      </div>
                    </div>
                    <div className="fleet-actions">
                      <button
                        className="secondary-button"
                        disabled={busy}
                        onClick={() =>
                          act({ type: canDisconnect ? 'disconnect' : 'connect', id: v.id })
                        }
                      >
                        {canDisconnect ? '断开' : '连接'}
                      </button>
                      <button
                        className="text-button"
                        onClick={() => {
                          setSelected(v.id)
                          setEditingVehicle(v)
                        }}
                      >
                        编辑
                      </button>
                      <button
                        className="text-button"
                        disabled={busy}
                        onClick={() => act({ type: 'vehicle-remove', id: v.id })}
                      >
                        移除
                      </button>
                      {v.mode === 'simulated' && rt?.connected && state.stations.length > 0 && (
                        <select
                          aria-label={`${v.name} 放置到站点`}
                          value=""
                          disabled={busy || activeRuns.length > 0}
                          onChange={(event) =>
                            act({ type: 'sim-place', id: v.id, stationId: event.target.value })
                          }
                        >
                          <option value="" disabled>
                            放置到站点
                          </option>
                          {state.stations.map((station) => (
                            <option key={station.id} value={station.id}>
                              {station.name}
                            </option>
                          ))}
                        </select>
                      )}
                      {v.mode === 'real' && (
                        <button className="text-button" onClick={() => setSelected(v.id)}>
                          设置定位
                        </button>
                      )}
                    </div>
                  </article>
                )
              })}
            </section>
            {currentVehicle?.mode === 'real' && (
              <section className="panel fleet-localization">
                <div className="panel-heading">
                  <h2>{currentVehicle.name} · 定位准备</h2>
                  <span>{runtime?.message}</span>
                </div>
                <p className="muted-text">
                  {pickingPose
                    ? '在共享地图上按住车辆实际位置，拖向车头方向后松开。'
                    : '在共享地图上选取车辆的实际位置和朝向，也可以手动输入坐标。'}
                </p>
                <div className="fleet-actions">
                  <button
                    className="secondary-button"
                    aria-pressed={pickingPose}
                    disabled={busy || !state.map}
                    onClick={() => setPickingPoseKey(pickingPose ? null : poseKey)}
                  >
                    {pickingPose ? '取消选位' : '在地图上选位'}
                  </button>
                  {(['x', 'y', 'yaw'] as const).map((k) => (
                    <label key={k}>
                      {k === 'yaw' ? '朝向（弧度）' : `${k.toUpperCase()}（米）`}
                      <input
                        type="number"
                        step="any"
                        value={poseValues[k]}
                        onChange={(e) =>
                          setPoseDraft({
                            key: poseKey,
                            values: { ...poseValues, [k]: e.target.value },
                          })
                        }
                      />
                    </label>
                  ))}
                  <button
                    className="secondary-button"
                    disabled={busy || !state.map || !pose || pickingPose || !vehicleOnline(runtime)}
                    onClick={() => {
                      if (pose) act({ type: 'prepare', id: currentVehicle.id, pose })
                    }}
                  >
                    启动定位并设置位姿
                  </button>
                  <button
                    className="primary-button"
                    disabled={busy || !runtime?.canConfirm}
                    onClick={() => act({ type: 'localize-confirm', id: currentVehicle.id })}
                  >
                    确认定位
                  </button>
                  <button
                    className="secondary-button"
                    disabled={busy || !runtime?.connected}
                    onClick={() => act({ type: 'navigation-stop', id: currentVehicle.id })}
                  >
                    关闭该车导航
                  </button>
                </div>
                <FleetMap
                  key={poseKey}
                  state={state}
                  selected={currentVehicle.id}
                  onSelect={setSelected}
                  initialPose={pose}
                  onPickPose={
                    pickingPose
                      ? (picked) => {
                          setPoseDraft({
                            key: poseKey,
                            values: {
                              x: picked.x.toFixed(3),
                              y: picked.y.toFixed(3),
                              yaw: picked.yaw.toFixed(3),
                            },
                          })
                          setPickingPoseKey(null)
                        }
                      : undefined
                  }
                />
                <p className="muted-text">
                  橙色点为选中车辆的地图坐标雷达回波，请核对激光与地图对齐后确认。
                </p>
              </section>
            )}
            <p className="inline-message">
              <AlertCircle size={16} />
              实车连接独立于原单车会话。当前版本在退出客户端时结束车队任务并请求停车；重启后不自动恢复。共享区域按流程预约，不能替代现场避障与全场交通验证。
            </p>
          </>
        )}
      </div>
      {editingPlan && (
        <PlanEditor
          state={state}
          initial={editingPlan === 'new' ? undefined : editingPlan}
          onClose={() => setEditingPlan(null)}
          onSave={async (plan) => {
            await command({ type: 'plan-save', plan })
          }}
        />
      )}
      {editingVehicle && (
        <VehicleEditor
          index={state.vehicles.length}
          mode={mode}
          initial={editingVehicle === 'new' ? undefined : editingVehicle}
          onClose={() => setEditingVehicle(null)}
          onSave={async (vehicle) => {
            await command({ type: 'vehicle-save', vehicle })
          }}
        />
      )}
    </div>
  )
}
