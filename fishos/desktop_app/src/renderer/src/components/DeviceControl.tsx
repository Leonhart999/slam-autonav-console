import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { ArrowDown, ArrowUp, Cable, CircleStop, RotateCcw, RotateCw, Wifi, X } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import { useTeleop, type Direction } from '../hooks/useTeleop'
import ObservationPanel from './ObservationPanel'
import LockReasonTooltip from './LockReasonTooltip'

const serviceLabels = {
  owned: '客户端已启动',
  external: '复用已有服务',
  stopped: '未接入',
  failed: '已退出',
}

export default function DeviceControl({ robot }: { robot: RobotState }) {
  const teleop = useTeleop(robot)
  const [busy, setBusy] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const [error, setError] = useState('')
  const [connectionDetails, setConnectionDetails] = useState(false)
  const connectionButton = useRef<HTMLButtonElement>(null)
  const connectionPanel = useRef<HTMLDivElement>(null)
  const connectionCard = useRef<HTMLElement>(null)
  useEffect(() => {
    if (!connectionDetails) return
    const position = () => {
      const card = connectionCard.current
      const panel = connectionPanel.current
      if (!card || !panel) return
      const top = Math.min(card.getBoundingClientRect().bottom + 8, window.innerHeight - 260)
      panel.style.top = `${top}px`
      panel.style.maxHeight = `${window.innerHeight - top - 46}px`
    }
    position()
    const observer = new ResizeObserver(position)
    if (connectionCard.current) observer.observe(connectionCard.current)
    connectionPanel.current?.querySelector<HTMLButtonElement>('button')?.focus()
    const dismiss = (event: PointerEvent) => {
      if (
        !connectionPanel.current?.contains(event.target as Node) &&
        !connectionCard.current?.contains(event.target as Node)
      )
        setConnectionDetails(false)
    }
    const escape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setConnectionDetails(false)
        connectionButton.current?.focus()
      }
    }
    document.addEventListener('pointerdown', dismiss)
    document.addEventListener('keydown', escape)
    window.addEventListener('resize', position)
    return () => {
      document.removeEventListener('pointerdown', dismiss)
      document.removeEventListener('keydown', escape)
      window.removeEventListener('resize', position)
      observer.disconnect()
    }
  }, [connectionDetails])
  const run = async (operation: () => Promise<unknown>) => {
    setBusy(true)
    setError('')
    try {
      await operation()
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }
  const config = robot.config
  const fresh = robot.bridge === 'ready' && robot.connected && robot.odom.fresh && robot.scan.fresh
  const directionButton = (
    direction: Direction,
    label: string,
    Icon: typeof ArrowUp,
    className = '',
  ) => (
    <button
      type="button"
      aria-label={label}
      title={`${label}（按住移动）`}
      disabled={!robot.armed || !robot.canArm || busy}
      onPointerDown={(event) => {
        if (event.button !== 0 || !event.isPrimary) return
        event.preventDefault()
        event.currentTarget.setPointerCapture(event.pointerId)
        teleop.hold(direction, 'pointer')
      }}
      onPointerUp={() => teleop.release('pointer')}
      onPointerCancel={() => teleop.release('pointer')}
      onLostPointerCapture={() => teleop.release('pointer')}
      onContextMenu={(event) => event.preventDefault()}
      className={`flex h-14 touch-none select-none flex-col items-center justify-center gap-1 rounded-xl border text-xs transition disabled:cursor-not-allowed disabled:opacity-35 ${teleop.active === direction ? 'border-sky-700 bg-sky-700 text-white' : 'border-slate-200 bg-white hover:border-emerald-400 hover:bg-sky-50'} ${className}`}
    >
      <Icon size={23} />
      <span>{label}</span>
    </button>
  )

  return (
    <div className="device-workspace">
      <section ref={connectionCard} className="panel device-connection">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-semibold">
              <Cable size={19} />
              设备连接
            </h2>
            <p className="mt-2 text-sm text-slate-500">
              {fresh
                ? '已收到小车的实时数据'
                : robot.connected
                  ? '正在等待小车数据，请核对板端服务器地址'
                  : '使用本机 FishBot 配置连接底盘与雷达'}
            </p>
          </div>
          <div className="flex gap-2">
            <button
              disabled={busy || robot.bridge !== 'ready' || config?.discovering}
              onClick={() => void run(() => window.desktop.discoverDeviceAddresses())}
              className="secondary-button"
            >
              {config?.discovering ? '正在发现 IP…' : '重新发现 IP'}
            </button>
            <button
              disabled={busy || robot.bridge === 'starting' || robot.connected}
              onClick={() => void run(() => window.desktop.connectRobot())}
              className="primary-button"
            >
              <Wifi size={16} />
              {busy && !robot.connected ? '连接中…' : '连接设备'}
            </button>
            <button
              disabled={busy || (!robot.connected && robot.bridge !== 'error')}
              onClick={() => {
                teleop.stop()
                void run(() => window.desktop.disconnectRobot())
              }}
              className="secondary-button"
            >
              断开连接
            </button>
          </div>
        </div>
        <button
          ref={connectionButton}
          className="device-connection-details secondary-button"
          aria-expanded={connectionDetails}
          aria-controls="device-connection-details"
          onClick={() => setConnectionDetails(!connectionDetails)}
        >
          连接详情 · IP 与服务
        </button>
        {connectionDetails &&
          createPortal(
            <div
              ref={connectionPanel}
              id="device-connection-details"
              className="spatial-connection-details panel"
              role="dialog"
              aria-label="连接详情"
            >
              <div className="spatial-panel-heading">
                <h2>IP 与服务信息</h2>
                <button
                  className="secondary-button icon-button"
                  aria-label="关闭连接详情"
                  onClick={() => {
                    setConnectionDetails(false)
                    connectionButton.current?.focus()
                  }}
                >
                  <X size={16} />
                </button>
              </div>
              <dl className="spatial-connection-addresses">
                {[
                  [
                    `小车 IP（${config?.robotIpSource === 'discovery' ? '最近发现' : config?.robotIp ? '配置记录' : '自动发现'}）`,
                    config?.robotIp || '未发现',
                  ],
                  ['电脑 IP（板端应连接）', config?.localIp || '—'],
                  [
                    `雷达 IP（${config?.lidarIpSource === 'connection' ? '当前连接' : config?.lidarIp ? '配置记录' : '自动发现'}）`,
                    config ? config.lidarIp || '未发现' : '—',
                  ],
                  [
                    `摄像头 IP（${config?.cameraIpSource === 'discovery' ? '最近发现' : config?.cameraIp ? '配置记录' : '自动发现'}）`,
                    config ? config.cameraIp || (config.discovering ? '正在发现…' : '未发现') : '—',
                  ],
                  ['Agent 端口', config ? `${config.agentPort} / UDP` : '—'],
                  ['ROS Domain', config?.domainId ?? '—'],
                ].map(([label, value]) => (
                  <div key={label}>
                    <dt className="text-xs text-slate-400">{label}</dt>
                    <dd className="mt-2 font-medium tabular-nums">{value}</dd>
                  </div>
                ))}
              </dl>
              <div className="mt-5 flex flex-wrap gap-x-6 gap-y-2 border-t border-slate-100 pt-4 text-xs text-slate-500">
                <span>底盘 Agent：{serviceLabels[robot.services.agent]}</span>
                <span>雷达驱动：{serviceLabels[robot.services.lidar]}</span>
                <span>配置：{config ? `${config.workspace}/bin/config.sh` : '正在读取'}</span>
              </div>
              {config?.robotDiscoveryMessage && (
                <p role="status" className="mt-3 text-xs text-slate-500">
                  {config.robotDiscoveryMessage}
                </p>
              )}
            </div>,
            document.body,
          )}
        {config?.discoveryMessage && (
          <p role="status" className="mt-3 text-xs text-slate-500">
            {config.discoveryMessage}
          </p>
        )}
      </section>

      {error && (
        <div
          role="alert"
          className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800"
        >
          {error}
        </div>
      )}
      <div className="panel device-sensors" aria-label="传感器状态">
        <div className="device-sensor-readings">
          <span>
            <i className={`status-dot ${robot.odom.fresh ? 'is-online' : ''}`} />
            里程计 <b>{robot.odom.fresh ? `${robot.odom.hz.toFixed(1)} Hz` : '无有效数据'}</b>
          </span>
          <span>
            <i className={`status-dot ${robot.scan.fresh ? 'is-online' : ''}`} />
            雷达 <b>{robot.scan.fresh ? `${robot.scan.hz.toFixed(1)} Hz` : '无有效数据'}</b>
          </span>
          <span>
            最近雷达回波 <b>{robot.scan.fresh ? (robot.nearest?.toFixed(2) ?? '—') : '—'} m</b>
          </span>
          {robot.scanFilter?.enabled && (
            <span
              className="text-slate-500"
              title={`仅过滤摄像头所在的固定角度及距离范围；本帧过滤 ${robot.scanFilter.ignoredPoints} 点，原始最近回波 ${robot.scanFilter.rawNearest?.toFixed(2) ?? '—'} m。`}
            >
              摄像头自身回波过滤已启用
            </span>
          )}
          <span className="text-slate-500">
            小于 {robot.limits.clearance.toFixed(2)} m 锁定遥控
          </span>
        </div>
        <div className="device-sensor-restriction">
          {robot.blockReason && <LockReasonTooltip reason={robot.blockReason} />}
        </div>
      </div>

      <div className={`device-operation ${expanded ? 'is-expanded' : ''}`}>
        <ObservationPanel
          robot={robot}
          stop={teleop.stop}
          expanded={expanded}
          toggle={() => {
            teleop.stop()
            setExpanded(!expanded)
          }}
        />
        <section className="panel device-controls" aria-label="遥控台">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold">按住移动 · 松开停车</h2>
            <span
              className={`rounded-full px-3 py-1 text-xs ${robot.armed ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500'}`}
            >
              {robot.armed ? '遥控已启用' : '遥控已锁定'}
            </span>
          </div>
          <div className="device-control-grid">
            <div className="device-pad grid grid-cols-3 gap-1">
              {directionButton('forward', '前进', ArrowUp, 'col-start-2')}
              <div className="col-start-1">
                {directionButton('left', '左转', RotateCcw, 'w-full')}
              </div>
              <button
                onClick={teleop.stop}
                aria-label="停止 / 空格"
                title="停止并锁定遥控（空格 / Esc）"
                className="flex h-14 flex-col items-center justify-center gap-1 rounded-xl border border-red-200 bg-red-50 text-xs font-medium text-red-700 hover:bg-red-100"
              >
                <CircleStop size={25} />
                停止
              </button>
              {directionButton('right', '右转', RotateCw)}
              {directionButton('backward', '后退', ArrowDown, 'col-start-2')}
            </div>
            <div className="device-arm">
              <button
                disabled={!robot.canArm || robot.armed || busy}
                onClick={() => void run(teleop.arm)}
                className="primary-button w-full justify-center"
              >
                {robot.armed ? '已启用，请按住方向按钮' : '启用遥控'}
              </button>
              <label className="mt-3 flex items-center gap-2 text-xs text-slate-600">
                <input
                  type="checkbox"
                  checked={teleop.keyboard}
                  onChange={(event) => teleop.setKeyboard(event.target.checked)}
                  className="h-4 w-4 accent-emerald-600"
                />
                启用键盘控制（WASD / 方向键）
              </label>
              <p className="mt-2 text-xs leading-5 text-slate-500">
                空格或 Esc 停止并锁定。切换页面、窗口失焦或连接异常后，需要重新启用遥控。
              </p>
            </div>
            <div className="device-speeds">
              <h3 className="text-xs font-semibold">速度与实时反馈</h3>
              <label className="mt-3 block text-xs">
                <span className="flex justify-between">
                  <span>前进 / 后退速度</span>
                  <span className="tabular-nums">{teleop.linear.toFixed(2)} m/s</span>
                </span>
                <input
                  aria-label="线速度"
                  type="range"
                  min="0.02"
                  max={robot.limits.linear}
                  step="0.01"
                  value={teleop.linear}
                  disabled={teleop.active !== null}
                  onChange={(event) => teleop.setLinear(Number(event.target.value))}
                  className="mt-2 w-full accent-emerald-600"
                />
              </label>
              <label className="mt-3 block text-xs">
                <span className="flex justify-between">
                  <span>原地转向速度</span>
                  <span className="tabular-nums">{teleop.angular.toFixed(2)} rad/s</span>
                </span>
                <input
                  aria-label="角速度"
                  type="range"
                  min="0.1"
                  max={robot.limits.angular}
                  step="0.05"
                  value={teleop.angular}
                  disabled={teleop.active !== null}
                  onChange={(event) => teleop.setAngular(Number(event.target.value))}
                  className="mt-2 w-full accent-emerald-600"
                />
              </label>
            </div>
            <div className="device-feedback">
              <dl className="grid grid-cols-2 gap-3 text-xs">
                {[
                  ['实测线速度', robot.pose ? `${robot.pose.linear.toFixed(3)} m/s` : '—'],
                  ['实测角速度', robot.pose ? `${robot.pose.angular.toFixed(3)} rad/s` : '—'],
                  [
                    '里程计 X / Y',
                    robot.pose ? `${robot.pose.x.toFixed(2)} / ${robot.pose.y.toFixed(2)} m` : '—',
                  ],
                  [
                    '里程计朝向',
                    robot.pose ? `${((robot.pose.yaw * 180) / Math.PI).toFixed(1)}°` : '—',
                  ],
                ].map(([label, value]) => (
                  <div key={label}>
                    <dt className="text-xs text-slate-400">{label}</dt>
                    <dd className="mt-2 tabular-nums">{value}</dd>
                  </div>
                ))}
              </dl>
              <p className="device-feedback-note">当前读数来自底盘里程计；近点锁定不能代替避障。</p>
              {!robot.armed && robot.stopReason && (
                <p className="mt-3 text-xs text-slate-500">{robot.stopReason}</p>
              )}
            </div>
          </div>
        </section>
      </div>
      <details className="panel device-logs">
        <summary className="cursor-pointer text-sm font-medium">连接日志与排查</summary>
        <p className="mt-2 text-xs leading-5 text-slate-500">
          雷达近点限制不能代替避障；网络失效时，软件停车仍依赖底盘的超时停车机制。里程计不等于地图定位。
        </p>
        <p className="mt-2 text-xs leading-5 text-slate-500">
          若一直等待数据：确认小车与电脑处于同一网络，板端 udpserver_ip 为上方电脑 IP，底盘端口为{' '}
          {config?.agentPort ?? 8888}，雷达 TCP 端口为
          8889。更换地址后可能需要重启小车。客户端不会修改板端设置。
        </p>
        <div className="mt-3 max-h-60 overflow-auto rounded-lg bg-slate-950 p-4 font-mono text-xs leading-6 text-slate-300">
          {robot.logs.length ? (
            robot.logs.map((entry, index) => (
              <p key={`${index}-${entry.time}`} className="break-all">
                <span className="text-slate-500">{entry.time}</span> {entry.message}
              </p>
            ))
          ) : (
            <p>暂无日志</p>
          )}
        </div>
      </details>
    </div>
  )
}
