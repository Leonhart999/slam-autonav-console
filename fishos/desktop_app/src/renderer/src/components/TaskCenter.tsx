import { useEffect, useRef, useState } from 'react'
import { CalendarClock, Plus, Play, Power, FileText, Film, Camera, Trash2 } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import type { PatrolPlan, PatrolState } from '../../../shared/patrol'
import { routeStorageKey } from '../../../shared/backup'
import type { RouteDraft } from './route-model'
import TasksPage from './TasksPage'
import InspectionPhotoDrawer from './InspectionPhotoDrawer'

const labels = {
  starting: '正在启动',
  running: '执行中',
  succeeded: '已完成',
  failed: '失败',
  cancelled: '已取消',
  interrupted: '已中断',
  blocked: '未启动',
}
function scheduleText(p: PatrolPlan) {
  return p.schedule.kind === 'daily'
    ? `每天 ${p.schedule.times.join('、')}`
    : p.schedule.kind === 'interval'
      ? `每 ${p.schedule.minutes} 分钟`
      : new Date(p.schedule.at).toLocaleString('zh-CN')
}
function readRoutes(): RouteDraft[] {
  const data: unknown = JSON.parse(localStorage.getItem(routeStorageKey) || '[]')
  if (!Array.isArray(data)) throw Error('保存的巡航路线格式无效')
  return data.filter(
    (r) =>
      r &&
      typeof r.id === 'string' &&
      typeof r.name === 'string' &&
      typeof r.mapPath === 'string' &&
      Array.isArray(r.waypoints) &&
      r.waypoints.length >= 2,
  )
}
export default function TaskCenter(props: {
  robot: RobotState
  onViewRecording: (id?: string) => void
}) {
  const [tab, setTab] = useState<'instant' | 'plans' | 'records'>('instant')
  return (
    <div className="task-center">
      <nav className="patrol-tabs" aria-label="任务中心页面">
        {(['instant', 'plans', 'records'] as const).map((t, i) => (
          <button
            key={t}
            aria-pressed={tab === t}
            className={tab === t ? 'active' : ''}
            onClick={() => setTab(t)}
          >
            {['即时任务', '巡检计划', '执行记录'][i]}
          </button>
        ))}
      </nav>
      <div className="task-center-body">
        <div className="instant-task-panel" hidden={tab !== 'instant'}>
          <TasksPage {...props} />
        </div>
        {tab !== 'instant' && <PatrolPage {...props} tab={tab} onTab={setTab} />}
      </div>
    </div>
  )
}
function PatrolPage({
  robot,
  tab,
  onTab,
  onViewRecording,
}: {
  robot: RobotState
  tab: 'plans' | 'records'
  onTab: (tab: 'instant' | 'plans' | 'records') => void
  onViewRecording: (id?: string) => void
}) {
  const [state, setState] = useState<PatrolState>({ armed: false, plans: [], runs: [], error: '' })
  const [routeData] = useState(() => {
    try {
      return { routes: readRoutes(), error: '' }
    } catch (e) {
      return { routes: [] as RouteDraft[], error: String(e) }
    }
  })
  const [error, setError] = useState(routeData.error)
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [editor, setEditor] = useState<PatrolPlan | null>(null)
  const routes = routeData.routes
  const [selected, setSelected] = useState('')
  const [recordId, setRecordId] = useState('')
  const [confirm, setConfirm] = useState(false)
  const [consent, setConsent] = useState(false)
  const [photo, setPhoto] = useState(false)
  const photoTrigger = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    let alive = true,
      fetching = false
    const refresh = async () => {
      if (fetching) return
      fetching = true
      try {
        const s = await window.desktop.getPatrolState()
        if (alive) setState(s)
      } catch (e) {
        if (alive) setError(String(e))
      } finally {
        fetching = false
      }
    }
    void refresh()
    const timer = setInterval(() => void refresh(), 1500)
    return () => {
      alive = false
      clearInterval(timer)
    }
  }, [])
  async function action(fn: () => Promise<PatrolState>) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      setState(await fn())
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  const plan = state.plans.find((p) => p.id === selected) ?? state.plans[0]
  const record = state.runs.find((r) => r.id === recordId) ?? state.runs[0]
  const active = state.runs.find((r) => r.status === 'running' || r.status === 'starting')
  function newPlan() {
    setEditor({
      id: '',
      name: '新巡检计划',
      enabled: true,
      goal: {
        path: '',
        mapRevision: '',
        revision: '',
        timeout: 180,
        totalTimeout: 1800,
        waypoints: [],
        repeat: 1,
      },
      schedule: { kind: 'daily', times: ['09:00'], minutes: 120, at: '' },
      limit: 30,
      failure: 'abort',
      bag: true,
      video: false,
      vision: false,
      count: 0,
      lastSlot: '',
      nextAt: null,
    })
  }
  function patch(p: Partial<PatrolPlan>) {
    if (editor) setEditor({ ...editor, ...p })
  }
  async function save() {
    if (!editor) return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const s = await window.desktop.savePatrolPlan(editor)
      setState(s)
      setEditor(null)
      setSelected(s.plans.at(-1)?.id ?? '')
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className={`patrol-page ${editor ? 'is-editing' : ''}`}>
      {notice && (
        <p className="inline-message success" role="status">
          {notice}
        </p>
      )}
      {(error || state.error) && (
        <p className="inline-message error" role="alert">
          {error || state.error}
        </p>
      )}
      {editor ? (
        <>
          <div className="patrol-heading patrol-editor-heading">
            <h3>编辑巡检计划</h3>
            <button disabled={busy} onClick={() => setEditor(null)}>
              返回计划列表
            </button>
          </div>
          <div className="patrol-editor-grid">
            <div>
              <section className="panel">
                <h3>方案与执行时间</h3>
                <div className="patrol-form">
                  <label>
                    计划名称
                    <input
                      maxLength={48}
                      value={editor.name}
                      onChange={(e) => patch({ name: e.target.value })}
                    />
                  </label>
                  <label>
                    已保存的巡航路线
                    <select
                      value={editor.goal.routeId ?? ''}
                      onChange={(e) => {
                        const r = routes.find((r) => r.id === e.target.value)
                        if (r)
                          patch({
                            stationNames: r.waypoints.map((w) => w.name),
                            parking: undefined,
                            goal: {
                              path: r.mapPath,
                              mapRevision: r.mapRevision,
                              revision: r.revision,
                              routeId: r.id,
                              routeName: r.name,
                              repeat: 1,
                              timeout: r.timeout,
                              totalTimeout: r.totalTimeout,
                              waypoints: r.waypoints.map(({ regionId, dwell, capture, yaw }) => ({
                                regionId,
                                dwell,
                                capture,
                                yaw,
                              })),
                            },
                          })
                      }}
                    >
                      <option value="">请选择路线</option>
                      {routes.map((r) => (
                        <option key={r.id} value={r.id}>
                          {r.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    执行方式
                    <select
                      value={editor.schedule.kind}
                      onChange={(e) =>
                        patch({
                          schedule: {
                            ...editor.schedule,
                            kind: e.target.value as PatrolPlan['schedule']['kind'],
                          },
                        })
                      }
                    >
                      <option value="daily">每天固定时间</option>
                      <option value="interval">按间隔重复</option>
                      <option value="once">指定时间执行一次</option>
                    </select>
                  </label>
                  <label>
                    执行时间
                    {editor.schedule.kind === 'daily' ? (
                      <input
                        aria-label="每日执行时间"
                        placeholder="09:00,17:00"
                        value={editor.schedule.times.join(',')}
                        onChange={(e) =>
                          patch({
                            schedule: {
                              ...editor.schedule,
                              times: e.target.value.split(/[,，]/).map((s) => s.trim()),
                            },
                          })
                        }
                      />
                    ) : editor.schedule.kind === 'interval' ? (
                      <input
                        aria-label="间隔分钟"
                        type="number"
                        min={1}
                        max={10080}
                        value={editor.schedule.minutes}
                        onChange={(e) =>
                          patch({
                            schedule: { ...editor.schedule, minutes: Number(e.target.value) },
                          })
                        }
                      />
                    ) : (
                      <input
                        aria-label="执行日期时间"
                        type="datetime-local"
                        value={editor.schedule.at}
                        onChange={(e) =>
                          patch({ schedule: { ...editor.schedule, at: e.target.value } })
                        }
                      />
                    )}
                  </label>
                  <label>
                    执行次数上限
                    <input
                      type="number"
                      min={1}
                      max={1000}
                      value={editor.limit}
                      onChange={(e) => patch({ limit: Number(e.target.value) })}
                    />
                  </label>
                  <label>
                    单次任务超时（分钟）
                    <input
                      type="number"
                      min={1}
                      max={1440}
                      value={(editor.goal.totalTimeout ?? 1800) / 60}
                      onChange={(e) =>
                        patch({
                          goal: { ...editor.goal, totalTimeout: Number(e.target.value) * 60 },
                        })
                      }
                    />
                  </label>
                </div>
                {!routes.length && (
                  <p className="muted">请先在“即时任务”的多点巡航中保存至少两个站点的路线。</p>
                )}
              </section>
              <section className="panel">
                <h3>站点与动作</h3>
                <p className="muted">计划保存路线副本。地图或区域变化后须重新选择路线。</p>
                <div className="patrol-table">
                  <table>
                    <thead>
                      <tr>
                        <th>顺序</th>
                        <th>区域站点</th>
                        <th>停留（秒）</th>
                        <th>动作</th>
                      </tr>
                    </thead>
                    <tbody>
                      {editor.goal.waypoints?.map((w, i) => (
                        <tr key={`${w.regionId}-${i}`}>
                          <td>{i + 1}</td>
                          <td>
                            {editor.stationNames?.[i] ??
                              routes.find((r) => r.id === editor.goal.routeId)?.waypoints[i]
                                ?.name ??
                              w.regionId}
                          </td>
                          <td>
                            <input
                              aria-label={`第${i + 1}站停留秒数`}
                              type="number"
                              min={0}
                              max={300}
                              value={w.dwell}
                              onChange={(e) =>
                                patch({
                                  goal: {
                                    ...editor.goal,
                                    waypoints: editor.goal.waypoints?.map((v, n) =>
                                      n === i ? { ...v, dwell: Number(e.target.value) } : v,
                                    ),
                                  },
                                })
                              }
                            />
                          </td>
                          <td>
                            <label>
                              <input
                                type="checkbox"
                                checked={!!w.capture}
                                onChange={(e) =>
                                  patch({
                                    goal: {
                                      ...editor.goal,
                                      waypoints: editor.goal.waypoints?.map((v, n) =>
                                        n === i ? { ...v, capture: e.target.checked } : v,
                                      ),
                                    },
                                  })
                                }
                              />
                              拍照
                            </label>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <label className="patrol-check">
                  <input
                    type="checkbox"
                    checked={!!editor.parking}
                    disabled={!editor.goal.waypoints?.length}
                    onChange={(e) => {
                      const last = editor.goal.waypoints?.at(-1)
                      patch({
                        parking:
                          e.target.checked && last
                            ? {
                                regionId: last.regionId,
                                name: editor.stationNames?.at(-1) ?? last.regionId,
                              }
                            : undefined,
                      })
                    }}
                  />
                  完成后返回指定停车点
                </label>
                {editor.parking && (
                  <label>
                    结束停车点
                    <select
                      value={editor.parking.regionId}
                      onChange={(e) => {
                        const i =
                          editor.goal.waypoints?.findIndex((w) => w.regionId === e.target.value) ??
                          -1
                        patch({
                          parking: {
                            regionId: e.target.value,
                            name: editor.stationNames?.[i] ?? e.target.value,
                          },
                        })
                      }}
                    >
                      {editor.goal.waypoints?.map((w, i) => (
                        <option key={i} value={w.regionId}>
                          {editor.stationNames?.[i] ?? w.regionId}
                        </option>
                      ))}
                    </select>
                  </label>
                )}
              </section>
            </div>
            <div>
              <section className="panel">
                <h3>执行策略</h3>
                <label>
                  单站导航失败
                  <select
                    value={editor.failure}
                    onChange={(e) => patch({ failure: e.target.value as 'abort' | 'skip' })}
                  >
                    <option value="abort">终止本次巡检</option>
                    <option value="skip">跳过失败站点并继续</option>
                  </select>
                </label>
                <p className="muted">定位、雷达或底盘异常始终停止，不适用跳过策略。</p>
                <h3>视觉观察</h3>
                <label className="patrol-check">
                  <input
                    type="checkbox"
                    checked={!!editor.vision}
                    onChange={(e) => patch({ vision: e.target.checked })}
                  />
                  执行时开启物体识别
                </label>
                <p className="muted">需要视觉环境和摄像头；识别用于观察，不控制导航。</p>
                <h3>数据记录</h3>
                <label className="patrol-check">
                  <input
                    type="checkbox"
                    checked={editor.bag}
                    onChange={(e) =>
                      patch({ bag: e.target.checked, video: e.target.checked && editor.video })
                    }
                  />
                  录制 ROS bag
                </label>
                <label className="patrol-check">
                  <input
                    type="checkbox"
                    disabled={!editor.bag}
                    checked={editor.video}
                    onChange={(e) => patch({ video: e.target.checked })}
                  />
                  同时录制视频
                </label>
                <p className="muted">照片、报告和录制关联到本次任务。</p>
              </section>
              <section className="panel">
                <h3>计划预览</h3>
                <p>
                  {editor.schedule.kind === 'interval'
                    ? `每 ${editor.schedule.minutes} 分钟`
                    : editor.schedule.kind === 'daily'
                      ? `每天 ${editor.schedule.times.join('、')}`
                      : editor.schedule.at || '请选择时间'}
                </p>
                <p>最多执行 {editor.limit} 次</p>
                <p className="muted">
                  电脑本地时间 · 错过不补跑
                  <br />
                  多个计划串行执行
                  <br />
                  应用退出后调度停止
                </p>
              </section>
            </div>
          </div>
          <div className="panel patrol-actions patrol-editor-footer">
            <div className="patrol-save-summary">
              <strong>{editor.name || '未命名计划'}</strong>
              <span>{editor.goal.waypoints?.length ?? 0} 个站点 · 修改尚未保存</span>
            </div>
            <button disabled={busy} onClick={() => setEditor(null)}>
              取消
            </button>
            <button className="primary" disabled={busy} onClick={() => void save()}>
              保存计划
            </button>
          </div>
        </>
      ) : tab === 'plans' ? (
        <>
          <section className="panel patrol-heading">
            <div>
              <h3>自动巡检调度</h3>
              <span className="muted">
                {state.armed ? '已开启 · 仅本次会话有效' : '已关闭 · 开启后才会按计划执行'}
              </span>
              <div className="patrol-readiness-summary" aria-label="巡检准备状态">
                <span
                  className={
                    robot.connected && robot.odom.fresh && robot.scan.fresh
                      ? 'is-ready'
                      : 'is-waiting'
                  }
                >
                  {robot.connected && robot.odom.fresh && robot.scan.fresh
                    ? '✓ 设备数据正常'
                    : '! 等待设备数据'}
                </span>
                <span className={robot.navigation.confirmed ? 'is-ready' : 'is-waiting'}>
                  {robot.navigation.confirmed ? '✓ 定位已确认' : '! 定位待确认'}
                </span>
                <span className={state.plans.some((p) => p.enabled) ? 'is-ready' : 'is-waiting'}>
                  {state.plans.some((p) => p.enabled)
                    ? `✓ ${state.plans.filter((p) => p.enabled).length} 项计划参与调度`
                    : '! 尚无参与调度的计划'}
                </span>
              </div>
            </div>
            <button
              className="primary"
              disabled={busy}
              onClick={() => {
                if (state.armed) void action(() => window.desktop.armPatrol(false))
                else {
                  setConsent(false)
                  setConfirm(true)
                }
              }}
            >
              <Power size={16} />
              {state.armed ? '关闭自动巡检调度' : '开启自动巡检调度'}
            </button>
          </section>
          {confirm && (
            <section className="panel patrol-consent">
              <h3>启用本次会话的自动巡检</h3>
              <p>
                启用后，即使切换页面或窗口失去焦点，也会按计划下发实车导航任务。请保持客户端运行。
              </p>
              <label className="patrol-check">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                />
                我已核对地图、定位及现场，允许按计划启动
              </label>
              <div className="patrol-actions">
                <button onClick={() => setConfirm(false)}>返回</button>
                <button
                  className="primary"
                  disabled={!consent || busy}
                  onClick={() => {
                    void action(() => window.desktop.armPatrol(true))
                    setConfirm(false)
                  }}
                >
                  确认启用
                </button>
              </div>
            </section>
          )}
          <div className="patrol-plans-grid">
            <section className="panel">
              <div className="patrol-heading">
                <h3>巡检计划 · {state.plans.length} 项</h3>
                <button className="primary" disabled={busy} onClick={newPlan}>
                  <Plus size={16} />
                  新建计划
                </button>
              </div>
              <div className="patrol-table">
                <table>
                  <thead>
                    <tr>
                      <th>方案与路线</th>
                      <th>执行时间</th>
                      <th>状态</th>
                      <th>操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    {state.plans.map((p) => (
                      <tr key={p.id} className={plan?.id === p.id ? 'selected' : ''}>
                        <td>
                          <button className="patrol-name" onClick={() => setSelected(p.id)}>
                            {p.name}
                          </button>
                          <small>
                            {p.goal.waypoints?.length} 个站点 · 已启动 {p.count}/{p.limit} 次
                          </small>
                        </td>
                        <td>
                          {scheduleText(p)}
                          {p.nextAt && (
                            <small>
                              {state.armed && p.enabled ? '下一次 ' : '计划时间 '}
                              {new Date(p.nextAt).toLocaleTimeString('zh-CN')}
                              {!state.armed ? ' · 调度关闭' : !p.enabled ? ' · 不参与调度' : ''}
                            </small>
                          )}
                        </td>
                        <td>
                          <label>
                            <input
                              type="checkbox"
                              disabled={busy || active?.planId === p.id}
                              checked={p.enabled}
                              onChange={(e) =>
                                void action(() =>
                                  window.desktop.savePatrolPlan({
                                    ...p,
                                    enabled: e.target.checked,
                                  }),
                                )
                              }
                            />
                            参与调度：{p.enabled ? '是' : '否'}
                          </label>
                        </td>
                        <td>
                          <div className="patrol-actions">
                            <button
                              disabled={busy || active?.planId === p.id}
                              onClick={() => setEditor(structuredClone(p))}
                            >
                              编辑
                            </button>
                            <button
                              aria-label={`删除${p.name}`}
                              disabled={busy || active?.planId === p.id}
                              onClick={() => {
                                if (window.confirm(`删除巡检计划“${p.name}”？执行记录会保留。`))
                                  void action(() => window.desktop.removePatrolPlan(p.id))
                              }}
                            >
                              <Trash2 size={15} />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {!state.plans.length && (
                <div className="patrol-empty">
                  <CalendarClock size={32} />
                  <h3>创建第一项巡检计划</h3>
                  <p>选择已保存的巡航路线，配置时间与站点动作。</p>
                </div>
              )}
              <button
                disabled={busy || !plan || !!active}
                onClick={() =>
                  void action(async () => {
                    const s = await window.desktop.runPatrol(plan!.id)
                    onTab('records')
                    return s
                  })
                }
              >
                <Play size={16} />
                立即执行所选计划
              </button>
            </section>
            <section className="panel">
              <h3>{plan?.name ?? '计划详情'}</h3>
              <p className="muted">{plan?.goal.path ?? '选择计划后查看站点与策略'}</p>
              {plan && (
                <>
                  <p>失败策略：{plan.failure === 'skip' ? '跳过失败站点' : '终止本次巡检'}</p>
                  {plan.parking && <p>结束返回：{plan.parking.name}</p>}
                  <p>视觉识别：{plan.vision ? '执行时开启' : '关闭'}</p>
                  <p>录制：{plan.bag ? (plan.video ? 'ROS bag + 视频' : 'ROS bag') : '不录制'}</p>
                  {plan.goal.waypoints?.map((w, i) => (
                    <div className="patrol-station" key={i}>
                      <span>{i + 1}</span>
                      <div>
                        {plan.stationNames?.[i] ?? w.regionId}
                        <small>
                          停留 {w.dwell} 秒 · {w.capture ? '拍照' : '不拍照'}
                        </small>
                      </div>
                    </div>
                  ))}
                </>
              )}
            </section>
          </div>
          <section className="panel">
            <h3>启动条件 · 按计划执行前仍会检查</h3>
            <div className="patrol-checks">
              <div
                className={
                  robot.connected && robot.odom.fresh && robot.scan.fresh
                    ? 'is-ready'
                    : 'is-waiting'
                }
              >
                <strong>
                  {robot.connected && robot.odom.fresh && robot.scan.fresh ? '✓' : '!'} 设备数据
                </strong>
                <small>
                  {robot.connected && robot.odom.fresh && robot.scan.fresh
                    ? '底盘与雷达正常'
                    : '等待有效底盘与雷达数据'}
                </small>
              </div>
              <div className={robot.navigation.confirmed ? 'is-ready' : 'is-waiting'}>
                <strong>{robot.navigation.confirmed ? '✓' : '!'} 地图与定位</strong>
                <small>
                  {robot.navigation.confirmed
                    ? '定位已确认 · 启动前匹配计划地图'
                    : '请到即时任务确认定位'}
                </small>
              </div>
              <div className={state.plans.some((p) => p.enabled) ? 'is-ready' : 'is-waiting'}>
                <strong>{state.plans.some((p) => p.enabled) ? '✓' : '!'} 巡检路线</strong>
                <small>
                  {state.plans.some((p) => p.enabled)
                    ? '已有参与调度的计划'
                    : '请新建计划并选择路线'}
                </small>
              </div>
              <div className={robot.config?.cameraIp ? 'is-ready' : 'is-optional'}>
                <strong>{robot.config?.cameraIp ? '✓' : '○'} 摄像头</strong>
                <small>{robot.config?.cameraIp ? '已配置' : '拍照或录制视频时需要'}</small>
              </div>
              <div className={active ? 'is-waiting' : 'is-ready'}>
                <strong>{active ? '!' : '✓'} 当前任务</strong>
                <small>{active ? '当前巡检执行中' : '启动前检查其他导航与录制'}</small>
              </div>
              <div className={robot.battery?.low ? 'is-waiting' : 'is-optional'}>
                <strong>电池 {robot.battery?.voltage?.toFixed(2) ?? '—'} V</strong>
                <small>
                  {robot.battery?.low ? '低电量，禁止启动' : '沿用底盘低电量告警；未知电量不估算'}
                </small>
              </div>
              <div className="is-optional">
                <strong>磁盘空间</strong>
                <small>录制前检查至少 1 GB 可用</small>
              </div>
            </div>
            <p className="muted patrol-readiness-help">
              请先在即时任务中启动导航、选择对应地图并确认定位。暂停调度只停止后续下发，正在执行的巡检请点击取消。
            </p>
            {!robot.navigation.confirmed && (
              <button onClick={() => onTab('instant')}>去即时任务确认定位</button>
            )}
            {active && (
              <button
                disabled={busy}
                onClick={() => void action(() => window.desktop.cancelPatrol())}
              >
                取消巡检并停车
              </button>
            )}
          </section>
        </>
      ) : (
        <>
          <div className="patrol-heading">
            <h3>巡检执行记录</h3>
            <span className="muted">本机最近 200 次</span>
          </div>
          {!state.runs.length ? (
            <section className="panel patrol-empty patrol-records-empty">
              <FileText size={32} />
              <h3>还没有巡检执行记录</h3>
              <p>执行巡检后，这里会保留结果、站点明细和关联照片。</p>
              <button onClick={() => onTab('plans')}>查看巡检计划</button>
            </section>
          ) : (
            <div className="patrol-records-grid">
              <section className="panel">
                {state.runs.map((r) => (
                  <button
                    key={r.id}
                    className={`patrol-record ${record?.id === r.id ? 'selected' : ''}`}
                    onClick={() => {
                      setRecordId(r.id)
                      setPhoto(false)
                    }}
                  >
                    <strong>{r.name}</strong>
                    <small>
                      {new Date(r.startedAt).toLocaleString('zh-CN')} ·{' '}
                      {r.trigger === 'scheduled' ? '定时启动' : '手动启动'}
                    </small>
                    <span className={`patrol-result-badge is-${r.status}`}>
                      {r.status === 'succeeded'
                        ? '✓ '
                        : ['failed', 'blocked'].includes(r.status)
                          ? '! '
                          : '● '}
                      {labels[r.status]}
                    </span>
                  </button>
                ))}
                {!state.runs.length && <p className="muted">暂无执行记录</p>}
              </section>
              <section className={`panel patrol-record-detail ${photo ? 'is-photo-view' : ''}`}>
                {record ? (
                  <>
                    {active?.id === record.id && (
                      <div className="patrol-record-safety">
                        <strong>本次巡检正在执行</strong>
                        <button
                          disabled={busy}
                          onClick={() => void action(() => window.desktop.cancelPatrol())}
                        >
                          取消并停车
                        </button>
                      </div>
                    )}
                    <div className="patrol-record-result" hidden={photo}>
                      <div className="patrol-heading">
                        <h3>{record.name}</h3>
                        <strong className={`patrol-result-badge is-${record.status}`}>
                          {record.status === 'succeeded'
                            ? '✓ '
                            : ['failed', 'blocked'].includes(record.status)
                              ? '! '
                              : '● '}
                          {labels[record.status]}
                        </strong>
                      </div>
                      <p>启动时间：{new Date(record.startedAt).toLocaleString('zh-CN')}</p>
                      <p>
                        完成站点：
                        {record.task?.stationResults?.filter((r) => r.outcome === 'succeeded')
                          .length ?? 0}{' '}
                        / {record.task?.routeLength ?? '—'}
                      </p>
                      <p className="muted">
                        {record.endedAt
                          ? `结束时间：${new Date(record.endedAt).toLocaleString('zh-CN')}`
                          : '尚未结束'}{' '}
                        · 用时{' '}
                        {Math.max(
                          0,
                          record.endedAt
                            ? Math.floor((record.endedAt - record.startedAt) / 1000)
                            : Math.floor(record.task?.elapsed ?? 0),
                        )}{' '}
                        秒
                      </p>
                      {record.status === 'running' && (
                        <progress
                          className="patrol-progress"
                          aria-label="巡检站点进度"
                          max={record.task?.routeLength ?? 1}
                          value={record.task?.stationResults?.length ?? 0}
                        />
                      )}
                      {(record.message || record.task?.message) && (
                        <p
                          className={`inline-message ${record.status === 'succeeded' ? 'success' : ['failed', 'blocked'].includes(record.status) ? 'error' : ['interrupted', 'cancelled'].includes(record.status) ? 'warning' : 'info'}`}
                        >
                          {record.message || record.task?.message}
                        </p>
                      )}
                      {record.task?.stations?.map((station, i) => {
                        const result = record.task?.stationResults?.find((r) => r.index === i + 1)
                        return (
                          <div key={i} className="patrol-station">
                            <span>{i + 1}</span>
                            <div>
                              {station.name}
                              <small>
                                {result?.message ??
                                  (record.task?.waypointIndex === i + 1 &&
                                  record.status === 'running'
                                    ? '执行中'
                                    : '尚未执行')}
                              </small>
                            </div>
                            <strong>
                              {(
                                {
                                  succeeded: '已完成',
                                  failed: '失败',
                                  skipped: '已跳过',
                                  cancelled: '已取消',
                                } as Record<string, string>
                              )[result?.outcome ?? ''] ??
                                result?.outcome ??
                                '—'}
                            </strong>
                          </div>
                        )
                      })}
                      <div className="patrol-actions">
                        <button
                          disabled={
                            !record.taskId ||
                            busy ||
                            record.status === 'running' ||
                            record.status === 'starting'
                          }
                          onClick={() => {
                            setBusy(true)
                            void window.desktop
                              .exportInspectionReport(record.taskId!)
                              .then((r) => {
                                if (r) setNotice(`报告已保存：${r.path}`)
                              })
                              .catch((e) => setError(String(e)))
                              .finally(() => setBusy(false))
                          }}
                        >
                          <FileText size={16} />
                          导出巡检报告
                        </button>
                        <button
                          ref={photoTrigger}
                          disabled={!record.taskId}
                          onClick={() => setPhoto(true)}
                        >
                          <Camera size={16} />
                          查看照片
                        </button>
                        <button
                          disabled={!record.taskId}
                          onClick={() => onViewRecording(record.taskId!)}
                        >
                          <Film size={16} />
                          打开同步录制
                        </button>
                      </div>
                    </div>
                    {photo && record.taskId && (
                      <InspectionPhotoDrawer
                        taskId={record.taskId}
                        taskName={record.name}
                        onClose={() => {
                          setPhoto(false)
                          queueMicrotask(() => photoTrigger.current?.focus())
                        }}
                      />
                    )}
                  </>
                ) : (
                  <div className="patrol-empty">选择一条执行记录查看详情</div>
                )}
              </section>
            </div>
          )}
        </>
      )}
    </div>
  )
}
