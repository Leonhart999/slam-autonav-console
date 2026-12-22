import { useCallback, useEffect, useRef, useState } from 'react'
import {
  ArrowUp,
  ArrowDown,
  Check,
  CircleStop,
  RotateCcw,
  RotateCw,
  ChevronRight,
  CarFront,
  Info,
  TriangleAlert,
} from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import {
  appendSample,
  calibrationBlock,
  calibrationHistoryKey,
  calibrationLabels,
  createSample,
  parseCalibrationHistory,
  recommendation,
  stationary,
  type CalibrationKind,
  type CalibrationSample,
  type ChassisGeometry,
} from '../../../shared/calibration'
import { useTeleop, type Direction } from '../hooks/useTeleop'
import ChassisParameters from './ChassisParameters'

function loadHistory() {
  try {
    return {
      records: parseCalibrationHistory(localStorage.getItem(calibrationHistoryKey)),
      error: '',
    }
  } catch {
    return {
      records: [] as CalibrationSample[],
      error: '标定记录无法读取，原数据已保留；请修复本机记录后再标定。',
    }
  }
}
function CalibrationPlot({ sample }: { sample: CalibrationSample | null }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const marker = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    const el = canvas.current
    if (!el) return
    const draw = () => {
      const bounds = el.getBoundingClientRect(),
        ratio = window.devicePixelRatio || 1
      el.width = bounds.width * ratio
      el.height = bounds.height * ratio
      const ctx = el.getContext('2d')
      if (!ctx) return
      ctx.scale(ratio, ratio)
      const width = bounds.width,
        height = bounds.height
      const points = sample?.points ?? [{ x: 0, y: 0 }]
      // Display forward along the vertical axis, left along the horizontal axis.
      const extent = Math.max(
        1.2,
        ...points.map((p) => Math.max(Math.abs(p.x), Math.abs(p.y)) * 1.2),
      )
      const minForward = Math.min(-0.1, ...points.map((point) => point.x * 1.2))
      const maxForward = Math.max(1.2, ...points.map((point) => point.x * 1.2))
      const scale = Math.min((width - 84) / (extent * 2), (height - 80) / (maxForward - minForward))
      const originX = width / 2,
        originY = 22 + maxForward * scale
      ctx.fillStyle = '#f8fafc'
      ctx.fillRect(0, 0, width, height)
      ctx.font = '11px sans-serif'
      ctx.lineWidth = 1
      for (let i = -4; i <= 4; i++) {
        const n = (i * extent) / 4
        ctx.strokeStyle = '#e2e8f0'
        ctx.beginPath()
        ctx.moveTo(originX + n * scale, 22)
        ctx.lineTo(originX + n * scale, height - 28)
        ctx.moveTo(35, originY - n * scale)
        ctx.lineTo(width - 20, originY - n * scale)
        ctx.stroke()
        ctx.fillStyle = '#64748b'
        ctx.fillText(n.toFixed(1), 7, originY - n * scale + 4)
      }
      ctx.strokeStyle = '#94a3b8'
      ctx.setLineDash([4, 4])
      ctx.beginPath()
      ctx.moveTo(originX, 22)
      ctx.lineTo(originX, height - 28)
      ctx.stroke()
      ctx.setLineDash([])
      ctx.fillStyle = '#64748b'
      ctx.fillText('前进 / m', 9, 14)
      ctx.fillText('左 / m', width - 60, height - 8)
      ctx.strokeStyle = '#1671d9'
      ctx.lineWidth = 2
      ctx.beginPath()
      points.forEach((p, i) => {
        const x = originX - p.y * scale,
          y = originY - p.x * scale
        if (!i) ctx.moveTo(x, y)
        else ctx.lineTo(x, y)
      })
      ctx.stroke()
      ctx.fillStyle = '#1671d9'
      ctx.beginPath()
      ctx.arc(originX, originY, 4, 0, Math.PI * 2)
      ctx.fill()
      ctx.fillText('起点', originX + 8, originY + 16)
      const end = points[points.length - 1]
      ctx.fillStyle = '#059669'
      if (marker.current) {
        marker.current.style.left = `${originX - end.y * scale}px`
        marker.current.style.top = `${originY - end.x * scale}px`
        marker.current.style.transform = `translate(-50%, -50%) rotate(${-(sample?.angle ?? 0)}rad)`
      }
      if (sample)
        ctx.fillText(
          sample.status === 'collecting' ? '当前位置' : '终点',
          originX - end.y * scale + 10,
          originY - end.x * scale - 8,
        )
      if (sample?.kind === 'rotation') {
        ctx.fillStyle = '#18324e'
        ctx.font = '600 22px sans-serif'
        ctx.fillText(`${((sample.angle * 180) / Math.PI).toFixed(1)}°`, 45, 48)
      }
    }
    const observer = new ResizeObserver(draw)
    observer.observe(el)
    draw()
    return () => observer.disconnect()
  }, [sample])
  return (
    <div className="calibration-plot-frame">
      <canvas ref={canvas} className="calibration-plot" role="img" aria-label="标定相对轨迹" />
      <span ref={marker} className="calibration-robot-marker" aria-hidden="true">
        <CarFront size={22} />
      </span>
    </div>
  )
}

export default function CalibrationPage({ robot }: { robot: RobotState }) {
  const [initial] = useState(loadHistory)
  const [history, setHistory] = useState(initial.records)
  const historyRef = useRef(initial.records)
  const [storageError, setStorageError] = useState(initial.error)
  const [sample, setSample] = useState<CalibrationSample | null>(initial.records[0] ?? null)
  const collecting = useRef<CalibrationSample | null>(null)
  const [kind, setKind] = useState<CalibrationKind>(initial.records[0]?.kind ?? 'distance')
  const [geometry, setGeometry] = useState<ChassisGeometry | null>(null)
  const [actual, setActual] = useState(
    initial.records[0]?.measured == null ? '' : String(initial.records[0].measured),
  )
  const [confirmed, setConfirmed] = useState(false)
  const [restarted, setRestarted] = useState(false)
  const [busy, setBusy] = useState(false)
  const [finishing, setFinishing] = useState(false)
  const finishingRef = useRef(false)
  const stoppedFrames = useRef(0)
  const latest = useRef(robot)
  const mounted = useRef(true)
  const attempt = useRef(0)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const teleop = useTeleop(robot)
  const stopTeleop = teleop.stop
  const cancelAttempt = useCallback(() => {
    attempt.current += 1
  }, [])
  const persist = useCallback((record: CalibrationSample) => {
    const records = [record, ...historyRef.current.filter((item) => item.id !== record.id)].slice(
      0,
      100,
    )
    try {
      localStorage.setItem(calibrationHistoryKey, JSON.stringify(records))
      historyRef.current = records
      if (mounted.current) setHistory(records)
      return true
    } catch {
      if (mounted.current)
        setStorageError('标定记录保存失败，请检查本机存储空间；未确认的参数写入已禁止。')
      return false
    }
  }, [])
  const interrupt = useCallback(
    (reason: string) => {
      const current = collecting.current
      if (!current) return
      collecting.current = null
      finishingRef.current = false
      attempt.current++
      stopTeleop()
      const ended: CalibrationSample = {
        ...current,
        endedAt: Date.now(),
        status: 'interrupted',
        reason,
      }
      persist(ended)
      if (mounted.current) {
        setSample(ended)
        setFinishing(false)
        setError(reason)
        setBusy(false)
      }
    },
    [persist, stopTeleop],
  )
  useEffect(() => {
    mounted.current = true
    latest.current = robot
    const consume = (next: RobotState) => {
      latest.current = next
      const current = collecting.current
      if (!current) return
      const reason =
        calibrationBlock(next) || (!next.scan.fresh || !next.scan.valid ? '雷达数据过期或无效' : '')
      if (
        reason ||
        (!finishingRef.current &&
          (!next.canArm || (!next.armed && Date.now() - current.startedAt > 1000)))
      ) {
        interrupt(reason || next.stopReason || '遥控已锁定，本次采集中断')
        return
      }
      try {
        const updated = appendSample(current, next.pose!, Date.now())
        collecting.current = updated
        setSample(updated)
        if (finishingRef.current)
          stoppedFrames.current = stationary(next) ? stoppedFrames.current + 1 : 0
      } catch (reason) {
        interrupt(reason instanceof Error ? reason.message : String(reason))
      }
    }
    const off = window.desktop.onRobotState(consume)
    const blur = () => interrupt('窗口失焦，本次采集中断')
    const visibility = () => {
      if (document.hidden) interrupt('窗口不可见，本次采集中断')
    }
    const watchdog = setInterval(() => {
      const current = collecting.current
      if (current && Date.now() - current.last.time > 1500)
        interrupt('里程计更新中断，本次采集无效')
    }, 250)
    window.addEventListener('beforeunload', blur)
    window.addEventListener('blur', blur)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      mounted.current = false
      cancelAttempt()
      interrupt('切换页面，本次采集中断')
      off()
      clearInterval(watchdog)
      window.removeEventListener('beforeunload', blur)
      window.removeEventListener('blur', blur)
      document.removeEventListener('visibilitychange', visibility)
    }
    // The stream is the authoritative source during a test; do not reattach it on each frame.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [interrupt, cancelAttempt])
  const readGeometry = async () => {
    const entries = await Promise.all(
      (['wheel_diameter', 'wheel_distance'] as const).map(async (key) => {
        const result = await window.desktop.readChassisParameter(key)
        const value = Number(result.value)
        if (
          !result.success ||
          !result.value.trim() ||
          !Number.isFinite(value) ||
          value < (key === 'wheel_diameter' ? 40 : 120) ||
          value > (key === 'wheel_diameter' ? 100 : 250)
        )
          throw new Error(result.message || '底盘参数读取无效')
        return [key, value]
      }),
    )
    const next = Object.fromEntries(entries) as unknown as ChassisGeometry
    if (mounted.current) setGeometry(next)
    return next
  }
  const pending = history.find(
    (record) => record.write && ['pending', 'restart'].includes(record.write.state),
  )
  const active = sample?.status === 'collecting'
  const blocked = calibrationBlock(robot)
  const canStart =
    !blocked && stationary(robot) && robot.canArm && !busy && !storageError && !pending
  const start = async () => {
    if (!canStart) return
    const token = ++attempt.current
    setBusy(true)
    setError('')
    setNotice('')
    setActual('')
    setConfirmed(false)
    try {
      const params = await readGeometry()
      if (!mounted.current || token !== attempt.current) return
      if (!stationary(latest.current) || !latest.current.canArm)
        throw new Error('设备状态已变化，请重新检查')
      await teleop.arm()
      if (!mounted.current || token !== attempt.current) {
        teleop.stop()
        return
      }
      const pose = latest.current.pose
      if (!pose || calibrationBlock(latest.current)) {
        teleop.stop()
        throw new Error('里程计或设备状态已变化')
      }
      const next = createSample(kind, params, pose, Date.now(), crypto.randomUUID())
      const previous = historyRef.current.find(
        (record) =>
          record.kind === kind &&
          record.write?.state === 'checked' &&
          Math.abs(params[record.write.key] - record.write.value) <= 0.05 &&
          !historyRef.current.some(
            (item) =>
              item.verificationOf === record.id &&
              item.measured !== null &&
              item.status === 'complete',
          ),
      )
      if (previous) next.verificationOf = previous.id
      collecting.current = next
      finishingRef.current = false
      setSample(next)
    } catch (reason) {
      teleop.stop()
      if (mounted.current) setError(reason instanceof Error ? reason.message : String(reason))
    } finally {
      if (mounted.current) setBusy(false)
    }
  }
  const finish = async () => {
    if (!collecting.current || finishingRef.current) return
    finishingRef.current = true
    stoppedFrames.current = 0
    setFinishing(true)
    setBusy(true)
    teleop.stop()
    try {
      await window.desktop.stopRobot()
      const deadline = Date.now() + 4000
      while (collecting.current && stoppedFrames.current < 3 && Date.now() < deadline)
        await new Promise((done) => setTimeout(done, 100))
      const current = collecting.current
      if (!current) return
      if (stoppedFrames.current < 3 || !stationary(latest.current)) {
        interrupt('停车状态未确认，本次采集无效')
        return
      }
      collecting.current = null
      finishingRef.current = false
      const ended: CalibrationSample = { ...current, endedAt: Date.now(), status: 'complete' }
      persist(ended)
      setSample(ended)
      setNotice('采集已结束，请使用卷尺或方向标记输入实际测量值。')
    } catch (reason) {
      interrupt(`停车未确认：${reason instanceof Error ? reason.message : String(reason)}`)
    } finally {
      if (mounted.current) {
        setFinishing(false)
        setBusy(false)
      }
    }
  }
  let result: ReturnType<typeof recommendation> | null = null,
    calculationError = ''
  if (sample?.status === 'complete' && actual.trim()) {
    try {
      result = recommendation(sample, Number(actual))
    } catch (reason) {
      calculationError = reason instanceof Error ? reason.message : String(reason)
    }
  }
  const saveMeasurement = () => {
    if (!sample || !result || !stationary(robot) || busy || active || pending || sample.write)
      return
    const next = { ...sample, measured: Number(actual) }
    if (persist(next)) {
      setSample(next)
      setConfirmed(false)
      setNotice('测量结果已保存；请核对建议值后确认写入。')
    }
  }
  const performWrite = async (
    record: CalibrationSample,
    key: 'wheel_diameter' | 'wheel_distance',
    original: number,
    value: number,
    restoring = false,
  ) => {
    if (!stationary(latest.current) || collecting.current || busy || storageError) return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const current = await readGeometry()
      if (!mounted.current) return
      if (
        Math.abs(current[key] - original) > 0.05 ||
        (!restoring &&
          (Math.abs(current.wheel_diameter - record.geometry.wheel_diameter) > 0.05 ||
            Math.abs(current.wheel_distance - record.geometry.wheel_distance) > 0.05))
      )
        throw new Error('底盘参数已变化，请重新采集，不覆盖其他修改')
      const draft: CalibrationSample = {
        ...record,
        write: {
          key,
          original,
          value,
          state: 'pending',
          message: restoring ? '恢复原参数' : '参数写入待确认',
        },
      }
      if (!persist(draft)) return
      setSample(draft)
      const response = await window.desktop.writeChassisParameter(key, value)
      if (!response.success) throw new Error(response.message || '底盘拒绝参数写入')
      const check = await window.desktop.readChassisParameter(key)
      if (
        !check.success ||
        !Number.isFinite(Number(check.value)) ||
        Math.abs(Number(check.value) - value) > 0.05 ||
        !check.value.trim()
      )
        throw new Error('写入后回读不一致，请先回读核实')
      const written: CalibrationSample = {
        ...draft,
        write: {
          ...draft.write!,
          state: 'restart',
          message: restoring ? '恢复原参数' : '写入已回读，等待重启复测',
        },
      }
      if (!persist(written)) throw new Error('写入已完成，但记录保存失败，请核实后再继续')
      if (mounted.current) {
        setSample(written)
        setConfirmed(false)
        setRestarted(false)
        setNotice('参数已写入并回读，请停车后手动重启底盘，再确认回读和复测。')
      }
    } catch (reason) {
      if (mounted.current)
        setError(
          `${reason instanceof Error ? reason.message : String(reason)}。若请求已发送，请先核实底盘参数，不要重复写入。`,
        )
    } finally {
      if (mounted.current) setBusy(false)
    }
  }
  const checkRestart = async () => {
    if (!pending?.write || !stationary(robot) || busy) return
    setBusy(true)
    setError('')
    try {
      const params = await readGeometry(),
        write = pending.write
      if (Math.abs(params[write.key] - write.value) > 0.05) {
        if (write.state === 'pending' && Math.abs(params[write.key] - write.original) <= 0.05) {
          const unchanged = { ...pending, write: undefined }
          if (!persist(unchanged)) return
          setSample(unchanged)
          setNotice('回读仍为原值，待确认写入已解除；如需修改，请重新确认。')
          return
        }
        throw new Error('参数回读不匹配，保留待确认记录，请核实底盘')
      }
      if (!restarted) throw new Error('请先手动重启底盘，再勾选重启确认')
      const checked: CalibrationSample = {
        ...pending,
        write: {
          ...write,
          state: write.message === '恢复原参数' ? 'restored' : 'checked',
          message: '用户确认已重启，参数回读一致；仍需复测',
        },
      }
      if (!persist(checked)) return
      setSample(checked)
      setRestarted(false)
      setNotice('参数回读一致。请重新采集并对比误差；回读成功不代表标定已通过。')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason))
    } finally {
      setBusy(false)
    }
  }
  const restore = async (record: CalibrationSample) => {
    const write = record.write
    if (
      !write ||
      write.state === 'pending' ||
      write.state === 'restored' ||
      write.message === '恢复原参数' ||
      (pending && pending.id !== record.id)
    )
      return
    if (
      !window.confirm(
        `确认恢复 ${write.key === 'wheel_diameter' ? '轮径' : '轮距'} 为 ${write.original} mm？恢复后仍需重启底盘。`,
      )
    )
      return
    await performWrite(record, write.key, write.value, write.original, true)
  }
  const directionButton = (direction: Direction, label: string, Icon: typeof ArrowUp) => (
    <button
      className={`calibration-direction ${teleop.active === direction ? 'is-held' : ''}`}
      disabled={!active || finishing || busy || !robot.armed || !robot.canArm}
      onPointerDown={(event) => {
        if (event.button !== 0 || !event.isPrimary) return
        event.preventDefault()
        event.currentTarget.setPointerCapture(event.pointerId)
        teleop.hold(direction, 'pointer')
      }}
      onPointerUp={() => teleop.release('pointer')}
      onLostPointerCapture={() => teleop.release('pointer')}
      onPointerCancel={() => teleop.release('pointer')}
      onContextMenu={(event) => event.preventDefault()}
    >
      <Icon size={18} />
      {label}
    </button>
  )
  const previousSample = sample?.verificationOf
    ? history.find((record) => record.id === sample.verificationOf)
    : null
  const previousResult =
    previousSample?.measured != null
      ? (() => {
          try {
            return recommendation(previousSample, previousSample.measured)
          } catch {
            return null
          }
        })()
      : null
  const step =
    sample?.verificationOf && sample.measured !== null
      ? 4
      : pending
        ? 3
        : active
          ? 1
          : sample?.status === 'complete'
            ? sample.measured !== null
              ? 3
              : 2
            : 0
  const currentValue =
    sample?.kind === 'rotation'
      ? (Math.abs(sample.angle) * 180) / Math.PI
      : Math.abs(sample?.distance ?? 0)
  const unit = kind === 'rotation' ? '°' : 'm'
  const saveEnabled =
    !!result &&
    sample?.measured === Number(actual) &&
    !sample?.write &&
    confirmed &&
    stationary(robot) &&
    !busy &&
    !storageError &&
    !pending
  const inspect = (record: CalibrationSample) => {
    setSample(record)
    setKind(record.kind)
    setActual(record.measured === null ? '' : String(record.measured))
    setConfirmed(false)
    setError('')
    setNotice('')
  }
  return (
    <div className={`calibration-page calibration-step-${step}`}>
      <section className="panel calibration-intro">
        <div className="calibration-title">
          <div>
            <h2>底盘标定助手</h2>
            <p>人工控制 · 实测校准</p>
          </div>
          <span className="calibration-mode" role="status">
            <CarFront size={15} />
            {notice || '底盘维护'}
          </span>
        </div>
        <ol className="calibration-steps" aria-label="标定步骤">
          {['准备检查', '采集数据', '实际测量', '参数建议', '复测验证'].map((label, index) => (
            <li
              key={label}
              className={index === step ? 'current' : index < step ? 'done' : ''}
              aria-current={index === step ? 'step' : undefined}
            >
              <i>{index < step ? <Check size={16} /> : index + 1}</i>
              {label}
            </li>
          ))}
        </ol>
      </section>
      {(error || storageError) && (
        <p className="inline-message error" role="alert">
          {error || storageError}
        </p>
      )}
      <div className="calibration-workspace">
        <section className="panel calibration-projects">
          <h3>标定项目</h3>
          <div className="calibration-project-list">
            {(Object.entries(calibrationLabels) as [CalibrationKind, string][]).map(
              ([id, label]) => (
                <button
                  key={id}
                  aria-pressed={kind === id}
                  disabled={active || busy}
                  onClick={() => {
                    setKind(id)
                    setSample(null)
                    setActual('')
                    setConfirmed(false)
                    setError('')
                    setNotice('')
                  }}
                >
                  {label}
                  <ChevronRight size={16} />
                </button>
              ),
            )}
          </div>
          <div className="calibration-checks">
            {[
              ['底盘已连接', robot.connected && robot.bridge === 'ready'],
              ['里程计正常', robot.odom.fresh && robot.odom.valid],
              [
                '导航与建图已关闭',
                !robot.navigation.mapPath &&
                  ['idle', 'error'].includes(robot.navigation.status) &&
                  ['idle', 'stopped', 'error'].includes(robot.mapping.status) &&
                  !robot.mapping.unsaved,
              ],
              ['小车已静止', stationary(robot)],
            ].map(([label, ok]) => (
              <p key={String(label)} className={ok ? 'ready' : ''}>
                {ok ? <Check size={15} /> : <Info size={15} />}
                {label}
                <span className="calibration-check-state">{ok ? '已满足' : '待检查'}</span>
              </p>
            ))}
          </div>
          <details className="calibration-preparation-details">
            <summary>说明与参数</summary>
            <h4>操作说明</h4>
            <p className="calibration-instruction">
              {kind === 'rotation'
                ? '标记初始方向，保持同向旋转；停车后输入实际旋转角度。'
                : '标记起点，按住前进；停车后用卷尺测量实际距离或左右偏移。'}
            </p>
            <h4>当前底盘参数</h4>
            <dl className="calibration-parameters">
              <div>
                <dt>轮径</dt>
                <dd>{geometry?.wheel_diameter ?? '—'} mm</dd>
              </div>
              <div>
                <dt>轮距</dt>
                <dd>{geometry?.wheel_distance ?? '—'} mm</dd>
              </div>
            </dl>
            <button
              className="text-button"
              disabled={busy || active || !stationary(robot)}
              onClick={() => {
                setBusy(true)
                setError('')
                void readGeometry()
                  .catch((reason) => setError(String(reason)))
                  .finally(() => setBusy(false))
              }}
            >
              从底盘读取 <ChevronRight size={14} />
            </button>
          </details>
          {blocked && <p className="calibration-guard">{blocked}</p>}
        </section>
        <section className="panel calibration-test">
          <div className="calibration-panel-title">
            <h3>测试轨迹</h3>
            <span>
              {finishing
                ? '正在确认停车'
                : active
                  ? '采集中'
                  : sample?.status === 'complete'
                    ? '采集已结束'
                    : sample?.status === 'interrupted'
                      ? '采集已中断'
                      : '等待采集'}
            </span>
          </div>
          <div className="calibration-metrics">
            <div>
              <span>{kind === 'rotation' ? '累计旋转角度' : '里程计距离'}</span>
              <strong>
                {sample ? currentValue.toFixed(kind === 'rotation' ? 1 : 3) : '—'}{' '}
                <small>{unit}</small>
              </strong>
            </div>
            <div>
              <span>耗时</span>
              <strong>
                {sample
                  ? (((sample.endedAt ?? sample.last.time) - sample.startedAt) / 1000).toFixed(1)
                  : '—'}{' '}
                <small>s</small>
              </strong>
            </div>
            <div>
              <span>横向偏移</span>
              <strong>
                {sample ? sample.lateral.toFixed(3) : '—'} <small>m</small>
              </strong>
            </div>
          </div>
          <div className="calibration-manual">
            <h4>手动控制</h4>
            <div className="calibration-controls">
              <label>
                {kind === 'rotation' ? '角速度 (rad/s)' : '速度 (m/s)'}
                <input
                  aria-label="标定速度"
                  type="number"
                  min={kind === 'rotation' ? 0.1 : 0.02}
                  max={
                    kind === 'rotation'
                      ? Math.min(0.3, robot.limits.angular)
                      : Math.min(0.05, robot.limits.linear)
                  }
                  step={kind === 'rotation' ? 0.05 : 0.01}
                  value={kind === 'rotation' ? teleop.angular : teleop.linear}
                  disabled={active || busy}
                  onChange={(event) => {
                    const value = Number(event.target.value)
                    if (!Number.isFinite(value)) return
                    if (kind === 'rotation')
                      teleop.setAngular(Math.max(0.1, Math.min(0.3, robot.limits.angular, value)))
                    else
                      teleop.setLinear(Math.max(0.02, Math.min(0.05, robot.limits.linear, value)))
                  }}
                />
              </label>
              {kind === 'rotation' ? (
                <>
                  {directionButton('left', '左转', RotateCcw)}
                  {directionButton('right', '右转', RotateCw)}
                </>
              ) : (
                <>
                  {directionButton('forward', '前进', ArrowUp)}
                  {directionButton('backward', '后退', ArrowDown)}
                </>
              )}
              <button
                className="calibration-stop"
                onClick={() => {
                  if (active) interrupt('手动停车，本次采集中断')
                  else teleop.stop()
                }}
              >
                <CircleStop size={19} />
                停车
              </button>
              <button
                className="secondary-button"
                disabled={!active || busy}
                onClick={() => void finish()}
              >
                结束采集
              </button>
              <button
                className="primary-button"
                disabled={!canStart || active}
                onClick={() => void start()}
              >
                {busy && !active ? '处理中…' : sample ? '重新采集' : '开始采集'}
              </button>
            </div>
            <p>按住移动，松开停车。完成测试请点击“结束采集”；空格 / Esc 锁定停车并中断采集。</p>
          </div>
          <CalibrationPlot sample={sample} />
        </section>
        <section className="panel calibration-results">
          <h3>实际测量与建议</h3>
          {step < 2 && (
            <p className="calibration-next-step">完成采集并停车后，在这里输入实测值。</p>
          )}
          <label className="calibration-measure-label">
            {kind === 'rotation'
              ? '实际角度 (°)'
              : kind === 'drift'
                ? '实际偏移 (m)'
                : '实际距离 (m)'}
            <input
              type="number"
              aria-label="实际测量值"
              step={kind === 'rotation' ? 1 : 0.001}
              value={actual}
              disabled={sample?.status !== 'complete' || busy || !!sample?.write}
              onChange={(event) => {
                setActual(event.target.value)
                setConfirmed(false)
              }}
            />
          </label>
          <p className="muted-text">
            {kind === 'rotation'
              ? '输入同向累计角度大小，使用独立方向标记测量。'
              : kind === 'drift'
                ? '面向起始车头，左偏为正，右偏为负。'
                : '使用卷尺测量起点到终点沿初始方向的距离。'}
          </p>
          <details className="calibration-result-details" open={step >= 2}>
            <summary>对比结果与参数建议</summary>
            <div className="calibration-comparison">
              <h4>对比结果</h4>
              <dl>
                <div>
                  <dt>里程计</dt>
                  <dd>
                    {result ? result.odom.toFixed(kind === 'rotation' ? 1 : 3) : '—'} {unit}
                  </dd>
                </div>
                <div>
                  <dt>实测</dt>
                  <dd>
                    {actual || '—'} {unit}
                  </dd>
                </div>
                <div>
                  <dt>{kind === 'drift' ? '偏移差值' : '测量误差'}</dt>
                  <dd className="calibration-error-value">
                    {result
                      ? `${result.error > 0 ? '+' : ''}${result.error.toFixed(kind === 'drift' ? 3 : 1)}`
                      : '—'}{' '}
                    {kind === 'drift' ? 'm' : '%'}
                  </dd>
                </div>
              </dl>
            </div>
            {previousResult && result && (
              <p className="inline-message info">
                复测误差：{previousResult.error.toFixed(1)}% → {result.error.toFixed(1)}%（前次 →
                本次）。请结合实测判断是否继续调整。
              </p>
            )}
            <div className="calibration-recommendation">
              <h4>
                {kind === 'drift' ? '直线偏移检查' : kind === 'rotation' ? '推荐轮距' : '推荐轮径'}
              </h4>
              <strong>
                {result?.value ?? '—'} <small>{kind === 'drift' ? '' : 'mm'}</small>
              </strong>
              <p>
                {result?.original
                  ? `从 ${result.original} mm 调整；${kind === 'rotation' ? '0.1 mm' : '整数'}精度，需复测。`
                  : kind === 'drift'
                    ? '只记录偏移，不自动修改 PID 或左右轮参数。'
                    : '完成有效采集并输入实测值后计算。'}
              </p>
            </div>
            {calculationError && (
              <p role="alert" className="calibration-guard">
                {calculationError}
              </p>
            )}
            <button
              className="secondary-button"
              disabled={
                !result ||
                busy ||
                !stationary(robot) ||
                !!pending ||
                !!sample?.write ||
                !!storageError
              }
              onClick={saveMeasurement}
            >
              保存测量结果
            </button>
            {kind !== 'drift' && (
              <>
                <label className="calibration-confirm">
                  <input
                    type="checkbox"
                    checked={confirmed}
                    disabled={
                      !result ||
                      sample?.measured !== Number(actual) ||
                      busy ||
                      !!sample?.write ||
                      !!pending
                    }
                    onChange={(event) => setConfirmed(event.target.checked)}
                  />
                  我已确认测量值
                </label>
                <button
                  className="primary-button"
                  disabled={!saveEnabled || !result?.key || result.value === result.original}
                  onClick={() => {
                    if (sample && result?.key && result.value !== null && result.original !== null)
                      void performWrite(sample, result.key, result.original, result.value)
                  }}
                >
                  确认写入{kind === 'rotation' ? '轮距' : '轮径'}
                </button>
                <p className="calibration-guard">
                  <TriangleAlert size={15} />
                  写入后需手动重启底盘，再复测。
                </p>
              </>
            )}
            <p className="calibration-footnote">
              <Info size={14} />
              建议值仅供校准，不会自动写入。
            </p>
          </details>
          {pending?.write && (
            <div className="calibration-restart">
              <h4>{pending.write.state === 'pending' ? '写入结果待核实' : '等待重启复测'}</h4>
              <p>
                {pending.write.key === 'wheel_diameter' ? '轮径' : '轮距'}：{pending.write.original}{' '}
                → {pending.write.value} mm
              </p>
              <label>
                <input
                  type="checkbox"
                  checked={restarted}
                  onChange={(event) => setRestarted(event.target.checked)}
                />
                我已手动重启底盘
              </label>
              <button
                className="secondary-button"
                disabled={busy || !stationary(robot)}
                onClick={() => void checkRestart()}
              >
                核实参数并确认重启
              </button>
            </div>
          )}
        </section>
      </div>
      <section className="panel calibration-history">
        <div className="panel-heading">
          <h3>历史测试</h3>
          <span>本机最近 100 次 · 点击查看</span>
        </div>
        <div className="calibration-history-scroll">
          <table>
            <thead>
              <tr>
                <th>时间 / 项目</th>
                <th>实测</th>
                <th>里程计</th>
                <th>误差</th>
                <th>参数 / 状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {history.map((record) => {
                let comparison: ReturnType<typeof recommendation> | null = null
                try {
                  if (record.measured !== null) comparison = recommendation(record, record.measured)
                } catch {
                  /* Interrupted or unsuitable samples stay visible. */
                }
                return (
                  <tr key={record.id}>
                    <td>
                      {new Date(record.startedAt).toLocaleString('zh-CN', { hour12: false })}
                      <br />
                      {calibrationLabels[record.kind]}
                    </td>
                    <td>
                      {record.measured ?? '—'} {record.kind === 'rotation' ? '°' : 'm'}
                    </td>
                    <td>
                      {record.status === 'complete'
                        ? (record.kind === 'rotation'
                            ? (Math.abs(record.angle) * 180) / Math.PI
                            : record.kind === 'drift'
                              ? record.lateral
                              : Math.abs(record.distance)
                          ).toFixed(record.kind === 'rotation' ? 1 : 3)
                        : '无效'}
                    </td>
                    <td>
                      {comparison
                        ? `${comparison.error.toFixed(record.kind === 'drift' ? 3 : 1)}${record.kind === 'drift' ? ' m' : '%'}`
                        : '—'}
                    </td>
                    <td>
                      {record.write
                        ? `${record.write.original} → ${record.write.value} mm · ${record.write.state === 'pending' ? '待核实' : record.write.state === 'restart' ? '待重启' : record.write.state === 'restored' ? '已恢复，需复测' : history.some((item) => item.verificationOf === record.id && item.measured !== null && item.status === 'complete') ? '已复测' : '已回读，需复测'}`
                        : record.status === 'interrupted'
                          ? record.reason
                          : record.kind === 'rotation'
                            ? `${record.geometry.wheel_distance} mm`
                            : `${record.geometry.wheel_diameter} mm`}
                    </td>
                    <td>
                      <button
                        className="text-button"
                        disabled={active || busy}
                        onClick={() => inspect(record)}
                      >
                        查看
                      </button>
                      {record.write &&
                        record.write.message !== '恢复原参数' &&
                        ['restart', 'checked'].includes(record.write.state) && (
                          <button
                            className="text-button"
                            disabled={
                              active ||
                              busy ||
                              !stationary(robot) ||
                              !!storageError ||
                              (!!pending && pending.id !== record.id)
                            }
                            onClick={() => void restore(record)}
                          >
                            恢复原参数
                          </button>
                        )}
                    </td>
                  </tr>
                )
              })}
              {!history.length && (
                <tr>
                  <td colSpan={6} className="empty-line">
                    暂无测试记录，完成采集后在此保存。
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
      {!active && !busy && !pending && (
        <details className="panel calibration-advanced">
          <summary>高级参数管理</summary>
          <ChassisParameters robot={robot} />
        </details>
      )}
    </div>
  )
}
