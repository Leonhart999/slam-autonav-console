import { useEffect, useRef, useState } from 'react'
import { Minus, Plus, Maximize } from 'lucide-react'
import type { FleetState } from '../../../../shared/fleet'
import type { ParkingPose } from '../../../../shared/regions'
import { vehicleColors } from './palette'
export default function FleetMap({
  state,
  selected,
  onSelect,
  initialPose,
  onPickPose,
}: {
  state: FleetState
  selected: string
  onSelect: (id: string) => void
  initialPose?: ParkingPose | null
  onPickPose?: (pose: ParkingPose) => void
}) {
  const [zoom, setZoom] = useState(1)
  const canvasRef = useRef<SVGSVGElement>(null)
  const poseDrag = useRef<{ id: number; clientX: number; clientY: number; point: DOMPoint } | null>(
    null,
  )
  const [canvasSize, setCanvasSize] = useState({ width: 600, height: 300 })
  useEffect(() => {
    const svg = canvasRef.current
    if (!svg) return
    const observer = new ResizeObserver(([entry]) => {
      setCanvasSize({ width: entry.contentRect.width, height: entry.contentRect.height })
    })
    observer.observe(svg)
    return () => observer.disconnect()
  }, [state.map?.path])
  const frame = state.map?.frame
  const width = frame?.width ?? 1200,
    height = frame?.height ?? 800
  // SVG uses a metric map; derive label units from the fitted viewport for legible text.
  const unitsPerPixel =
    Math.max(width / Math.max(1, canvasSize.width), height / Math.max(1, canvasSize.height)) / zoom
  const font = unitsPerPixel * 12
  const point = (x: number, y: number) => {
    if (!frame) return [x * 100, 800 - y * 100]
    const dx = x - frame.origin.x,
      dy = y - frame.origin.y,
      c = Math.cos(frame.origin.yaw),
      s = Math.sin(frame.origin.yaw)
    return [
      (dx * c + dy * s) / frame.resolution,
      frame.height - (-dx * s + dy * c) / frame.resolution,
    ]
  }
  const svgPoint = (clientX: number, clientY: number) => {
    const matrix = canvasRef.current?.getScreenCTM()
    return matrix ? new DOMPoint(clientX, clientY).matrixTransform(matrix.inverse()) : null
  }
  const posePin = initialPose ? point(initialPose.x, initialPose.y) : null
  const poseAngle = initialPose ? (frame?.origin.yaw ?? 0) - initialPose.yaw : 0
  return (
    <section className="fleet-map panel" aria-label="车队共享地图">
      <div className="panel-heading">
        <h2>共享地图</h2>
        <span>
          {state.map?.path === 'demo'
            ? '仓储演示场地'
            : state.map?.path.split('/').slice(-2).join('/') || '尚未选择地图'}
        </span>
        <div className="fleet-map-tools">
          <button
            className="icon-button"
            aria-label="放大车队地图"
            onClick={() => setZoom((z) => Math.min(3, z + 0.25))}
          >
            <Plus size={16} />
          </button>
          <button
            className="icon-button"
            aria-label="缩小车队地图"
            onClick={() => setZoom((z) => Math.max(1, z - 0.25))}
          >
            <Minus size={16} />
          </button>
          <button className="icon-button" aria-label="适应车队地图" onClick={() => setZoom(1)}>
            <Maximize size={16} />
          </button>
        </div>
      </div>
      {!state.map ? (
        <div className="fleet-map-empty">载入五车模拟场景，或选择已保存的场地地图。</div>
      ) : (
        <svg
          ref={canvasRef}
          className="fleet-map-canvas"
          role="img"
          aria-label="车辆位置、站点与共享区域"
          viewBox={`${(width * (1 - 1 / zoom)) / 2} ${(height * (1 - 1 / zoom)) / 2} ${width / zoom} ${height / zoom}`}
        >
          <defs>
            <pattern
              id="fleet-grid"
              width={width / 30}
              height={width / 30}
              patternUnits="userSpaceOnUse"
            >
              <path
                d={`M ${width / 30} 0 H 0 V ${width / 30}`}
                fill="none"
                stroke="#dbe5ec"
                strokeWidth={width / 1400}
              />
            </pattern>
          </defs>
          <rect width={width} height={height} fill="#edf3f6" />
          {frame ? (
            <image href={frame.image} width={width} height={height} />
          ) : (
            <g>
              <rect width={width} height={height} fill="url(#fleet-grid)" />
              {[0, 1, 2].map((i) => (
                <g key={i}>
                  {[0, 1, 2, 3].map((j) => (
                    <rect
                      key={j}
                      x={210 + j * 85}
                      y={130 + i * 120}
                      width="75"
                      height="50"
                      rx="3"
                      fill="#c9d3dc"
                      stroke="#a1b1be"
                    />
                  ))}
                </g>
              ))}
              <rect
                x="40"
                y="40"
                width="1120"
                height="720"
                fill="none"
                stroke="#81909d"
                strokeWidth="10"
              />
            </g>
          )}
          {state.resources.map((r) => {
            const lease = state.leases.find((l) => l.resourceId === r.id)
            return (
              <polygon
                key={r.id}
                points={r.polygon.map(([x, y]) => point(x, y).join(',')).join(' ')}
                fill={lease?.uncertain ? '#f5a62330' : lease ? '#1485bb25' : '#43a58a15'}
                stroke={lease?.uncertain ? '#cf7c15' : '#56a699'}
                strokeWidth={width / 700}
                strokeDasharray={`${width / 200} ${width / 250}`}
              >
                <title>
                  {r.name} ·{' '}
                  {lease ? `${lease.vehicleId}${lease.uncertain ? '，待核对' : '占用'}` : '空闲'}
                </title>
              </polygon>
            )
          })}
          {state.stations.map((s) => {
            const [x, y] = point(s.pose.x, s.pose.y)
            return (
              <g key={s.id}>
                <circle
                  cx={x}
                  cy={y}
                  r={font / 3}
                  fill="#fff"
                  stroke="#607e8d"
                  strokeWidth={width / 900}
                />
                <text
                  x={x}
                  y={y + font * 1.8}
                  textAnchor="middle"
                  fill="#3e5665"
                  fontSize={font}
                  stroke="#f2f6f8"
                  strokeWidth={unitsPerPixel * 3}
                  paintOrder="stroke"
                >
                  {s.name}
                </text>
              </g>
            )
          })}
          {state.runtime
            .find((r) => r.id === selected)
            ?.scanPoints?.map(([x, y], i) => {
              const [u, v] = point(x, y)
              return (
                <circle
                  key={`scan-${i}`}
                  cx={u}
                  cy={v}
                  r={font / 12}
                  fill="#d96824"
                  opacity="0.75"
                />
              )
            })}
          {state.vehicles.map((v, i) => {
            const rt = state.runtime.find((r) => r.id === v.id)
            if (!rt?.pose) return null
            const [x, y] = point(rt.pose.x, rt.pose.y)
            const color = vehicleColors[i % 5]
            return (
              <g
                key={v.id}
                role="button"
                tabIndex={0}
                aria-label={`选择${v.name}`}
                onClick={() => onSelect(v.id)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault()
                    onSelect(v.id)
                  }
                }}
                style={{ cursor: 'pointer' }}
              >
                {selected === v.id && (
                  <circle
                    cx={x}
                    cy={y}
                    r={font * 1.45}
                    fill="none"
                    stroke={color}
                    strokeWidth={width / 500}
                  />
                )}
                <circle
                  cx={x}
                  cy={y}
                  r={font}
                  fill={color}
                  stroke="white"
                  strokeWidth={width / 450}
                />
                <text
                  x={x}
                  y={y + font * 0.32}
                  textAnchor="middle"
                  fontSize={font * 0.85}
                  fill="white"
                  fontWeight="700"
                >
                  {i + 1}
                </text>
                {selected === v.id && (
                  <text
                    x={x}
                    y={y - font * 1.6}
                    textAnchor="middle"
                    fill={color}
                    fontSize={font}
                    fontWeight="600"
                    stroke="#f2f6f8"
                    strokeWidth={unitsPerPixel * 3}
                    paintOrder="stroke"
                  >
                    {v.name}
                  </text>
                )}
              </g>
            )
          })}
          {posePin && (
            <g
              transform={`translate(${posePin.join(' ')}) rotate(${(poseAngle * 180) / Math.PI})`}
              pointerEvents="none"
            >
              <circle r={font * 0.55} fill="#116da9" stroke="#fff" strokeWidth={font * 0.12} />
              <path
                d={`M 0 0 H ${font * 2} M ${font * 1.45} ${-font * 0.42} L ${font * 2} 0 L ${font * 1.45} ${font * 0.42}`}
                fill="none"
                stroke="#116da9"
                strokeWidth={font * 0.2}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </g>
          )}
          {frame && onPickPose && (
            <rect
              width={width}
              height={height}
              fill="transparent"
              style={{ cursor: 'crosshair', touchAction: 'none' }}
              onPointerDown={(e) => {
                if (e.button !== 0 || !e.isPrimary) return
                const start = svgPoint(e.clientX, e.clientY)
                if (!start || start.x < 0 || start.x >= width || start.y < 0 || start.y >= height)
                  return
                poseDrag.current = {
                  id: e.pointerId,
                  clientX: e.clientX,
                  clientY: e.clientY,
                  point: start,
                }
                e.currentTarget.setPointerCapture(e.pointerId)
              }}
              onPointerUp={(e) => {
                const drag = poseDrag.current
                if (drag?.id !== e.pointerId) return
                poseDrag.current = null
                if (Math.hypot(e.clientX - drag.clientX, e.clientY - drag.clientY) < 5) return
                const end = svgPoint(e.clientX, e.clientY)
                if (!end) return
                const { origin, resolution } = frame
                const x = drag.point.x * resolution
                const y = (height - drag.point.y) * resolution
                const yaw = origin.yaw + Math.atan2(drag.point.y - end.y, end.x - drag.point.x)
                onPickPose({
                  x: origin.x + x * Math.cos(origin.yaw) - y * Math.sin(origin.yaw),
                  y: origin.y + x * Math.sin(origin.yaw) + y * Math.cos(origin.yaw),
                  yaw: Math.atan2(Math.sin(yaw), Math.cos(yaw)),
                })
              }}
              onLostPointerCapture={() => {
                poseDrag.current = null
              }}
            />
          )}
        </svg>
      )}
      <div className="fleet-map-caption">
        <span className="fleet-map-selection">
          <i
            style={{
              background:
                vehicleColors[
                  Math.max(
                    0,
                    state.vehicles.findIndex((v) => v.id === selected),
                  ) % 5
                ],
            }}
          />
          {state.vehicles.find((v) => v.id === selected)?.name ?? '选择车辆查看位置'}
        </span>
        <span>
          {state.mode === 'simulated'
            ? '模拟车沿站点间直线移动，用于验证任务编排与交接。'
            : '每台车独立定位；区域按编排步骤预约，现场路线仍需验证。'}
        </span>
      </div>
    </section>
  )
}
