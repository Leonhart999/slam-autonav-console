import { BagToolbar } from './BagPage'
import NavigationProcess, { type NavigationLayers } from './NavigationProcess'
import { useEffect, useState, useRef, type CSSProperties } from 'react'
import {
  FolderOpen,
  Play,
  Square,
  Navigation,
  RefreshCw,
  Crosshair,
  Map as MapIcon,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Camera,
} from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import type { BagState } from '../../../shared/bag'
import type { MapEntry, ParkingPose, RegionDocument } from '../../../shared/regions'
import {
  initialNavigationState,
  terminalTaskStatuses,
  type TaskStatus,
} from '../../../shared/navigation'
import MapCanvas from './MapCanvas'
import CameraPreview from './CameraPreview'
import RoutePlanner, { RouteMonitor } from './RoutePlanner'
import { emptyRoute, validRoute } from './route-model'
import InspectionPhotoDrawer from './InspectionPhotoDrawer'

const stages = {
  idle: '导航环境未启动',
  preparing: '正在检查环境与清理遗留进程',
  starting_localization: '正在启动定位',
  localizing: '等待设置与确认定位',
  starting_navigation: '正在启动导航',
  ready: '导航环境就绪',
  stopping: '正在关闭环境',
  error: '导航环境异常',
}
const outcomes: Record<TaskStatus, string> = {
  preparing: '校验目标',
  enabling: '启用导航',
  sending: '等待接收',
  running: '导航中',
  dwell: '巡航停留',
  pausing: '正在暂停',
  paused: '已暂停',
  route_blocked: '本站待处理',
  cancelling: '正在停止',
  succeeded: '已到达',
  cancelled: '已取消',
  failed: '失败',
  timed_out: '超时',
  interrupted: '已中断',
}

function PoseInputs({
  pose,
  onChange,
  prefix,
}: {
  pose: ParkingPose
  onChange: (pose: ParkingPose) => void
  prefix: string
}) {
  return (
    <div className="grid grid-cols-3 gap-2">
      {(['x', 'y', 'yaw'] as const).map((key) => (
        <label key={key} className="text-xs text-slate-500">
          {key === 'yaw' ? '朝向 °' : `${key.toUpperCase()} m`}
          <input
            aria-label={`${prefix}${key}`}
            type="number"
            step={key === 'yaw' ? 1 : 0.01}
            className="mt-2 block w-full rounded-lg border border-slate-200 p-2 text-sm text-slate-800"
            value={Number((pose[key] * (key === 'yaw' ? 180 / Math.PI : 1)).toFixed(4))}
            onChange={(e) => {
              if (Number.isFinite(e.target.valueAsNumber))
                onChange({
                  ...pose,
                  [key]: e.target.valueAsNumber * (key === 'yaw' ? Math.PI / 180 : 1),
                })
            }}
          />
        </label>
      ))}
    </div>
  )
}

export default function TasksPage({
  robot,
  onViewRecording,
}: {
  robot: RobotState
  onViewRecording: (taskId?: string) => void
}) {
  const nav = robot.navigation ?? initialNavigationState
  const [exportingReport, setExportingReport] = useState('')
  const [reportMessage, setReportMessage] = useState('')
  const [reportError, setReportError] = useState('')
  const [recordingState, setRecordingState] = useState<BagState | null>(null)
  async function exportReport(taskId: string) {
    setExportingReport(taskId)
    setReportMessage('')
    setReportError('')
    try {
      const result = await window.desktop.exportInspectionReport(taskId)
      if (result)
        setReportMessage(
          `巡检报告已保存：${result.path}${result.warnings.length ? ' · ' + result.warnings.join('；') : ''}`,
        )
    } catch (reason) {
      setReportError(reason instanceof Error ? reason.message : '巡检报告导出失败')
    } finally {
      setExportingReport('')
    }
  }
  const [layers, setLayers] = useState<NavigationLayers>({
    plan: true,
    trail: true,
    local: true,
    scan: true,
  })
  const [wideObservation, setWideObservation] = useState(() => window.innerWidth >= 1400)
  useEffect(() => {
    const update = () => setWideObservation(window.innerWidth >= 1400)
    window.addEventListener('resize', update)
    return () => window.removeEventListener('resize', update)
  }, [])
  const [observation, setObservation] = useState<'map' | 'split' | 'video' | null>(null)
  const [maps, setMaps] = useState<MapEntry[]>([])
  const [document, setDocument] = useState<RegionDocument | null>(null)
  const [regionName, setRegionName] = useState('')
  const [goalKind, setGoalKind] = useState<'region' | 'point'>('region')
  const [target, setTarget] = useState<ParkingPose | null>(null)
  const [initial, setInitial] = useState<ParkingPose | null>(null)
  const [mode, setMode] = useState<'view' | 'initial' | 'goal'>('view')
  const [timeout, setTimeout] = useState(180)
  const [routeMode, setRouteMode] = useState(false)
  const [routeDraft, setRouteDraft] = useState(emptyRoute)
  const [selectedStop, setSelectedStop] = useState(-1)
  const workspaceRef = useRef<HTMLDivElement>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [dock, setDock] = useState<'history' | 'logs'>('history')
  const [dockPreference, setDockPreference] = useState({
    taskId: '',
    collapsed: nav.history.length === 0,
  })
  const [detailSelection, setDetailSelection] = useState<{ taskId: string; tab: string } | null>(
    null,
  )
  const [mapShare, setMapShare] = useState(55)
  const [splitDragging, setSplitDragging] = useState(false)
  const dockRef = useRef<HTMLElement>(null)
  const dockDrag = useRef<{ y: number; height: number } | null>(null)
  const [dockHeight, setDockHeight] = useState<number | null>(null)
  const [dockMaxHeight, setDockMaxHeight] = useState(400)
  const [dockResizing, setDockResizing] = useState(false)
  const [photoTask, setPhotoTask] = useState<{ id: string; name: string; photoId?: string } | null>(
    null,
  )
  const photoTrigger = useRef<HTMLButtonElement | null>(null)
  const task = nav.task
  const activeTask = !!task && !terminalTaskStatuses.includes(task.status)
  const dockKey = activeTask ? task.id : ''
  const dockCollapsed = dockPreference.taskId === dockKey ? dockPreference.collapsed : activeTask
  const setDockCollapsed = (collapsed: boolean) => setDockPreference({ taskId: dockKey, collapsed })
  const detailTab = activeTask && detailSelection?.taskId === task.id ? detailSelection.tab : null
  useEffect(() => {
    if (!detailTab) return
    const close = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setDetailSelection(null)
    }
    window.addEventListener('keydown', close)
    return () => window.removeEventListener('keydown', close)
  }, [detailTab])
  const active = nav.status !== 'idle'
  const sameMap =
    !!document && nav.mapPath === document.path && nav.mapRevision === document.mapRevision
  const sameTaskMap =
    sameMap &&
    !!task &&
    !!document &&
    task.mapPath === document.path &&
    (!task.mapRevision || task.mapRevision === document.mapRevision)
  const visualization =
    sameTaskMap && nav.visualization?.taskId === task?.id ? nav.visualization : undefined
  const filtersMatch = !!document && nav.filterRevision === document.revision
  const region = document?.regions.find((r) => r.name === regionName)
  const goal = goalKind === 'region' ? (region?.target ?? null) : target
  const activeRoute = activeTask && !!task.routeLength
  const visibleDockHeight = Math.min(
    dockHeight ?? (activeRoute ? 160 : task ? 200 : 152),
    dockMaxHeight,
  )
  const resizeDock = (height: number) => {
    setDockHeight(Math.round(Math.max(152, Math.min(height, dockMaxHeight))))
    setDockCollapsed(false)
  }
  useEffect(() => {
    const workspace = workspaceRef.current
    const layout = workspace?.querySelector<HTMLElement>('.task-layout')
    if (!workspace || !layout) return
    const updateLimit = () => {
      const occupied = Array.from(workspace.children)
        .filter((el) => el !== layout && el !== dockRef.current)
        .reduce((sum, el) => sum + el.getBoundingClientRect().height, 0)
      const gaps = Math.max(0, workspace.children.length - 1) * 12
      const available =
        window.innerWidth <= 760
          ? window.innerHeight * 0.65
          : workspace.clientHeight - occupied - gaps - 264
      setDockMaxHeight(Math.max(152, Math.floor(available)))
    }
    const observer = new ResizeObserver(updateLimit)
    observer.observe(workspace)
    observer.observe(layout)
    window.addEventListener('resize', updateLimit)
    updateLimit()
    return () => {
      observer.disconnect()
      window.removeEventListener('resize', updateLimit)
    }
  }, [])
  useEffect(() => {
    if (activeRoute) workspaceRef.current?.querySelector('.task-inspector-controls')?.scrollTo(0, 0)
  }, [activeRoute])
  const routeView = routeMode || activeRoute
  const routeReady = validRoute(routeDraft, document)
  const preparationReason = !document
    ? '先选择地图，再确认定位与目标。'
    : !robot.connected
      ? '请先连接设备，再确认定位。'
      : !sameMap
        ? '先启动当前地图的定位环境。'
        : !filtersMatch
          ? '区域配置已变化，请重新启动导航环境。'
          : !nav.confirmed
            ? nav.blockReason || '核对地图中的位置与朝向，然后确认定位。'
            : routeMode && !routeReady
              ? '添加至少两个有效站点，核对路线与执行设置。'
              : !routeMode && !goal
                ? '选择一个区域停车点，或在地图标注目标。'
                : nav.blockReason || '开始后，小车将自动移动。请确认现场通行安全。'
  const selectStop = (index: number) => {
    setSelectedStop(index)
    workspaceRef.current
      ?.querySelector(`[data-route-index="${index}"]`)
      ?.scrollIntoView({ block: 'nearest' })
  }
  const routeStations = activeRoute
    ? (task.stations ?? [])
    : routeDraft.waypoints.map((stop) => ({
        ...stop,
        target: (() => {
          const pose = document?.regions.find((r) => r.id === stop.regionId)?.target
          return pose ? { ...pose, yaw: stop.yaw ?? pose.yaw } : null
        })(),
      }))
  const routeMarks = routeStations.map((station, index) => {
    const result = activeRoute
      ? task.stationResults
          ?.filter((r) => r.cycle === task.routeCycle && r.index === index + 1)
          .at(-1)
      : null
    const current = activeRoute && index === (task.waypointIndex ?? 1) - 1
    return {
      target: station.target,
      label: String(index + 1),
      status:
        current && task.status === 'route_blocked'
          ? 'blocked'
          : result?.outcome === 'succeeded'
            ? 'done'
            : current
              ? 'current'
              : 'pending',
    }
  })
  const accept = (next: RegionDocument) => {
    setDocument(next)
    setRegionName(next.regions.find((r) => r.target)?.name ?? '')
    setTarget(null)
    setInitial(null)
    setMode('view')
    setError('')
  }
  useEffect(() => {
    let alive = true
    void window.desktop
      .listRegionMaps()
      .then((next) => {
        if (alive) setMaps(next)
      })
      .catch((e: Error) => {
        if (alive) setError(e.message)
      })
    return () => {
      alive = false
    }
  }, [])
  useEffect(() => {
    let alive = true
    if (nav.mapPath)
      void window.desktop
        .loadRegions(nav.mapPath)
        .then((next) => {
          if (alive) accept(next)
        })
        .catch((e: Error) => {
          if (alive) setError(e.message)
        })
    return () => {
      alive = false
    }
  }, [nav.mapPath])
  const run = async (operation: () => Promise<unknown>, message = '') => {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await operation()
      setNotice(message)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }
  const autoInitializing = ['waiting', 'requesting'].includes(nav.autoStatus)
  const autoRunning = autoInitializing || nav.autoStatus === 'searching'
  const canStart =
    !busy &&
    !!document &&
    robot.connected &&
    robot.odom.fresh &&
    robot.scan.fresh &&
    !['starting', 'running', 'stopping'].includes(robot.mapping.status)
  const canLocate =
    !busy &&
    !activeTask &&
    !autoInitializing &&
    sameMap &&
    ['localizing', 'ready'].includes(nav.status)
  const history = nav.history.filter((t) => terminalTaskStatuses.includes(t.status))
  const cameraDisclosure = (
    <details
      key="camera"
      className="task-camera-disclosure"
      open={activeTask || observation === 'split' || observation === 'video'}
    >
      <summary>前视摄像头</summary>
      <div className="task-camera">
        <CameraPreview
          ip={robot.config?.cameraIp ?? ''}
          expanded={observation === 'video'}
          toggle={() => setObservation(observation === 'video' ? 'split' : 'video')}
          autoStartKey={activeTask && task.status !== 'cancelling' ? task.id : ''}
        />
        <p className="task-camera-note">导航开始时自动预览 · 视频中断不影响导航</p>
      </div>
    </details>
  )
  const inspectorControls = (
    <div
      key="controls"
      className={`task-inspector-controls ${activeTask ? 'execution-details' : ''}`}
    >
      {activeTask && (
        <nav className="execution-detail-tabs" aria-label="执行详情">
          {['station', 'process', 'recording', 'location'].map((tab, i) => (
            <button
              key={tab}
              aria-label={['站点详情', '导航过程', '录制与识别', '地图与定位'][i]}
              aria-expanded={detailTab === tab}
              aria-controls={`execution-${tab}`}
              onClick={() =>
                setDetailSelection({ taskId: task.id, tab: detailTab === tab ? '' : tab })
              }
            >
              {
                [
                  <Navigation size={17} />,
                  <Crosshair size={17} />,
                  <Camera size={17} />,
                  <MapIcon size={17} />,
                ][i]
              }
              <span className="execution-label">
                {['站点详情', '导航过程', '录制与识别', '地图与定位'][i]}
              </span>
              <span className="execution-label-compact" aria-hidden="true">
                {['站点', '过程', '录制', '定位'][i]}
              </span>
              <ChevronDown size={14} />
            </button>
          ))}
        </nav>
      )}
      {activeTask && detailTab && (
        <div className="execution-detail-heading">
          <strong>
            {
              (
                {
                  station: '站点详情',
                  process: '导航过程',
                  recording: '录制与识别',
                  location: '地图与定位',
                } as Record<string, string>
              )[detailTab]
            }
          </strong>
          <button className="text-button" onClick={() => setDetailSelection(null)}>
            <ChevronUp size={15} /> 收起详情
          </button>
        </div>
      )}
      <div
        id="execution-location"
        className="execution-detail-content"
        hidden={activeTask && detailTab !== 'location'}
      >
        <details
          className="panel location-disclosure"
          open={activeTask || !routeView || !nav.confirmed}
        >
          <summary>
            1 · 地图与定位 · <span>{nav.confirmed ? '已确认' : stages[nav.status]}</span>
          </summary>
          <section className="inspector-section">
            <h2>地图与定位</h2>
            <dl className="property-list">
              <div>
                <dt>当前地图</dt>
                <dd title={document?.path}>
                  {document
                    ? (maps.find((m) => m.path === document.path)?.name ??
                      document.path.split('/').slice(-2).join('/'))
                    : '未选择'}
                </dd>
              </div>
              <div>
                <dt>定位状态</dt>
                <dd className={nav.confirmed ? 'text-emerald-700' : ''}>
                  {nav.confirmed ? (
                    <>
                      <CheckCircle2 size={15} />
                      定位已确认
                    </>
                  ) : nav.status === 'localizing' && nav.autoStatus && nav.autoStatus !== 'idle' ? (
                    (
                      {
                        waiting: '等待自动定位',
                        requesting: '正在初始化',
                        searching: '正在估计位置',
                        review: '位置估计待核对',
                        failed: '需重试或手动定位',
                      } as const
                    )[nav.autoStatus]
                  ) : (
                    stages[nav.status]
                  )}
                </dd>
              </div>
            </dl>
            {!active && (
              <div className="grid gap-2">
                <button
                  className="primary-button w-full justify-center"
                  disabled={!canStart}
                  onClick={() =>
                    void run(() =>
                      window.desktop.startNavigation(document!.path, document!.mapRevision, true),
                    )
                  }
                >
                  <Crosshair size={15} />
                  自动定位
                </button>
                <button
                  className="secondary-button w-full justify-center"
                  disabled={!canStart}
                  onClick={() =>
                    void run(() =>
                      window.desktop.startNavigation(document!.path, document!.mapRevision, false),
                    )
                  }
                >
                  <Play size={15} />
                  手动定位
                </button>
                <p className="inspector-help">
                  自动估计当前位置，不驱动小车。结果需人工核对后确认。
                </p>
              </div>
            )}
            {active && !nav.confirmed && nav.autoStatus && nav.autoStatus !== 'idle' && (
              <p
                role="status"
                className={`inline-message ${nav.autoStatus === 'failed' ? 'warning' : 'info'} mb-3`}
              >
                {nav.autoMessage}
              </p>
            )}
            {nav.status === 'localizing' && (
              <div className="mb-3 grid gap-2">
                <button
                  className="secondary-button w-full justify-center"
                  disabled={busy || activeTask || autoRunning || !sameMap}
                  onClick={() =>
                    void run(async () => {
                      await window.desktop.autoLocalize()
                      setMode('view')
                      setInitial(null)
                    })
                  }
                >
                  <RefreshCw size={15} />
                  {autoRunning ? '自动定位进行中…' : '重试自动定位'}
                </button>
                <button
                  className="text-button"
                  disabled={!canLocate}
                  onClick={() => setMode('initial')}
                >
                  手动标注初始位置
                </button>
              </div>
            )}
            {initial && (
              <fieldset disabled={!canLocate} className="pose-draft">
                <h3>初始位置草稿</h3>
                <PoseInputs pose={initial} onChange={setInitial} prefix="初始" />
                <button
                  className="secondary-button w-full justify-center"
                  disabled={!canLocate}
                  onClick={() =>
                    void run(async () => {
                      await window.desktop.setInitialPose(initial)
                      setMode('view')
                      setInitial(null)
                    }, '初始位置已发送，请观察红色激光点与墙面是否对齐')
                  }
                >
                  发送初始位置
                </button>
              </fieldset>
            )}
            {!nav.confirmed && active && (
              <>
                <p className="inspector-help">
                  {nav.localizationReason || '请核对激光与墙面、小车位置和朝向是否与现场一致。'}
                </p>
                {active && (
                  <button
                    className="primary-button w-full justify-center"
                    disabled={busy || !sameMap || !nav.canConfirm}
                    onClick={() => void run(() => window.desktop.confirmLocalization())}
                  >
                    已核对对齐，确认定位
                  </button>
                )}
              </>
            )}
            <details className="task-pose-disclosure">
              <summary>机器人坐标 · 技术详情</summary>
              <h3 className="property-subtitle">
                机器人位置 <span>地图坐标</span>
              </h3>
              <div className="pose-readout">
                {(['x', 'y', 'yaw'] as const).map((key) => (
                  <div key={key}>
                    <span>{key === 'yaw' ? '朝向 (°)' : `${key.toUpperCase()} (m)`}</span>
                    <output>
                      {sameMap && nav.pose
                        ? (nav.pose[key] * (key === 'yaw' ? 180 / Math.PI : 1)).toFixed(
                            key === 'yaw' ? 1 : 2,
                          )
                        : '—'}
                    </output>
                  </div>
                ))}
              </div>
            </details>
          </section>
        </details>
      </div>
      <div
        id="execution-station"
        className="execution-detail-content"
        hidden={activeTask && detailTab !== 'station'}
      >
        {activeRoute && <RouteMonitor task={task} selected={selectedStop} onSelect={selectStop} />}
        {!activeRoute && (
          <section className="panel inspector-section inspector-goal">
            <h2>2 · 目标与执行</h2>
            <div className="task-start-action">
              <div className="task-goal-summary">
                <strong>
                  {routeMode
                    ? routeDraft.name || '巡航路线草稿'
                    : goalKind === 'region'
                      ? region?.name || '尚未选择目标'
                      : target
                        ? '临时目标已标注'
                        : '尚未选择目标'}
                </strong>
                <span>
                  {routeMode
                    ? `${routeDraft.waypoints.length} 站 · ${routeDraft.repeat} 轮`
                    : goalKind === 'region'
                      ? '区域停车点'
                      : '临时指定位置'}
                </span>
              </div>
              <p className="inspector-help">{preparationReason}</p>
              {routeMode && (
                <div className="task-route-summary">
                  <div>
                    <span>首末站</span>
                    <strong title={routeDraft.waypoints.map((stop) => stop.name).join(' → ')}>
                      {!routeDraft.waypoints.length
                        ? '未添加站点'
                        : routeDraft.waypoints.length === 1
                          ? `${routeDraft.waypoints[0].name} → 待添加下一站`
                          : `${routeDraft.waypoints[0].name} → ${routeDraft.waypoints.at(-1)?.name}`}
                    </strong>
                  </div>
                  <div>
                    <span>录制策略</span>
                    <strong>
                      {!recordingState
                        ? '正在读取设置'
                        : !recordingState.enabled
                          ? '不录制'
                          : recordingState.videoEnabled
                            ? 'ROS bag + 视频'
                            : 'ROS bag'}
                    </strong>
                  </div>
                </div>
              )}
              <button
                className="primary-button w-full justify-center"
                disabled={
                  busy ||
                  !sameMap ||
                  !filtersMatch ||
                  (!routeMode && (!goal || timeout < 10 || timeout > 1800)) ||
                  (routeMode && !routeReady) ||
                  !nav.canNavigate
                }
                onClick={() =>
                  void run(async () => {
                    await window.desktop.sendNavigationGoal({
                      path: document!.path,
                      mapRevision: document!.mapRevision,
                      revision: document!.revision,
                      timeout: routeMode ? routeDraft.timeout : timeout,
                      ...(routeMode
                        ? {
                            routeId: routeDraft.id,
                            routeName: routeDraft.name,
                            repeat: routeDraft.repeat,
                            totalTimeout: routeDraft.totalTimeout,
                            waypoints: routeDraft.waypoints.map(
                              ({ regionId, dwell, yaw, capture }) => ({
                                regionId,
                                dwell,
                                yaw,
                                ...(capture === undefined ? {} : { capture }),
                              }),
                            ),
                          }
                        : goalKind === 'region'
                          ? { regionName }
                          : { target: goal! }),
                    })
                    setMode('view')
                  })
                }
              >
                <Navigation size={16} />
                {routeMode ? '开始巡航' : '开始导航'}
              </button>
            </div>
            <fieldset disabled={busy || activeTask}>
              <div className="mb-3 grid grid-cols-2 gap-1 rounded-lg bg-slate-100 p-1">
                <button
                  className={`rounded-md px-2 py-2 text-xs ${!routeMode ? 'bg-white shadow-sm' : 'text-slate-500'}`}
                  aria-pressed={!routeMode}
                  onClick={() => setRouteMode(false)}
                >
                  单点导航
                </button>
                <button
                  className={`rounded-md px-2 py-2 text-xs ${routeMode ? 'bg-white shadow-sm' : 'text-slate-500'}`}
                  aria-pressed={routeMode}
                  onClick={() => {
                    setRouteMode(true)
                    setMode('view')
                  }}
                >
                  多点巡航
                </button>
              </div>
              {routeMode && (
                <RoutePlanner
                  document={document}
                  history={nav.history}
                  draft={routeDraft}
                  onChange={setRouteDraft}
                  selected={selectedStop}
                  onSelect={selectStop}
                />
              )}
            </fieldset>
            <fieldset disabled={busy || activeTask} className="inspector-fields">
              {!routeMode && (
                <>
                  <label className="property-field">
                    <span>目标类型</span>
                    <select
                      aria-label="导航目标类型"
                      value={goalKind}
                      onChange={(e) => {
                        setGoalKind(e.target.value as 'region' | 'point')
                        setMode('view')
                      }}
                    >
                      <option value="region">区域停车点</option>
                      <option value="point">临时指定位置</option>
                    </select>
                  </label>
                  {goalKind === 'region' ? (
                    <>
                      <label className="property-field">
                        <span>目标区域</span>
                        <select
                          aria-label="导航目标区域"
                          value={regionName}
                          onChange={(e) => setRegionName(e.target.value)}
                        >
                          <option value="">请选择区域</option>
                          {document?.regions.map((r) => (
                            <option key={r.id} value={r.name} disabled={!r.target}>
                              {r.name}
                              {r.target ? '' : '（未设置停车点）'}
                            </option>
                          ))}
                        </select>
                      </label>
                      <button
                        className="text-button"
                        disabled={!document}
                        onClick={() =>
                          void run(async () =>
                            accept(await window.desktop.loadRegions(document!.path)),
                          )
                        }
                      >
                        <RefreshCw size={13} />
                        重新加载已保存的区域
                      </button>
                      {goal && (
                        <div className="pose-readout">
                          {(['x', 'y', 'yaw'] as const).map((key) => (
                            <div key={key}>
                              <span>{key === 'yaw' ? '朝向 (°)' : `${key.toUpperCase()} (m)`}</span>
                              <output>
                                {(goal[key] * (key === 'yaw' ? 180 / Math.PI : 1)).toFixed(
                                  key === 'yaw' ? 1 : 2,
                                )}
                              </output>
                            </div>
                          ))}
                        </div>
                      )}
                    </>
                  ) : (
                    <>
                      <button
                        className="secondary-button w-full justify-center"
                        disabled={!document}
                        onClick={() => setMode(mode === 'goal' ? 'view' : 'goal')}
                      >
                        <Crosshair size={15} />
                        {mode === 'goal' ? '结束目标标注' : '在地图选择目标与朝向'}
                      </button>
                      {target && <PoseInputs pose={target} onChange={setTarget} prefix="目标" />}
                    </>
                  )}
                </>
              )}
              {!routeMode && (
                <label className="property-field">
                  <span>任务超时 (秒)</span>
                  <input
                    aria-label="导航超时秒数"
                    type="number"
                    min={10}
                    max={1800}
                    step={10}
                    value={timeout}
                    onChange={(e) => setTimeout(e.target.valueAsNumber || 0)}
                  />
                </label>
              )}
            </fieldset>
          </section>
        )}
      </div>
      <div
        id="execution-recording"
        className="execution-detail-content"
        hidden={activeTask && detailTab !== 'recording'}
      >
        {activeTask ? (
          <BagToolbar onView={() => onViewRecording(task?.id)} onStateChange={setRecordingState} />
        ) : (
          <details className="task-recording-disclosure">
            <summary>录制设置 · 可选</summary>
            <BagToolbar
              onView={() => onViewRecording(task?.id)}
              onStateChange={setRecordingState}
            />
          </details>
        )}
        {activeTask && (
          <p className="inspector-help">识别开关与筛选位于摄像头工具栏。录制保存原始视频。</p>
        )}
      </div>
      <div
        id="execution-process"
        className="execution-detail-content"
        hidden={activeTask && detailTab !== 'process'}
      >
        {routeView && (
          <div className="route-panel-heading">
            <strong>{activeRoute ? '执行监控' : '路线编排'}</strong>
            <span>{activeRoute ? '执行中可查看站点' : '按顺序停车巡航'}</span>
          </div>
        )}

        {sameTaskMap && task && (
          <NavigationProcess nav={nav} robot={robot} layers={layers} onLayers={setLayers} />
        )}
        {!task && <p className="inspector-help">开始任务后可查看导航过程。</p>}
      </div>
    </div>
  )
  return (
    <div
      ref={workspaceRef}
      className={`task-workspace ${routeView ? 'is-route-workspace' : ''} ${activeRoute ? 'is-route-monitoring' : ''} ${activeTask ? 'is-executing' : 'is-preparing'} ${detailTab ? 'has-execution-detail' : ''} ${splitDragging ? 'is-split-dragging' : ''}`}
    >
      {(error || nav.error || notice || !!document?.issues.length) && (
        <div className="task-messages">
          {(error || nav.error) && (
            <p role="alert" className="inline-message error">
              {error || nav.error}
            </p>
          )}
          {notice && (
            <p role="status" className="inline-message info">
              {notice}
            </p>
          )}
          {!!document?.issues.length && (
            <p className="inline-message warning">{document.issues.join('；')}</p>
          )}
        </div>
      )}
      <nav className="task-observation-tabs" aria-label="任务观察视图">
        {(['map', 'split', 'video'] as const).map((v, i) => (
          <button
            key={v}
            aria-pressed={(observation ?? (activeTask && wideObservation ? 'split' : 'map')) === v}
            onClick={() => setObservation(v)}
          >
            {['地图优先', '双屏观察', '视频优先'][i]}
          </button>
        ))}
      </nav>
      {activeRoute && (
        <section
          className={`panel route-execution-bar ${task.status === 'route_blocked' ? 'needs-attention' : ''}`}
          aria-label="巡航执行状态"
        >
          <div>
            <strong>
              {task.routeName || task.name} · 第 {task.routeCycle}/{task.routeRepeat} 轮 · 第{' '}
              {task.waypointIndex}/{task.routeLength} 站
            </strong>
            <p role="status">
              {task.status === 'dwell'
                ? `正在停留 · 剩余 ${Math.ceil(task.dwellRemaining ?? 0)} 秒`
                : task.message}
            </p>
            <small>
              下一站：
              {task.stations?.[task.waypointIndex ?? 1]?.name ??
                ((task.routeCycle ?? 1) < (task.routeRepeat ?? 1)
                  ? task.stations?.[0]?.name
                  : '本轮结束后完成')}{' '}
              · 距当前站点 {task.distance === null ? '—' : `${task.distance.toFixed(2)} m`} · 已用{' '}
              {Math.round(task.elapsed)} 秒 · 暂停 {Math.round(task.pausedSeconds ?? 0)} 秒
            </small>
          </div>
          <div className="route-actions">
            {task.status === 'route_blocked' ? (
              <>
                <button
                  className="primary-button"
                  disabled={busy || task.routeChecking || !!nav.blockReason}
                  onClick={() => void run(() => window.desktop.navigationRouteAction('retry'))}
                >
                  重试本站
                </button>
                <button
                  className="secondary-button"
                  disabled={busy || task.routeChecking || !!nav.blockReason}
                  onClick={() => void run(() => window.desktop.navigationRouteAction('skip'))}
                >
                  跳过本站
                </button>
              </>
            ) : (
              <button
                className="primary-button"
                disabled={
                  busy ||
                  task.routeChecking ||
                  !['enabling', 'sending', 'running', 'dwell', 'paused'].includes(task.status)
                }
                onClick={() =>
                  void run(() =>
                    task.status === 'paused'
                      ? window.desktop.resumeNavigationRoute()
                      : window.desktop.pauseNavigationRoute(),
                  )
                }
              >
                {task.status === 'paused'
                  ? '继续巡航'
                  : task.status === 'pausing'
                    ? '正在暂停…'
                    : '暂停巡航'}
              </button>
            )}
            <button
              className="stop-button"
              disabled={task.status === 'cancelling'}
              onClick={() => void run(() => window.desktop.cancelNavigation())}
            >
              结束巡航并停车
            </button>
          </div>
        </section>
      )}
      {activeTask && !activeRoute && (
        <section className="panel route-execution-bar" aria-label="当前任务">
          <div>
            <strong>
              {task.name} · {outcomes[task.status]}
            </strong>
            <p role="status">{task.message}</p>
            <small>
              剩余距离 {task.distance === null ? '—' : `${task.distance.toFixed(2)} m`} · 已用{' '}
              {Math.round(task.elapsed)} 秒 · 恢复次数 {task.recoveries}
            </small>
          </div>
          <button
            className="stop-button"
            disabled={busy || task.status === 'cancelling'}
            onClick={() => void run(() => window.desktop.cancelNavigation())}
          >
            <Square size={16} />
            取消导航并停车
          </button>
        </section>
      )}
      <div
        style={{ '--map-share': `${mapShare}%` } as CSSProperties}
        className={`task-layout observation-${observation ?? (activeTask && wideObservation ? 'split' : 'map')} ${photoTask ? 'has-photo-drawer' : ''}`}
      >
        <section className="panel task-map-panel" aria-label="导航地图与实时定位">
          <div className="task-map-toolbar">
            <label htmlFor="navigation-map">导航地图</label>
            <select
              id="navigation-map"
              aria-label="选择导航地图"
              value={document?.path ?? ''}
              disabled={busy || active}
              onChange={(e) => {
                if (e.target.value)
                  void run(async () => accept(await window.desktop.loadRegions(e.target.value)))
              }}
            >
              <option value="">请选择已保存的地图</option>
              {document && !maps.some((m) => m.path === document.path) && (
                <option value={document.path}>{document.path}</option>
              )}
              {maps.map((map) => (
                <option key={map.path} value={map.path}>
                  {map.name}
                </option>
              ))}
            </select>
            <button
              className="secondary-button"
              disabled={busy || active}
              title="打开地图文件（YAML）"
              onClick={() =>
                void run(async () => {
                  const path = await window.desktop.chooseRegionMap()
                  if (path) accept(await window.desktop.loadRegions(path))
                })
              }
            >
              <FolderOpen size={16} />
              <span>打开地图</span>
            </button>
            <button
              aria-label="刷新导航地图列表"
              title="刷新地图列表"
              className="secondary-button icon-button"
              disabled={busy}
              onClick={() => void run(async () => setMaps(await window.desktop.listRegionMaps()))}
            >
              <RefreshCw size={16} />
            </button>
            <button
              className="secondary-button"
              disabled={!canLocate}
              aria-label={mode === 'initial' ? '结束位置标注' : '在地图标注初始位置'}
              onClick={() => setMode(mode === 'initial' ? 'view' : 'initial')}
            >
              <Crosshair size={16} />
              <span>{mode === 'initial' ? '结束标注' : '设置初始位置'}</span>
            </button>
            <button
              className="secondary-button"
              disabled={busy || !active || nav.status === 'stopping'}
              onClick={() => void run(() => window.desktop.stopNavigation())}
            >
              <Square size={15} />
              <span>关闭导航环境</span>
            </button>
          </div>
          <div className={`task-map-surface ${busy ? 'pointer-events-none' : ''}`}>
            {document ? (
              <MapCanvas
                key={document.path + document.mapRevision}
                label="任务导航地图"
                fill
                frame={document.frame}
                pose={sameMap ? nav.pose : null}
                route={
                  routeView
                    ? { marks: routeMarks, selected: selectedStop, onSelect: selectStop }
                    : undefined
                }
                overlay={{
                  scan: sameMap && layers.scan && robot.connected ? nav.scanPoints : [],
                  path: sameMap && layers.plan ? nav.path : [],
                  trail: sameMap && layers.trail && visualization ? visualization.trail : [],
                  localPath:
                    sameMap &&
                    layers.local &&
                    robot.connected &&
                    robot.bridge === 'ready' &&
                    task?.status === 'running' &&
                    nav.status === 'ready' &&
                    !!nav.pose &&
                    visualization?.localFresh
                      ? visualization.localPath
                      : [],
                  goal: activeTask ? task.target : routeView ? null : goal,
                  initial,
                }}
                editor={{
                  mode: activeTask || mode === 'view' ? 'pan' : 'target',
                  regions: routeView
                    ? document.regions.map((r) => ({ ...r, target: null }))
                    : document.regions,
                  selectedId: routeView ? null : (region?.id ?? null),
                  onPoint: () => {},
                  onVertex: () => {},
                  onSelect: (id) => {
                    if (routeView) {
                      const index = routeStations.findIndex((r) => r.regionId === id)
                      if (index >= 0) selectStop(index)
                      return
                    }
                    if (activeTask) return
                    const next = document.regions.find((r) => r.id === id)
                    if (next?.target) {
                      setRegionName(next.name)
                      setGoalKind('region')
                    }
                  },
                  onTarget: (pose) => {
                    if (mode === 'initial') setInitial(pose)
                    if (mode === 'goal') {
                      setTarget(pose)
                      setGoalKind('point')
                    }
                  },
                }}
              />
            ) : (
              <div className="map-empty-state">
                <MapIcon size={40} strokeWidth={1.2} />
                <h2>选择导航地图</h2>
                <p>打开已保存的地图，尝试自动定位或手动设置初始位置。</p>
                <p>可以使用区域停车点，也可以指定临时目标。</p>
              </div>
            )}
          </div>
          <div className="map-caption">
            <span>
              {mode === 'view'
                ? '拖动平移 · 滚轮缩放'
                : mode === 'initial'
                  ? '标注实际位置，拖动确定车头朝向 · 右键平移'
                  : '标注目标位置，拖动确定到点朝向 · 右键平移'}
            </span>
            <span>
              {routeView
                ? '编号为站点 · 灰色虚线为访问顺序'
                : '绿色小车 · 蓝色规划 · 青色轨迹 · 紫色预测 · 橙色目标'}
            </span>
          </div>
        </section>
        {activeTask &&
          (observation ?? (wideObservation ? 'split' : 'map')) === 'split' &&
          !photoTask && (
            <div
              className="task-view-divider"
              role="separator"
              aria-label="调整地图与视频比例"
              aria-orientation="vertical"
              tabIndex={0}
              aria-valuemin={35}
              aria-valuemax={65}
              aria-valuenow={mapShare}
              onPointerDown={(event) => {
                event.currentTarget.setPointerCapture(event.pointerId)
                setSplitDragging(true)
              }}
              onPointerMove={(event) => {
                if (!event.currentTarget.hasPointerCapture(event.pointerId)) return
                const bounds = event.currentTarget.parentElement!.getBoundingClientRect()
                setMapShare(
                  Math.round(
                    Math.max(
                      35,
                      Math.min(65, ((event.clientX - bounds.left) / bounds.width) * 100),
                    ),
                  ),
                )
              }}
              onPointerUp={(event) => {
                event.currentTarget.releasePointerCapture(event.pointerId)
                setSplitDragging(false)
              }}
              onLostPointerCapture={() => setSplitDragging(false)}
              onKeyDown={(event) => {
                const delta = event.key === 'ArrowLeft' ? -5 : event.key === 'ArrowRight' ? 5 : 0
                if (delta || event.key === 'Home') {
                  event.preventDefault()
                  setMapShare(
                    event.key === 'Home' ? 55 : Math.max(35, Math.min(65, mapShare + delta)),
                  )
                }
              }}
            >
              <span />
            </div>
          )}
        <aside
          className={`task-inspector ${photoTask ? 'is-photo-hidden' : ''}`}
          inert={!!photoTask}
          aria-label="导航操作面板"
        >
          {activeTask
            ? [cameraDisclosure, inspectorControls]
            : [inspectorControls, cameraDisclosure]}
        </aside>
        {photoTask && (
          <InspectionPhotoDrawer
            key={`${photoTask.id}:${photoTask.photoId ?? ''}`}
            taskId={photoTask.id}
            taskName={photoTask.name}
            initialId={photoTask.photoId}
            onClose={() => {
              setPhotoTask(null)
              queueMicrotask(() => photoTrigger.current?.focus())
            }}
          />
        )}
      </div>
      <section
        ref={dockRef}
        className={`panel task-dock ${dockCollapsed ? 'is-collapsed' : ''} ${dockResizing ? 'is-resizing' : ''}`}
        style={dockCollapsed ? undefined : { flexBasis: visibleDockHeight }}
        aria-label="任务记录与日志"
      >
        <div
          className="task-dock-resizer"
          role="separator"
          tabIndex={0}
          aria-label="调整任务面板高度"
          aria-orientation="horizontal"
          aria-valuemin={152}
          aria-valuemax={dockMaxHeight}
          aria-valuenow={Math.round(visibleDockHeight)}
          aria-valuetext={dockCollapsed ? '已收起' : `${Math.round(visibleDockHeight)} 像素`}
          title="向上拖动展开任务记录，向下拖动缩小；方向键可调整高度"
          onPointerDown={(event) => {
            if (event.button !== 0) return
            event.preventDefault()
            event.currentTarget.focus()
            event.currentTarget.setPointerCapture(event.pointerId)
            dockDrag.current = { y: event.clientY, height: visibleDockHeight }
            setDockCollapsed(false)
            setDockResizing(true)
          }}
          onPointerMove={(event) => {
            if (dockDrag.current)
              resizeDock(dockDrag.current.height + dockDrag.current.y - event.clientY)
          }}
          onPointerUp={(event) => {
            if (event.currentTarget.hasPointerCapture(event.pointerId))
              event.currentTarget.releasePointerCapture(event.pointerId)
            dockDrag.current = null
            setDockResizing(false)
          }}
          onPointerCancel={() => {
            dockDrag.current = null
            setDockResizing(false)
          }}
          onLostPointerCapture={() => {
            dockDrag.current = null
            setDockResizing(false)
          }}
          onKeyDown={(event) => {
            const next = {
              ArrowUp: visibleDockHeight + 24,
              ArrowDown: visibleDockHeight - 24,
              Home: 152,
              End: dockMaxHeight,
            }[event.key]
            if (next !== undefined) {
              event.preventDefault()
              resizeDock(next)
            }
          }}
        />
        <div className="task-dock-header">
          <div className="flex items-center gap-3">
            <button
              className="dock-tab"
              aria-pressed={dock === 'history'}
              onClick={() => {
                setDock('history')
                setDockCollapsed(false)
              }}
            >
              任务记录
            </button>
            <button
              className="dock-tab"
              aria-pressed={dock === 'logs'}
              onClick={() => {
                setDock('logs')
                setDockCollapsed(false)
              }}
            >
              定位与导航日志
            </button>
            <span className="text-xs text-slate-500">最多 50 条</span>
          </div>
          <div className="flex min-w-0 items-center gap-3">
            <span className="task-summary">
              当前任务：
              {task
                ? `${task.name} · ${task.routeLength && task.status === 'succeeded' ? '巡航完成' : outcomes[task.status]}`
                : '等待下发任务'}
            </span>
            <button
              className="secondary-button icon-button"
              aria-label={dockCollapsed ? '展开任务面板' : '收起任务面板'}
              onClick={() => setDockCollapsed(!dockCollapsed)}
            >
              {dockCollapsed ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
            </button>
          </div>
        </div>
        {task && !activeTask && (
          <div className="task-current" aria-label="当前任务">
            <div className="task-current-details">
              <span>
                已用 <strong>{task.elapsed.toFixed(1)} s</strong>
              </span>
              <span>
                {task.status === 'succeeded' ? '到点偏差' : '剩余距离'}{' '}
                <strong>{task.distance === null ? '—' : `${task.distance.toFixed(2)} m`}</strong>
              </span>
              <span>恢复次数 {task.recoveries}</span>
              {!!task.routeLength && (
                <span>
                  巡航 {task.routeCycle ?? 1}/{task.routeRepeat ?? 1} · 点位{' '}
                  {task.waypointIndex ?? 1}/{task.routeLength}
                </span>
              )}
              <p role="status">{task.message}</p>
            </div>
            <button
              className="stop-button"
              disabled={!activeTask || task.status === 'cancelling'}
              onClick={() => void run(() => window.desktop.cancelNavigation())}
            >
              <Square size={14} />
              取消导航并停车
            </button>
            {!!task.routeLength && activeTask && (
              <button
                className="secondary-button"
                disabled={busy || task.status === 'preparing' || task.status === 'pausing'}
                onClick={() =>
                  void run(() =>
                    task.status === 'paused'
                      ? window.desktop.resumeNavigationRoute()
                      : window.desktop.pauseNavigationRoute(),
                  )
                }
              >
                {task.status === 'paused'
                  ? '继续巡航'
                  : task.status === 'pausing'
                    ? '正在暂停…'
                    : '暂停巡航'}
              </button>
            )}
          </div>
        )}
        {!dockCollapsed && (
          <div className="task-dock-content">
            {dock === 'history' ? (
              <>
                {reportMessage && (
                  <p role="status" className="inline-message">
                    {reportMessage}
                  </p>
                )}
                {reportError && (
                  <p role="alert" className="inline-message warning">
                    {reportError}
                  </p>
                )}
                {nav.historyError && (
                  <p role="alert" className="inline-message warning">
                    {nav.historyError}
                  </p>
                )}
                <table className="desktop-table">
                  <thead>
                    <tr>
                      <th>开始时间</th>
                      <th>目标 / 位置</th>
                      <th>结果</th>
                      <th>说明</th>
                      <th>操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.map((t) => (
                      <tr
                        key={t.id}
                        className={photoTask?.id === t.id ? 'inspection-task-selected' : ''}
                      >
                        <td className="tabular-nums whitespace-nowrap">
                          {new Date(t.startedAt).toLocaleString('zh-CN', {
                            month: '2-digit',
                            day: '2-digit',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </td>
                        <td>{t.name}</td>
                        <td
                          className={
                            t.status === 'succeeded'
                              ? 'text-emerald-700'
                              : ['failed', 'timed_out', 'interrupted'].includes(t.status)
                                ? 'text-red-700'
                                : ''
                          }
                        >
                          {t.routeLength && t.status === 'succeeded'
                            ? t.stationResults?.some((r) => r.outcome === 'skipped')
                              ? '完成（有跳过）'
                              : '巡航完成'
                            : outcomes[t.status]}
                        </td>
                        <td>
                          {t.message}
                          {!!t.stationResults?.length && (
                            <details className="station-history">
                              <summary>查看 {t.stationResults.length} 条站点记录</summary>
                              <ul>
                                {t.stationResults.map((r, i) => (
                                  <li key={i}>
                                    第 {r.cycle} 轮 · {r.index}. {r.name} ·{' '}
                                    {(
                                      {
                                        succeeded: '已到达',
                                        failed: '失败',
                                        skipped: '已跳过',
                                      } as Record<string, string>
                                    )[r.outcome] ?? r.outcome}{' '}
                                    · {r.elapsed} 秒 · {r.message}
                                    {r.photo && (
                                      <button
                                        className="text-button station-photo-link"
                                        onClick={(event) => {
                                          photoTrigger.current = event.currentTarget
                                          setPhotoTask({
                                            id: t.id,
                                            name: t.name,
                                            photoId: r.photo!.id,
                                          })
                                        }}
                                      >
                                        <Camera size={13} />
                                        查看照片
                                      </button>
                                    )}
                                  </li>
                                ))}
                              </ul>
                            </details>
                          )}
                        </td>
                        <td className="inspection-task-action">
                          <button
                            className="secondary-button mr-2"
                            onClick={() => onViewRecording(t.id)}
                          >
                            查看录制
                          </button>
                          {terminalTaskStatuses.includes(t.status) && (
                            <button
                              className="secondary-button mr-2"
                              disabled={!!exportingReport}
                              onClick={() => void exportReport(t.id)}
                            >
                              {exportingReport === t.id ? '正在导出…' : '导出巡检报告'}
                            </button>
                          )}
                          {!!t.stationResults?.some((r) => r.photo) && (
                            <button
                              className="secondary-button"
                              onClick={(event) => {
                                photoTrigger.current = event.currentTarget
                                setPhotoTask({ id: t.id, name: t.name })
                              }}
                            >
                              <Camera size={14} />
                              查看照片 · {t.stationResults.filter((r) => r.photo).length} 张
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {!history.length && (
                  <p className="empty-line">暂无任务记录。下发任务后，执行结果将保存在这里。</p>
                )}
              </>
            ) : (
              <div className="event-list">
                {robot.logs.length ? (
                  robot.logs.map((entry, i) => (
                    <p key={`${entry.time}-${i}`}>
                      <time>{entry.time}</time>
                      <span>{entry.message}</span>
                    </p>
                  ))
                ) : (
                  <p className="empty-line">暂无定位与导航日志。</p>
                )}
                <p className="task-behavior-note">
                  导航中切页或切换窗口会继续执行；关闭/刷新客户端、传感器断流或定位异常会请求停止，不自动续跑。
                </p>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  )
}
