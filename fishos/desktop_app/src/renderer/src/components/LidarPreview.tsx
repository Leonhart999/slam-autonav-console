import { useEffect, useRef, useState } from 'react'
import { Radar, RotateCcw } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'

const radii = [0.5, 1, 2, 4, 8]
type Pick = { x: number; y: number; ignored: boolean; stamp: number }

export default function LidarPreview({ robot }: { robot: RobotState }) {
  const host = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const [size, setSize] = useState({ width: 1, height: 1 })
  const [radius, setRadius] = useState(2)
  const [pick, setPick] = useState<Pick | null>(null)
  const [now, setNow] = useState(() => Date.now())
  const frame = robot.scanView
  const age = frame ? Math.max(0, now - frame.stampMs) : Infinity
  const fresh =
    !!frame &&
    robot.connected &&
    robot.bridge === 'ready' &&
    robot.scan.fresh &&
    age >= -100 &&
    age <= 600
  const scale = Math.max(1, Math.min(size.width, size.height) - 44) / (2 * radius)
  const project = (x: number, y: number) => [
    size.width / 2 - y * scale,
    size.height / 2 - x * scale,
  ]
  const nearest = frame?.nearestIndex != null ? frame.points[frame.nearestIndex] : null

  useEffect(() => {
    const element = host.current!
    const observer = new ResizeObserver(([entry]) => {
      setSize({ width: entry.contentRect.width, height: entry.contentRect.height })
    })
    observer.observe(element)
    const timer = setInterval(() => setNow(Date.now()), 200)
    return () => {
      observer.disconnect()
      clearInterval(timer)
    }
  }, [])

  useEffect(() => {
    const element = canvas.current!
    const ctx = element.getContext('2d')
    if (!ctx) return
    const dpr = window.devicePixelRatio || 1
    element.width = Math.max(1, Math.round(size.width * dpr))
    element.height = Math.max(1, Math.round(size.height * dpr))
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    const cx = size.width / 2,
      cy = size.height / 2
    ctx.clearRect(0, 0, size.width, size.height)
    ctx.font = '10px sans-serif'
    ctx.textAlign = 'center'
    for (let i = 1; i <= 4; i++) {
      const distance = (radius * i) / 4
      ctx.strokeStyle = '#344657'
      ctx.beginPath()
      ctx.arc(cx, cy, distance * scale, 0, Math.PI * 2)
      ctx.stroke()
      ctx.fillStyle = '#8499ac'
      ctx.fillText(
        `${distance.toFixed(distance < 1 ? 2 : 1)} m`,
        cx + 22,
        cy - distance * scale + 11,
      )
    }
    ctx.strokeStyle = '#344657'
    ctx.beginPath()
    ctx.moveTo(cx - radius * scale, cy)
    ctx.lineTo(cx + radius * scale, cy)
    ctx.moveTo(cx, cy - radius * scale)
    ctx.lineTo(cx, cy + radius * scale)
    ctx.stroke()
    ctx.fillStyle = '#b9cad8'
    ctx.fillText('前 / +X', cx, 14)
    ctx.fillText('后', cx, size.height - 7)
    ctx.fillText('左', 13, cy)
    ctx.fillText('右', size.width - 13, cy)
    ctx.strokeStyle = '#ef7777'
    ctx.fillStyle = '#ef777718'
    ctx.beginPath()
    ctx.arc(cx, cy, robot.limits.clearance * scale, 0, Math.PI * 2)
    ctx.fill()
    ctx.stroke()
    for (let index = 0; index < (frame?.points.length ?? 0); index++) {
      const [x, y, ignored] = frame!.points[index]
      const distance = Math.hypot(x, y)
      if (distance > radius) continue
      const px = cx - y * scale,
        py = cy - x * scale
      ctx.fillStyle =
        !fresh || ignored ? '#788897' : distance < robot.limits.clearance ? '#ff7777' : '#4ed9db'
      if (ignored) {
        ctx.strokeStyle = '#788897'
        ctx.beginPath()
        ctx.moveTo(px - 3, py - 3)
        ctx.lineTo(px + 3, py + 3)
        ctx.moveTo(px - 3, py + 3)
        ctx.lineTo(px + 3, py - 3)
        ctx.stroke()
      } else {
        ctx.beginPath()
        ctx.arc(px, py, 2, 0, Math.PI * 2)
        ctx.fill()
      }
      if (fresh && index === frame!.nearestIndex) {
        ctx.strokeStyle = '#ffc366'
        ctx.lineWidth = 2
        ctx.beginPath()
        ctx.arc(px, py, 6, 0, Math.PI * 2)
        ctx.stroke()
        ctx.lineWidth = 1
      }
    }
    // Origin is the laser centre, not an inferred robot footprint.
    ctx.fillStyle = '#edf5fb'
    ctx.beginPath()
    ctx.moveTo(cx, cy - 7)
    ctx.lineTo(cx - 5, cy + 5)
    ctx.lineTo(cx + 5, cy + 5)
    ctx.closePath()
    ctx.fill()
    if (pick && Math.hypot(pick.x, pick.y) <= radius) {
      const px = cx - pick.y * scale,
        py = cy - pick.x * scale
      ctx.strokeStyle = '#fff'
      ctx.strokeRect(px - 6, py - 6, 12, 12)
    }
  }, [frame, size, radius, scale, fresh, robot.limits.clearance, pick])

  const zoom = (direction: number) =>
    setRadius(
      (current) =>
        radii[Math.max(0, Math.min(radii.length - 1, radii.indexOf(current) + direction))],
    )
  return (
    <section className="panel lidar-panel" aria-label="雷达扫描预览">
      <div className="camera-toolbar lidar-toolbar">
        <h2>
          <Radar size={16} /> 实时雷达
        </h2>
        <div className="flex items-center gap-2">
          <label className="lidar-range">
            半径
            <select
              aria-label="雷达显示半径"
              value={radius}
              onChange={(event) => setRadius(Number(event.target.value))}
            >
              {radii.map((value) => (
                <option key={value} value={value}>
                  {value} m
                </option>
              ))}
            </select>
          </label>
          <button
            className="secondary-button icon-button"
            aria-label="复位雷达视图"
            title="复位雷达视图"
            onClick={() => {
              setRadius(2)
              setPick(null)
            }}
          >
            <RotateCcw size={14} />
          </button>
        </div>
      </div>
      <div ref={host} className="lidar-screen">
        <canvas
          ref={canvas}
          aria-label="二维雷达扫描点图，前方朝上"
          title="雷达中心为原点；前方 +X，左侧 +Y；角度逆时针为正。滚轮或加减键缩放。"
          tabIndex={0}
          onWheel={(event) => zoom(event.deltaY > 0 ? 1 : -1)}
          onKeyDown={(event) => {
            if (['+', '=', '-'].includes(event.key)) {
              event.preventDefault()
              zoom(event.key === '-' ? 1 : -1)
            }
          }}
          onClick={(event) => {
            if (!fresh || !frame) return
            const rect = event.currentTarget.getBoundingClientRect()
            let best = 12,
              selected: Pick | null = null
            for (const [x, y, ignored] of frame.points) {
              if (Math.hypot(x, y) > radius) continue
              const [px, py] = project(x, y)
              const distance = Math.hypot(
                event.clientX - rect.left - px,
                event.clientY - rect.top - py,
              )
              if (distance < best) {
                best = distance
                selected = { x, y, ignored, stamp: frame.stampMs }
              }
            }
            setPick(selected)
          }}
        />
        <span className={`lidar-live ${fresh ? 'is-live' : ''}`} role="status">
          {!frame
            ? '等待雷达数据'
            : !robot.connected
              ? '设备已断开'
              : age > 600 || robot.bridge !== 'ready'
                ? '数据已过期'
                : !robot.scan.fresh
                  ? '无有效回波'
                  : `实时 · ${robot.scan.hz.toFixed(1)} Hz`}
        </span>
        {frame && !fresh && <span className="lidar-stale">最后一帧仅供参考</span>}
      </div>
      <div className="lidar-footer">
        <div className="lidar-readout">
          <span>
            最近点{' '}
            {fresh && nearest
              ? `${Math.hypot(nearest[0], nearest[1]).toFixed(2)} m · ${((Math.atan2(nearest[1], nearest[0]) * 180) / Math.PI).toFixed(1)}°`
              : '—'}
          </span>
          <span>更新 {frame ? `${Math.max(0, age / 1000).toFixed(1)} s 前` : '—'}</span>
        </div>
        <div className="lidar-pick" aria-live="polite">
          {pick
            ? `点选快照 ${Math.hypot(pick.x, pick.y).toFixed(2)} m · ${((Math.atan2(pick.y, pick.x) * 180) / Math.PI).toFixed(1)}°${pick.ignored ? ' · 已过滤' : ''}`
            : '点击扫描点查看距离和方向'}
        </div>
        <div
          className="lidar-legend"
          title="青色：回波；橙圈：最近点；灰叉：过滤点；红圈：近点锁定距离。雷达中心为原点，滚轮缩放，角度逆时针为正。"
        >
          青色：回波 · 橙圈：最近点 · 灰叉：过滤点 · 红圈：{robot.limits.clearance.toFixed(2)} m
        </div>
      </div>
    </section>
  )
}
