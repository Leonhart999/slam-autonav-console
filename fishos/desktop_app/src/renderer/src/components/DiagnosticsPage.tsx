import BagPage from './BagPage'
import { useEffect, useState } from 'react'
import { Activity, Battery, CircleAlert, Radio, RotateCcw, Wifi, Workflow } from 'lucide-react'
import EnvironmentPage from './EnvironmentPage'
import CalibrationPage from './CalibrationPage'
import type { FaultIncident, RobotState, SensorState } from '../../../shared/robot'

type Destination = 'control' | 'tasks'

function sensorStatus(sensor: SensorState, connected: boolean) {
  if (!connected) return { status: '未连接', tone: 'muted' }
  if (!sensor.valid) return { status: '数据无效', tone: 'error' }
  if (!sensor.fresh) return { status: '数据过期', tone: 'warning' }
  return { status: '数据正常', tone: 'online' }
}

function serviceStatus(status: RobotState['services']['agent'] | undefined, connected: boolean) {
  if (!connected) return { status: '未连接', tone: 'muted' }
  if (status === 'failed') return { status: '启动失败', tone: 'error' }
  if (status === 'owned') return { status: '客户端已启动', tone: 'online' }
  if (status === 'external') return { status: '复用现有服务', tone: 'online' }
  return { status: '未启动', tone: 'warning' }
}

function readableRunStatus(status: string | null | undefined) {
  if (!status) return '未知状态'
  const labels: Record<string, string> = {
    idle: '空闲',
    preparing: '准备中',
    ready: '已就绪',
    starting: '启动中',
    navigating: '导航中',
    running: '执行中',
    paused: '已暂停',
    succeeded: '已完成',
    completed: '已完成',
    complete: '已完成',
    failed: '失败',
    timed_out: '超时',
    interrupted: '已中断',
    canceled: '已取消',
    cancelled: '已取消',
    stopped: '已停止',
    stopping: '停止中',
    error: '异常',
    recovering: '恢复中',
    waiting: '等待中',
    aligning: '调整朝向',
    localizing: '定位中',
  }
  return labels[status] ?? '其他状态'
}

function formatAge(age: number | null | undefined) {
  if (age === null || age === undefined) return '—'
  return age < 1000 ? `${age} ms` : `${(age / 1000).toFixed(1)} s`
}

function formatTime(timestamp: number) {
  return new Date(timestamp).toLocaleString('zh-CN', { hour12: false })
}

function position(pose: FaultIncident['snapshot']['pose']) {
  return pose ? `${pose.x.toFixed(2)}, ${pose.y.toFixed(2)} m` : '位置不可用'
}

function DeviceDiagnostics({
  robot,
  onNavigate,
}: {
  robot: RobotState
  onNavigate: (destination: Destination) => void
}) {
  const [exporting, setExporting] = useState(false)
  const [exportMessage, setExportMessage] = useState('')
  const [exportError, setExportError] = useState('')
  async function exportDiagnostics() {
    setExporting(true)
    setExportMessage('')
    setExportError('')
    try {
      const result = await window.desktop.exportDiagnosticBundle()
      if (result)
        setExportMessage(
          `诊断包已保存：${result.path}${result.warnings.length ? ' · ' + result.warnings.join('；') : ''}`,
        )
    } catch (reason) {
      setExportError(reason instanceof Error ? reason.message : '诊断包导出失败')
    } finally {
      setExporting(false)
    }
  }
  const incidents = robot.incidents ?? []
  const [selectedId, setSelectedId] = useState('')
  const [frameIndex, setFrameIndex] = useState(0)
  const [detail, setDetail] = useState<{
    id: string
    incident: FaultIncident | null
    error: string
  }>({ id: '', incident: null, error: '' })
  const summary = incidents.find((item) => item.id === selectedId) ?? incidents[0]
  const activeId = summary?.id ?? ''
  // Derive selection and loading state rather than resetting state in effects.
  // A response from a previously selected incident never appears as current.
  const incident = detail.id === activeId ? detail.incident : null
  const incidentLoadError = detail.id === activeId ? detail.error : ''
  useEffect(() => {
    if (!activeId) return
    let active = true
    void window.desktop
      .getFaultIncident(activeId)
      .then((value) => {
        if (active) {
          setDetail({ id: activeId, incident: value, error: '' })
          setFrameIndex(Math.max(0, value.timeline.length - 1))
        }
      })
      .catch((error: unknown) => {
        if (active)
          setDetail({
            id: activeId,
            incident: null,
            error: error instanceof Error ? error.message : String(error),
          })
      })
    return () => {
      active = false
    }
  }, [activeId])
  const connected = robot.bridge === 'ready' && robot.connected
  const odomStatus = sensorStatus(robot.odom, connected)
  const scanStatus = sensorStatus(robot.scan, connected)
  const agent = serviceStatus(robot.services?.agent, connected)
  const lidar = serviceStatus(robot.services?.lidar, connected)
  const battery = robot.battery
  const batteryLabel = !connected
    ? '未连接'
    : battery?.status === 'live'
      ? battery.voltage === null
        ? '数据无效'
        : `${battery.voltage.toFixed(2)} V${battery.percentage === null ? ' · 百分比未知' : ` · 约 ${Math.round(battery.percentage * 100)}%`}`
      : battery?.status === 'stale'
        ? '数据过期'
        : battery?.status === 'ambiguous'
          ? '来源不唯一'
          : '等待上报'
  const batteryTone = !connected ? 'muted' : battery?.status === 'live' ? 'online' : 'warning'
  const frame = incident?.timeline[Math.min(frameIndex, Math.max(incident.timeline.length - 1, 0))]
  const batteryHistory = battery?.history ?? []
  const voltageValues = batteryHistory.map((sample) => sample.voltage).filter(Number.isFinite)
  const voltageMin = voltageValues.length ? Math.min(...voltageValues) : 0
  const voltageMax = voltageValues.length ? Math.max(...voltageValues) : 1
  const voltageSpan = Math.max(0.05, voltageMax - voltageMin)
  const voltagePolyline = batteryHistory
    .map((sample, index) => {
      const x = batteryHistory.length < 2 ? 50 : 4 + (index / (batteryHistory.length - 1)) * 92
      const y = 56 - ((sample.voltage - voltageMin) / voltageSpan) * 48
      return `${x},${y}`
    })
    .join(' ')

  const cards = [
    {
      title: '底盘通信',
      icon: Wifi,
      status: connected ? '已连接' : robot.bridge === 'error' ? '本机服务异常' : '未连接',
      tone: connected ? 'online' : robot.bridge === 'error' ? 'error' : 'muted',
      detail: `小车 ${robot.config?.robotIp || '未发现'} · Agent ${robot.config?.agentPort ?? '—'} / UDP`,
    },
    {
      title: 'micro-ROS Agent',
      icon: Radio,
      ...agent,
      detail: robot.services?.agent === 'owned' ? '由当前客户端启动' : '复用外部进程或等待连接',
    },
    {
      title: '雷达服务',
      icon: Activity,
      ...lidar,
      detail: `雷达 ${robot.config?.lidarIp || '未发现'} · 话题 /scan ${robot.scan.fresh ? `${robot.scan.hz.toFixed(1)} Hz` : '无有效数据'}`,
    },
    {
      title: '底盘里程计',
      icon: Workflow,
      ...odomStatus,
      detail: `${robot.odom.fresh ? `${robot.odom.hz.toFixed(1)} Hz` : '—'} · 最近更新 ${formatAge(robot.odom.ageMs)}`,
    },
    {
      title: '激光扫描',
      icon: Activity,
      ...scanStatus,
      detail: `${robot.scan.fresh ? `${robot.scan.hz.toFixed(1)} Hz` : '—'} · 最近更新 ${formatAge(robot.scan.ageMs)} · 最近回波 ${robot.nearest === null ? '—' : `${robot.nearest.toFixed(2)} m`}`,
    },
    {
      title: '电池遥测',
      icon: Battery,
      status: batteryLabel,
      tone: batteryTone,
      detail: `数据年龄 ${formatAge(battery?.ageMs)} · 以底盘上报值为准`,
    },
    {
      title: '定位与导航',
      icon: RotateCcw,
      status: robot.navigation?.confirmed
        ? '定位已确认'
        : robot.navigation?.status === 'error'
          ? '导航环境异常'
          : '尚未确认定位',
      tone: robot.navigation?.confirmed
        ? 'online'
        : robot.navigation?.status === 'error'
          ? 'error'
          : 'warning',
      detail: robot.navigation?.task
        ? `${robot.navigation.task.name} · ${robot.navigation.task.message}`
        : robot.navigation?.blockReason || '当前没有导航任务',
    },
    {
      title: '摄像头地址',
      icon: CircleAlert,
      status:
        robot.config?.cameraIpSource === 'discovery'
          ? '地址已发现'
          : robot.config?.cameraIpSource === 'config'
            ? '使用配置地址'
            : '未发现',
      tone:
        robot.config?.cameraIpSource === 'discovery'
          ? 'online'
          : robot.config?.cameraIpSource === 'config'
            ? 'warning'
            : 'muted',
      detail: robot.config?.cameraIp
        ? `${robot.config.cameraIp} · 地址发现不代表视频流在线`
        : '设备页可重新发现摄像头 IP',
    },
  ]

  return (
    <div className="diagnostics-page">
      <section className="panel diagnostics-intro">
        <div>
          <h2>设备与运行状态</h2>
          <p className="muted-text">
            查看客户端当前观测到的连接、传感器和导航状态；历史故障快照只读保存。
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="primary-button"
            disabled={exporting}
            onClick={() => void exportDiagnostics()}
          >
            {exporting ? '正在导出…' : '导出诊断包'}
          </button>
          <button className="secondary-button" onClick={() => onNavigate('control')}>
            设备与遥控
          </button>
          <button className="secondary-button" onClick={() => onNavigate('tasks')}>
            任务中心
          </button>
        </div>
      </section>

      <p className="muted-text">诊断包包含设备 IP、本地路径和日志，分享前请检查内容。</p>
      {exportMessage && (
        <p className="inline-message info" role="status">
          {exportMessage}
        </p>
      )}
      {exportError && (
        <p className="inline-message warning" role="alert">
          {exportError}
        </p>
      )}
      {connected && robot.blockReason && (
        <section className="diagnostics-alert" role="status">
          <CircleAlert size={17} />
          <div>
            <strong>当前状态需要处理</strong>
            <span>{robot.blockReason}</span>
          </div>
        </section>
      )}

      <section className="diagnostics-grid" aria-label="设备状态卡片">
        {cards.map(({ title, icon: Icon, status, tone, detail }) => (
          <article className="panel diagnostic-card" key={title}>
            <div className="diagnostic-card-heading">
              <span>
                <Icon size={17} />
                {title}
              </span>
              <i className={`diagnostic-dot ${tone}`} aria-hidden="true" />
            </div>
            <strong className={`diagnostic-value ${tone}`}>{status}</strong>
            <p>{detail}</p>
          </article>
        ))}
      </section>

      <section className="panel battery-history-panel" aria-label="电池趋势">
        <div className="panel-heading">
          <h2>电池趋势</h2>
          <span>{battery?.topic ? `来源 ${battery.topic}` : '等待底盘电池遥测'}</span>
        </div>
        {batteryHistory.length >= 2 ? (
          <>
            <svg
              className="battery-history-chart"
              viewBox="0 0 100 64"
              role="img"
              aria-label="近期电池电压趋势图"
            >
              <path d="M4 8H98 M4 32H98 M4 56H98" className="battery-chart-grid" />
              <polyline points={voltagePolyline} className="battery-chart-line" />
            </svg>
            <div className="battery-history-caption">
              <strong>
                {voltageMin.toFixed(2)}–{voltageMax.toFixed(2)} V
              </strong>
              <span>
                最近 {Math.round((batteryHistory.at(-1)!.time - batteryHistory[0].time) / 1000)} 秒
                · 实际上报采样
              </span>
              {batteryHistory.some((sample) => sample.percentage !== null) && (
                <span>电量百分比来自固件上报</span>
              )}
            </div>
          </>
        ) : (
          <p className="battery-history-empty">
            {connected
              ? '收到至少两次有效电池电压后显示趋势；此处不通过电压推算电量。'
              : '连接设备后显示底盘实际上报的电池趋势。'}
          </p>
        )}
      </section>

      <section className="panel incident-panel">
        <div className="panel-heading">
          <h2>导航故障快照</h2>
          <span>最多保留 30 条 · 本机存储</span>
        </div>
        {robot.incidentError && (
          <p className="inline-message error" role="alert">
            {robot.incidentError}
          </p>
        )}
        {!incidents.length ? (
          <div className="incident-empty">
            <CircleAlert size={22} />
            <strong>暂无导航失败记录</strong>
            <p>
              导航任务失败、超时或客户端异常退出时，会保存位置、雷达、传感器、电压和近期状态样本。
            </p>
          </div>
        ) : (
          <div className="incident-layout">
            <div className="incident-list" role="listbox" aria-label="故障记录">
              {incidents.map((item) => (
                <button
                  key={item.id}
                  role="option"
                  aria-selected={summary?.id === item.id}
                  className={`incident-item ${summary?.id === item.id ? 'selected' : ''}`}
                  onClick={() => setSelectedId(item.id)}
                >
                  <span>
                    <b>{item.task.name || '导航任务'}</b>
                    <time>{formatTime(item.time)}</time>
                  </span>
                  <strong>
                    {item.task.status === 'timed_out'
                      ? '超时'
                      : item.task.status === 'interrupted'
                        ? '中断'
                        : '失败'}
                  </strong>
                  <small>{item.task.message}</small>
                </button>
              ))}
            </div>
            {incidentLoadError && (
              <p className="inline-message error" role="alert">
                {incidentLoadError}
              </p>
            )}
            {!incident && !incidentLoadError && <p className="empty-line">正在载入故障现场…</p>}
            {incident && (
              <div className="incident-detail">
                <div className="incident-detail-heading">
                  <div>
                    <h3>{incident.task.name || '导航任务'}</h3>
                    <p>{incident.task.message}</p>
                  </div>
                  <span>{formatTime(incident.time)}</span>
                </div>
                <div className="incident-metrics">
                  <span>
                    位置 <b>{position(incident.snapshot.pose)}</b>
                  </span>
                  <span>
                    最近回波{' '}
                    <b>
                      {incident.snapshot.nearest === null
                        ? '—'
                        : `${incident.snapshot.nearest.toFixed(2)} m`}
                    </b>
                  </span>
                  <span>
                    里程计{' '}
                    <b>
                      {incident.snapshot.odom.fresh
                        ? `${incident.snapshot.odom.hz.toFixed(1)} Hz`
                        : '无有效数据'}
                    </b>
                  </span>
                  <span>
                    雷达{' '}
                    <b>
                      {incident.snapshot.scan.fresh
                        ? `${incident.snapshot.scan.hz.toFixed(1)} Hz`
                        : '无有效数据'}
                    </b>
                  </span>
                  <span>
                    电池{' '}
                    <b>
                      {incident.snapshot.battery?.voltage === null ||
                      !incident.snapshot.battery?.voltage
                        ? '—'
                        : `${incident.snapshot.battery.voltage.toFixed(2)} V`}
                    </b>
                  </span>
                  <span>
                    路径点 <b>{incident.snapshot.path.length}</b>
                  </span>
                  <span>
                    扫描点 <b>{incident.snapshot.scanPoints.length}</b>
                  </span>
                  <span>
                    恢复次数 <b>{incident.task.recoveries}</b>
                  </span>
                </div>
                <div className="incident-replay">
                  <div className="panel-heading">
                    <h3>故障前状态回看</h3>
                    <span>{incident.timeline.length} 个采样点 · 约 1 秒/点</span>
                  </div>
                  {incident.timeline.length ? (
                    <>
                      <label className="incident-scrubber">
                        采样时刻
                        <input
                          aria-label="选择故障前采样时刻"
                          type="range"
                          min={0}
                          max={incident.timeline.length - 1}
                          value={Math.min(frameIndex, incident.timeline.length - 1)}
                          onChange={(event) => setFrameIndex(Number(event.target.value))}
                        />
                      </label>
                      {frame && (
                        <div className="incident-frame" aria-live="polite">
                          <strong>{formatTime(frame.time)}</strong>
                          <span>位置 {position(frame.pose)}</span>
                          <span>
                            速度 {frame.linear.toFixed(3)} m/s · {frame.angular.toFixed(3)} rad/s
                          </span>
                          <span>
                            最近回波{' '}
                            {frame.nearest === null ? '—' : `${frame.nearest.toFixed(2)} m`}
                          </span>
                          <span>
                            电压{' '}
                            {frame.batteryVoltage === null
                              ? '—'
                              : `${frame.batteryVoltage.toFixed(2)} V`}
                          </span>
                          <span>
                            传感器 {frame.odom.fresh ? '里程计正常' : '里程计中断'} ·{' '}
                            {frame.scan.fresh ? '雷达正常' : '雷达中断'}
                          </span>
                          <span>
                            任务{' '}
                            <b title={`原始状态：${frame.taskStatus || frame.navigationStatus}`}>
                              {readableRunStatus(frame.taskStatus || frame.navigationStatus)}
                            </b>{' '}
                            · 恢复 {frame.recoveries} 次
                          </span>
                        </div>
                      )}
                    </>
                  ) : (
                    <p className="empty-line">该记录没有故障前样本，现场快照仍可查看。</p>
                  )}
                </div>
                <details className="incident-evidence">
                  <summary>现场证据与运行日志</summary>
                  <p>
                    地图：{incident.task.mapPath || '—'} · 路径记录 {incident.snapshot.path.length}{' '}
                    点 · 激光记录 {incident.snapshot.scanPoints.length} 点（已抽样）
                  </p>
                  {incident.snapshot.logs.length ? (
                    incident.snapshot.logs.map((entry, index) => (
                      <p key={`${entry.time}-${index}`}>
                        <time>{entry.time}</time> {entry.message}
                      </p>
                    ))
                  ) : (
                    <p>故障发生时没有可用的运行日志。</p>
                  )}
                </details>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  )
}

export type DiagnosticSection = 'device' | 'environment' | 'calibration' | 'bags'
const diagnosticTabs = [
  ['device', '设备诊断'],
  ['environment', '运行环境'],
  ['calibration', '底盘标定'],
  ['bags', '录制与回放'],
] as const

export default function DiagnosticsPage({
  robot,
  onNavigate,
  section,
  bagTaskId,
  onSectionChange,
}: {
  robot: RobotState
  onNavigate: (destination: Destination) => void
  bagTaskId?: string
  section: DiagnosticSection
  onSectionChange: (section: DiagnosticSection) => void
}) {
  return (
    <div className="diagnostics-workspace">
      <div className="diagnostics-tabs" role="tablist" aria-label="运行诊断分类">
        {diagnosticTabs.map(([id, label]) => (
          <button
            key={id}
            id={`diagnostics-tab-${id}`}
            role="tab"
            aria-selected={section === id}
            aria-controls={`diagnostics-panel-${id}`}
            tabIndex={section === id ? 0 : -1}
            onClick={() => onSectionChange(id)}
            onKeyDown={(event) => {
              if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
                event.preventDefault()
                const index = diagnosticTabs.findIndex(([id]) => id === section)
                const next =
                  diagnosticTabs[
                    event.key === 'Home'
                      ? 0
                      : event.key === 'End'
                        ? diagnosticTabs.length - 1
                        : (index + (event.key === 'ArrowRight' ? 1 : -1) + diagnosticTabs.length) %
                          diagnosticTabs.length
                  ][0]
                onSectionChange(next)
                document.getElementById(`diagnostics-tab-${next}`)?.focus()
              }
            }}
          >
            {label}
          </button>
        ))}
      </div>
      <div
        id={`diagnostics-panel-${section}`}
        role="tabpanel"
        aria-labelledby={`diagnostics-tab-${section}`}
      >
        {section === 'bags' ? (
          <BagPage taskId={bagTaskId} />
        ) : section === 'calibration' ? (
          <CalibrationPage robot={robot} />
        ) : section === 'environment' ? (
          <EnvironmentPage robot={robot} />
        ) : (
          <DeviceDiagnostics robot={robot} onNavigate={onNavigate} />
        )}
      </div>
    </div>
  )
}
