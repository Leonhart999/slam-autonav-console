import RuntimeMonitorPage from './components/RuntimeMonitorPage'
import FleetPage from './components/fleet/FleetPage'
import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  BoxSelect,
  Gamepad2,
  LayoutDashboard,
  Map,
  Route,
  Settings2,
  CircleStop,
  Unplug,
  Radio,
  Crosshair,
  Activity,
  Monitor,
  Network,
  X,
} from 'lucide-react'
import type { AppInfo } from '../../shared/desktop-api'
import { useRobot } from './hooks/useRobot'
import DeviceControl from './components/DeviceControl'
import MappingPage from './components/MappingPage'
import RegionsPage from './components/RegionsPage'
import TasksPage from './components/TaskCenter'
import DiagnosticsPage, { type DiagnosticSection } from './components/DiagnosticsPage'
import MapBackup from './components/MapBackup'
import BatteryIndicator from './components/BatteryIndicator'
import { terminalTaskStatuses } from '../../shared/navigation'

const modules = [
  {
    id: 'fleet',
    label: '车队与编排',
    icon: Network,
    description: '管理多台 FishBot，分配仓储任务并协调车辆交接。',
  },
  {
    id: 'control',
    label: '设备与遥控',
    icon: Gamepad2,
    description: '连接设备，查看传感器状态与手动控制。',
  },
  {
    id: 'mapping',
    label: 'SLAM 建图',
    icon: Map,
    description: '遥控探索环境，建立并保存场地地图。',
  },
  {
    id: 'regions',
    label: '区域管理',
    icon: BoxSelect,
    description: '编辑区域边界，设置停车位置与朝向。',
  },
  {
    id: 'tasks',
    label: '任务中心',
    icon: Route,
    description: '确认定位，下发导航目标并查看执行结果。',
  },
  {
    id: 'monitor',
    label: '运行监视',
    icon: Monitor,
    description: '只读查看 ROS 资源、关联节点与话题实时数据。',
  },
  {
    id: 'diagnostics',
    label: '运行诊断',
    icon: Activity,
    description: '查看设备健康状态与故障，检查并安装运行环境。',
  },
] as const
type Page = 'overview' | 'settings' | (typeof modules)[number]['id']
const navItems = [{ id: 'overview', label: '工作台', icon: LayoutDashboard }, ...modules] as const

function Clock() {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])
  return <time dateTime={now.toISOString()}>{now.toLocaleString('sv-SE')}</time>
}

export default function App() {
  const robot = useRobot()
  const navigationActive =
    !!robot.navigation?.task && !terminalTaskStatuses.includes(robot.navigation.task.status)
  const deviceLabel =
    robot.bridge === 'starting'
      ? '设备服务启动中'
      : robot.bridge === 'error'
        ? '设备服务异常'
        : robot.connected && robot.odom.fresh && robot.scan.fresh
          ? '设备数据在线'
          : robot.connected
            ? '等待设备数据'
            : '设备未连接'
  const online = robot.connected && robot.odom.fresh && robot.scan.fresh
  const nextStep: { page: Page; label: string; description: string } = !robot.connected
    ? { page: 'control', label: '连接设备', description: '连接底盘与雷达，开始当前工作会话。' }
    : navigationActive
      ? { page: 'tasks', label: '查看当前任务', description: '查看任务进度、站点与环境观察。' }
      : robot.mapping.status === 'running'
        ? {
            page: 'mapping',
            label: robot.mapping.unsaved ? '查看并保存地图' : '继续建图',
            description: '继续探索场地，完成后保存当前地图。',
          }
        : !online
          ? {
              page: 'control',
              label: '查看设备状态',
              description: '等待有效传感器数据后继续工作。',
            }
          : robot.navigation?.mapPath
            ? {
                page: 'tasks',
                label: robot.navigation.confirmed ? '创建导航任务' : '去确认定位',
                description: robot.navigation.confirmed
                  ? '选择目标或巡航路线，创建本次导航任务。'
                  : '确认机器人在地图中的位置，再选择导航目标。',
              }
            : robot.mapping.lastSaved
              ? {
                  page: 'regions',
                  label: '编辑地图区域',
                  description: '为已保存的地图划分区域与停车点。',
                }
              : {
                  page: 'mapping',
                  label: '开始建图',
                  description: '探索场地并保存地图，或在任务中心选择已有地图。',
                }
  const [page, setPage] = useState<Page>('overview')
  const [bagTaskId, setBagTaskId] = useState<string | undefined>()
  const [diagnosticsSection, setDiagnosticsSection] = useState<DiagnosticSection>('device')
  const offlineReplay = page === 'diagnostics' && diagnosticsSection === 'bags'
  const navigationTouched = useRef(false)
  const [stopFeedback, setStopFeedback] = useState<{
    kind: 'pending' | 'success' | 'error'
    message: string
  } | null>(null)
  const stopAttempt = useRef(0)
  useEffect(() => {
    if (stopFeedback?.kind !== 'success') return
    const timer = setTimeout(() => setStopFeedback(null), 6000)
    return () => clearTimeout(timer)
  }, [stopFeedback])
  const stopControl = async () => {
    const attempt = ++stopAttempt.current
    const action = navigationActive ? '取消导航' : '停止遥控'
    setStopFeedback({ kind: 'pending', message: `正在请求${action}…` })
    try {
      if (navigationActive) await window.desktop.cancelNavigation()
      else await window.desktop.stopRobot()
      if (attempt !== stopAttempt.current) return
      setStopFeedback({
        kind: 'success',
        message: navigationActive
          ? '后台已接收取消导航请求，请查看任务状态。'
          : `后台已确认遥控锁定。${robot.mapping.status === 'running' ? 'SLAM 建图仍在继续。' : '再次移动需重新启用遥控。'}`,
      })
    } catch (error) {
      if (attempt !== stopAttempt.current) return
      setStopFeedback({
        kind: 'error',
        message: `${action}未确认：${error instanceof Error ? error.message : String(error)}。请检查小车状态。`,
      })
    }
  }
  const [regionsDirty, setRegionsDirty] = useState(false)
  const [pendingPage, setPendingPage] = useState<Page | null>(null)
  const navigate = (next: Page) => {
    navigationTouched.current = true
    if (next === page) return
    if (regionsDirty) setPendingPage(next)
    else setPage(next)
  }
  const [appInfo, setAppInfo] = useState<AppInfo | null>(null)
  const [bridgeError, setBridgeError] = useState(false)
  useEffect(() => {
    let active = true
    // The environment checker works even when ROS and the device backend are absent.
    if (window.desktop.checkEnvironment) {
      void window.desktop
        .checkEnvironment()
        .then((report) => {
          if (
            active &&
            !navigationTouched.current &&
            report.supported &&
            report.items.some((item) => item.status === 'missing')
          ) {
            setDiagnosticsSection('environment')
            setPage('diagnostics')
          }
        })
        .catch(() => {
          /* The environment page exposes detailed errors on demand. */
        })
    }
    return () => {
      active = false
    }
  }, [])
  const title = navItems.find((item) => item.id === page)?.label ?? '应用设置'
  useEffect(() => {
    let active = true
    window.desktop
      .getAppInfo()
      .then((info) => {
        if (active) setAppInfo(info)
      })
      .catch(() => {
        if (active) setBridgeError(true)
      })
    return () => {
      active = false
    }
  }, [])

  return (
    <div className="desktop-shell">
      <aside className="desktop-sidebar" aria-label="应用侧栏">
        <div className="desktop-brand">
          <img src="./fanmao-logo.png" alt="fanmao_bot 猫咪管理员" width={38} height={38} />
          <div>
            <p>fanmao_bot</p>
            <span>Fish OS Desktop</span>
          </div>
        </div>
        <nav aria-label="主导航" className="desktop-navigation">
          {navItems.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => navigate(id)}
              aria-current={page === id ? 'page' : undefined}
              className={`nav-item ${page === id ? 'nav-active' : ''}`}
            >
              <Icon size={19} strokeWidth={1.7} />
              {label}
            </button>
          ))}
        </nav>
        <div className="desktop-sidebar-bottom">
          <button
            onClick={() => navigate('settings')}
            aria-current={page === 'settings' ? 'page' : undefined}
            className={`nav-item ${page === 'settings' ? 'nav-active' : ''}`}
          >
            <Settings2 size={19} strokeWidth={1.7} />
            应用设置
          </button>
          <span className="sidebar-version">
            Ubuntu · {appInfo ? `v${appInfo.version}` : bridgeError ? '信息读取失败' : '加载中'}
          </span>
        </div>
      </aside>
      <header className="desktop-header">
        <h1>{title}</h1>
        <div className="flex min-w-0 items-center gap-4">
          {page === 'fleet' ? (
            <span className="muted-text">多车独立会话 · 统一任务调度</span>
          ) : offlineReplay ? (
            <span className="bag-offline">离线回放 · 历史数据</span>
          ) : (
            <BatteryIndicator robot={robot} />
          )}
          {page !== 'fleet' && (robot.connected || navigationActive) && (
            <button
              onClick={() => void stopControl()}
              aria-busy={stopFeedback?.kind === 'pending'}
              title={navigationActive ? '取消当前导航任务' : '停止并锁定遥控，不结束 SLAM 建图'}
              className="stop-button"
            >
              <CircleStop size={16} />
              {navigationActive ? '取消导航' : '停止遥控'}
            </button>
          )}
          {page !== 'fleet' && (
            <span className="connection-label">
              <span
                className={`status-dot ${online ? 'is-online' : robot.bridge === 'error' ? 'is-error' : ''}`}
              />
              {offlineReplay ? `实车：${deviceLabel}` : deviceLabel}
            </span>
          )}
        </div>
        {stopFeedback && (
          <div className={`stop-feedback ${stopFeedback.kind}`}>
            <p role={stopFeedback.kind === 'error' ? 'alert' : 'status'}>{stopFeedback.message}</p>
            <button
              aria-label="关闭停止操作提示"
              title="关闭提示"
              onClick={() => {
                stopAttempt.current++
                setStopFeedback(null)
              }}
            >
              <X size={16} />
            </button>
          </div>
        )}
      </header>
      <main
        className={`desktop-main ${page === 'tasks' ? 'desktop-main-workspace' : ''}`}
        aria-label={`${title}工作区`}
      >
        {pendingPage && (
          <div className="dialog-backdrop">
            <div
              role="alertdialog"
              aria-modal="true"
              aria-label="离开区域编辑"
              className="desktop-dialog"
              onKeyDown={(event) => {
                if (event.key === 'Escape') setPendingPage(null)
                if (event.key !== 'Tab') return
                const buttons = event.currentTarget.querySelectorAll('button')
                const first = buttons[0]
                const last = buttons[buttons.length - 1]
                if (event.shiftKey && document.activeElement === first) {
                  event.preventDefault()
                  last.focus()
                } else if (!event.shiftKey && document.activeElement === last) {
                  event.preventDefault()
                  first.focus()
                }
              }}
            >
              <h2>离开区域编辑</h2>
              <p>区域修改尚未保存，离开会丢失这些修改。</p>
              <div className="mt-4 flex justify-end gap-2">
                <button className="secondary-button" autoFocus onClick={() => setPendingPage(null)}>
                  继续编辑
                </button>
                <button
                  className="primary-button"
                  onClick={() => {
                    setRegionsDirty(false)
                    setPage(pendingPage)
                    setPendingPage(null)
                  }}
                >
                  放弃并离开
                </button>
              </div>
            </div>
          </div>
        )}
        <div
          key={page}
          className={
            page === 'tasks' || page === 'control' || page === 'monitor' || page === 'fleet'
              ? 'desktop-page-workspace'
              : 'desktop-page'
          }
        >
          {page === 'overview' ? (
            <div className="overview-workspace">
              <section className="panel overview-connection" aria-label="设备状态">
                <div className="flex items-center gap-3">
                  <Unplug size={25} className="text-slate-500" />
                  <div>
                    <h2>{deviceLabel}</h2>
                    <p className="muted-text">
                      {robot.connected
                        ? robot.blockReason || '传感器数据正常，控制操作需显式启用。'
                        : '连接底盘与雷达，开始当前工作会话。'}
                    </p>
                  </div>
                </div>
                <div className="overview-next-step">
                  <span>建议下一步</span>
                  <button className="primary-button" onClick={() => navigate(nextStep.page)}>
                    {nextStep.label}
                    <ArrowRight size={16} />
                  </button>
                  <p>{nextStep.description}</p>
                </div>
              </section>
              <div className="overview-status-grid">
                {[
                  {
                    icon: Radio,
                    label: '设备通信',
                    value: robot.connected ? '已连接' : '未连接',
                    detail: `ROS Domain ${robot.config?.domainId ?? '—'} · 本机模式`,
                  },
                  {
                    icon: Activity,
                    label: '传感器',
                    value: online ? '数据正常' : '等待有效数据',
                    detail: `里程计 ${robot.odom.fresh ? robot.odom.hz.toFixed(1) + ' Hz' : '—'} / 雷达 ${robot.scan.fresh ? robot.scan.hz.toFixed(1) + ' Hz' : '—'}`,
                  },
                  {
                    icon: Map,
                    label: '地图会话',
                    value:
                      robot.mapping.status === 'running'
                        ? '正在建图'
                        : robot.navigation?.mapPath
                          ? '已选择导航地图'
                          : '尚未启动',
                    detail: robot.mapping.unsaved
                      ? '建图快照有未保存内容'
                      : (robot.mapping.lastSaved?.name ?? '保存地图后可编辑区域与导航目标'),
                  },
                  {
                    icon: Crosshair,
                    label: '导航任务',
                    value: navigationActive ? '任务执行中' : '无进行中的任务',
                    detail: robot.navigation?.task?.message ?? '确认定位后下发导航目标',
                  },
                ].map(({ icon: Icon, label, value, detail }) => (
                  <section className="panel overview-metric" key={label}>
                    <div>
                      <Icon size={17} />
                      <span>{label}</span>
                    </div>
                    <strong>{value}</strong>
                    <p>{detail}</p>
                  </section>
                ))}
              </div>
              <section className="panel">
                <div className="panel-heading">
                  <h2>工作空间</h2>
                  <span>设备 · 地图 · 导航</span>
                </div>
                <div className="overview-modules">
                  {modules.map(({ id, label, icon: Icon, description }) => (
                    <button key={id} onClick={() => navigate(id)}>
                      <Icon size={22} />
                      <div>
                        <h3>{label}</h3>
                        <p>{description}</p>
                      </div>
                      <ArrowRight size={16} />
                    </button>
                  ))}
                </div>
              </section>
              <section className={`panel overview-events ${robot.logs.length ? '' : 'is-empty'}`}>
                <div className="panel-heading">
                  <h2>最近运行日志</h2>
                  <span>最近 {robot.logs.length} 条</span>
                </div>
                {robot.logs.length ? (
                  <div className="event-list">
                    {robot.logs.map((entry, i) => (
                      <p key={`${entry.time}-${i}`}>
                        <time>{entry.time}</time>
                        <span>{entry.message}</span>
                      </p>
                    ))}
                  </div>
                ) : (
                  <p className="empty-line">暂无运行日志。连接设备后可查看状态更新。</p>
                )}
              </section>
            </div>
          ) : page === 'fleet' ? (
            <FleetPage />
          ) : page === 'control' ? (
            <DeviceControl robot={robot} />
          ) : page === 'mapping' ? (
            <MappingPage robot={robot} />
          ) : page === 'regions' ? (
            <RegionsPage onDirtyChange={setRegionsDirty} />
          ) : page === 'tasks' ? (
            <TasksPage
              robot={robot}
              onViewRecording={(id) => {
                setBagTaskId(id)
                setDiagnosticsSection('bags')
                navigate('diagnostics')
              }}
            />
          ) : page === 'monitor' ? (
            <RuntimeMonitorPage robot={robot} />
          ) : page === 'diagnostics' ? (
            <DiagnosticsPage
              robot={robot}
              onNavigate={navigate}
              bagTaskId={bagTaskId}
              section={diagnosticsSection}
              onSectionChange={setDiagnosticsSection}
            />
          ) : (
            <div className="settings-workspace">
              <section className="panel settings-backup-panel">
                <MapBackup robot={robot} />
              </section>
              {bridgeError && (
                <p role="alert" className="inline-message error">
                  无法读取桌面应用信息，请重新启动应用。
                </p>
              )}
              <details className="panel settings-panel settings-about">
                <summary>
                  <span>关于应用</span>
                  <span>Fish OS Desktop · {appInfo ? `v${appInfo.version}` : '—'}</span>
                </summary>
                <dl>
                  {[
                    ['应用名称', appInfo?.name ?? '—'],
                    ['应用版本', appInfo?.version ?? '—'],
                    ['运行平台', appInfo?.platform ?? '—'],
                    [
                      '设备服务',
                      robot.bridge === 'ready' ? '本机 ROS 2 服务已就绪' : robot.blockReason,
                    ],
                  ].map(([label, value]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{value}</dd>
                    </div>
                  ))}
                </dl>
              </details>
            </div>
          )}
        </div>
      </main>
      <footer className="desktop-statusbar" aria-label="设备状态栏">
        {page === 'fleet' ? (
          <span>车队状态与独立车辆连接见上方总览</span>
        ) : offlineReplay ? (
          <span>离线回放 · 历史数据；界面回放不发送控制指令</span>
        ) : (
          <>
            <span>
              <span className={`status-dot ${robot.connected ? 'is-online' : ''}`} />
              {robot.connected ? '设备已连接' : '设备未连接'}
            </span>
            <span>
              <span className={`status-dot ${robot.odom.fresh ? 'is-online' : ''}`} />
              里程计 {robot.odom.fresh ? `${robot.odom.hz.toFixed(0)} Hz` : '无有效数据'}
            </span>
            <span>
              <span className={`status-dot ${robot.scan.fresh ? 'is-online' : ''}`} />
              雷达 {robot.scan.fresh ? `${robot.scan.hz.toFixed(0)} Hz` : '无有效数据'}
            </span>
            <span>
              <span className={`status-dot ${robot.navigation?.confirmed ? 'is-online' : ''}`} />
              {robot.navigation?.confirmed ? '定位已确认' : '定位未确认'}
            </span>
          </>
        )}
        <span className="control-state">
          {page === 'fleet'
            ? '原单车会话独立管理'
            : navigationActive
              ? '导航任务执行中'
              : robot.armed
                ? '手动遥控已启用'
                : '本客户端未启用运动'}
        </span>
        <span className="statusbar-clock">
          <Clock />
        </span>
      </footer>
    </div>
  )
}
