import { useCallback, useEffect, useRef, useState } from 'react'
import { Crosshair, Maximize, Minus, Plus } from 'lucide-react'
import type { MapFrame, MappingState } from '../../../shared/mapping'
import type { Region, RegionMode, Point, ParkingPose } from '../../../shared/regions'

interface RegionEditor {
  mode: RegionMode
  regions: Region[]
  selectedId: string | null
  onPoint: (point: Point) => void
  onVertex: (index: number, point: Point) => void
  onTarget: (target: ParkingPose) => void
  onSelect: (id: string) => void
}

function contains(points: Point[], [x, y]: Point): boolean {
  let inside = false
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const a = points[i],
      b = points[j]
    if (a[1] > y !== b[1] > y && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0])
      inside = !inside
  }
  return inside
}

type View = { x: number; y: number; scale: number }

function fitView(frame: MapFrame, width: number, height: number): View {
  const w = frame.width * frame.resolution
  const h = frame.height * frame.resolution
  const c = Math.cos(frame.origin.yaw),
    s = Math.sin(frame.origin.yaw)
  return {
    x: frame.origin.x + (c * w) / 2 - (s * h) / 2,
    y: frame.origin.y + (s * w) / 2 + (c * h) / 2,
    scale: Math.max(
      1,
      Math.min(
        (width - 64) / (Math.abs(c * w) + Math.abs(s * h)),
        (height - 64) / (Math.abs(s * w) + Math.abs(c * h)),
      ),
    ),
  }
}

export default function MapCanvas({
  frame,
  pose,
  editor,
  overlay,
  route,
  label,
  fill = false,
}: {
  frame: MapFrame
  pose: MappingState['pose']
  editor?: RegionEditor
  label?: string
  fill?: boolean
  route?: {
    marks: { target: ParkingPose | null; label: string; status: string }[]
    selected: number
    onSelect: (index: number) => void
  }
  overlay?: {
    scan: Point[]
    path: Point[]
    goal: ParkingPose | null
    initial: ParkingPose | null
    localPath?: Point[]
    trail?: { x: number; y: number; breakBefore: boolean }[]
  }
}) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const container = useRef<HTMLDivElement>(null)
  const drag = useRef<{
    id: number
    x: number
    y: number
    start: Point
    startClient: Point
    kind: 'pan' | 'point' | 'vertex' | 'target'
    vertex: number
    moved: boolean
  } | null>(null)
  const [size, setSize] = useState({ width: 600, height: 520 })
  const [bitmap, setBitmap] = useState<{ image: HTMLImageElement; frame: MapFrame } | null>(null)
  const [view, setView] = useState<View | null>(null)
  const [autoFit, setAutoFit] = useState(true)

  const focusX = route?.marks[route.selected]?.target?.x
  const focusY = route?.marks[route.selected]?.target?.y
  const focusIndex = route?.selected
  useEffect(() => {
    if (focusX === undefined || focusY === undefined) return
    const request = requestAnimationFrame(() => {
      setAutoFit(false)
      setView((previous) => (previous ? { ...previous, x: focusX, y: focusY } : previous))
    })
    return () => cancelAnimationFrame(request)
  }, [focusX, focusY, focusIndex])

  useEffect(() => {
    const element = container.current
    if (!element) return
    const observer = new ResizeObserver(([entry]) =>
      setSize({ width: entry.contentRect.width, height: entry.contentRect.height }),
    )
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    let active = true
    const image = new Image()
    image.onload = () => {
      if (!active) return
      setBitmap({ image, frame })
      setView((previous) =>
        autoFit || !previous ? fitView(frame, size.width, size.height) : previous,
      )
    }
    image.src = frame.image
    return () => {
      active = false
    }
  }, [frame, size.width, size.height, autoFit])

  const zoom = useCallback(
    (factor: number, px = size.width / 2, py = size.height / 2) => {
      setAutoFit(false)
      setView((old) => {
        if (!old) return old
        const scale = Math.max(1, Math.min(1500, old.scale * factor))
        const dx = px - size.width / 2,
          dy = py - size.height / 2
        return {
          x: old.x + dx / old.scale - dx / scale,
          y: old.y - dy / old.scale + dy / scale,
          scale,
        }
      })
    },
    [size],
  )

  useEffect(() => {
    const element = canvas.current
    if (!element) return
    const wheel = (event: WheelEvent) => {
      event.preventDefault()
      const rect = element.getBoundingClientRect()
      zoom(event.deltaY < 0 ? 1.15 : 1 / 1.15, event.clientX - rect.left, event.clientY - rect.top)
    }
    element.addEventListener('wheel', wheel, { passive: false })
    return () => element.removeEventListener('wheel', wheel)
  }, [zoom])

  useEffect(() => {
    const element = canvas.current
    if (!element || !bitmap || !view) return
    const dpr = window.devicePixelRatio || 1
    element.width = Math.round(size.width * dpr)
    element.height = Math.round(size.height * dpr)
    const ctx = element.getContext('2d')
    if (!ctx) return
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.fillStyle = '#edf2f5'
    ctx.fillRect(0, 0, size.width, size.height)
    ctx.translate(size.width / 2, size.height / 2)
    ctx.scale(view.scale, -view.scale)
    ctx.translate(-view.x, -view.y)
    const halfW = size.width / view.scale / 2,
      halfH = size.height / view.scale / 2
    ctx.strokeStyle = '#dce4e9'
    ctx.lineWidth = 1 / view.scale
    ctx.beginPath()
    const spacing = Math.max(1, 10 ** Math.floor(Math.log10(40 / view.scale)))
    for (
      let x = Math.floor((view.x - halfW) / spacing) * spacing;
      x < view.x + halfW;
      x += spacing
    ) {
      ctx.moveTo(x, view.y - halfH)
      ctx.lineTo(x, view.y + halfH)
    }
    for (
      let y = Math.floor((view.y - halfH) / spacing) * spacing;
      y < view.y + halfH;
      y += spacing
    ) {
      ctx.moveTo(view.x - halfW, y)
      ctx.lineTo(view.x + halfW, y)
    }
    ctx.stroke()
    const map = bitmap.frame
    ctx.save()
    ctx.translate(map.origin.x, map.origin.y)
    ctx.rotate(map.origin.yaw)
    ctx.translate(0, map.height * map.resolution)
    ctx.scale(1, -1)
    ctx.imageSmoothingEnabled = false
    ctx.drawImage(bitmap.image, 0, 0, map.width * map.resolution, map.height * map.resolution)
    ctx.restore()
    if (overlay) {
      // Draw independent trail segments; never bridge localization/data gaps.
      ctx.strokeStyle = '#0d9488'
      ctx.lineWidth = 3 / view.scale
      ctx.beginPath()
      overlay.trail?.forEach(({ x, y, breakBefore }, index) =>
        index && !breakBefore ? ctx.lineTo(x, y) : ctx.moveTo(x, y),
      )
      ctx.stroke()
      ctx.strokeStyle = '#2563eb'
      ctx.lineWidth = 2.5 / view.scale
      ctx.beginPath()
      overlay.path.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
      ctx.stroke()
      ctx.strokeStyle = '#c026d3'
      ctx.lineWidth = 3 / view.scale
      ctx.setLineDash([5 / view.scale, 3 / view.scale])
      ctx.beginPath()
      overlay.localPath?.forEach(([x, y], index) => (index ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
      ctx.stroke()
      ctx.setLineDash([])
      ctx.fillStyle = '#ef4444'
      for (const [x, y] of overlay.scan) {
        ctx.beginPath()
        ctx.arc(x, y, 1.8 / view.scale, 0, 2 * Math.PI)
        ctx.fill()
      }
      for (const [marker, color] of [
        [overlay.goal, '#d97706'],
        [overlay.initial, '#9333ea'],
      ] as const) {
        if (!marker) continue
        ctx.save()
        ctx.translate(marker.x, marker.y)
        ctx.rotate(marker.yaw)
        ctx.strokeStyle = color
        ctx.fillStyle = color
        ctx.lineWidth = 3 / view.scale
        const length = Math.max(0.3, 25 / view.scale)
        ctx.beginPath()
        ctx.arc(0, 0, 7 / view.scale, 0, Math.PI * 2)
        ctx.stroke()
        ctx.beginPath()
        ctx.moveTo(0, 0)
        ctx.lineTo(length, 0)
        ctx.stroke()
        ctx.beginPath()
        ctx.moveTo(length, 0)
        ctx.lineTo(length - 8 / view.scale, 5 / view.scale)
        ctx.lineTo(length - 8 / view.scale, -5 / view.scale)
        ctx.closePath()
        ctx.fill()
        ctx.restore()
      }
    }
    if (editor) {
      for (const region of editor.regions) {
        const selected = region.id === editor.selectedId
        const kind = region.kind ?? 'work'
        const color = selected
          ? '#0284c7'
          : kind === 'keepout'
            ? '#dc2626'
            : kind === 'speed'
              ? '#d97706'
              : '#059669'
        const points = region.polygon
        if (!points.length) continue
        ctx.strokeStyle = color
        ctx.fillStyle = selected
          ? '#0284c72a'
          : kind === 'keepout'
            ? '#dc262620'
            : kind === 'speed'
              ? '#d9770620'
              : '#05966920'
        ctx.lineWidth = (selected ? 2.5 : 1.5) / view.scale
        ctx.beginPath()
        points.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)))
        if (!(selected && editor.mode === 'draw')) ctx.closePath()
        if (points.length >= 3) ctx.fill()
        ctx.stroke()
        if (selected)
          points.forEach(([x, y], index) => {
            ctx.fillStyle = '#fff'
            ctx.beginPath()
            ctx.arc(x, y, 5 / view.scale, 0, Math.PI * 2)
            ctx.fill()
            ctx.stroke()
            ctx.save()
            ctx.translate(x + 8 / view.scale, y + 8 / view.scale)
            ctx.scale(1, -1)
            ctx.fillStyle = color
            ctx.font = `${11 / view.scale}px sans-serif`
            ctx.fillText(String(index + 1), 0, 0)
            ctx.restore()
          })
        const target = region.target
        if (target) {
          ctx.save()
          ctx.translate(target.x, target.y)
          ctx.rotate(target.yaw)
          ctx.strokeStyle = '#d97706'
          ctx.fillStyle = '#d97706'
          ctx.lineWidth = 2 / view.scale
          ctx.setLineDash([4 / view.scale, 3 / view.scale])
          ctx.beginPath()
          ctx.arc(0, 0, 0.1, 0, Math.PI * 2)
          ctx.stroke()
          ctx.setLineDash([])
          const length = Math.max(0.3, 20 / view.scale)
          ctx.beginPath()
          ctx.moveTo(0, 0)
          ctx.lineTo(length, 0)
          ctx.stroke()
          ctx.beginPath()
          ctx.moveTo(length, 0)
          ctx.lineTo(length - 8 / view.scale, 5 / view.scale)
          ctx.lineTo(length - 8 / view.scale, -5 / view.scale)
          ctx.closePath()
          ctx.fill()
          ctx.beginPath()
          ctx.arc(0, 0, 4 / view.scale, 0, Math.PI * 2)
          ctx.fill()
          ctx.restore()
        }
        const center = points.reduce(
          (a, p) => [a[0] + p[0] / points.length, a[1] + p[1] / points.length],
          [0, 0],
        )
        if (target && Math.hypot(center[0] - target.x, center[1] - target.y) * view.scale < 60) {
          center[1] = Math.min(...points.map((p) => p[1])) - 28 / view.scale
        }
        ctx.save()
        ctx.translate(center[0], center[1])
        ctx.scale(1, -1)
        ctx.font = `600 ${13 / view.scale}px sans-serif`
        ctx.textAlign = 'center'
        ctx.lineWidth = 3 / view.scale
        ctx.strokeStyle = '#fff'
        ctx.strokeText(region.name || '未命名', 0, -12 / view.scale)
        ctx.fillStyle = color
        ctx.fillText(region.name || '未命名', 0, -12 / view.scale)
        ctx.restore()
      }
    }
    if (route) {
      ctx.save()
      ctx.strokeStyle = '#64748b'
      ctx.lineWidth = 1.5 / view.scale
      ctx.setLineDash([6 / view.scale, 5 / view.scale])
      ctx.beginPath()
      let connected = false
      route.marks.forEach(({ target }) => {
        if (!target) {
          connected = false
          return
        }
        if (connected) ctx.lineTo(target.x, target.y)
        else ctx.moveTo(target.x, target.y)
        connected = true
      })
      ctx.stroke()
      ctx.setLineDash([])
      route.marks.forEach(({ target, label, status }, index) => {
        if (!target) return
        ctx.save()
        ctx.translate(target.x, target.y)
        ctx.scale(1 / view.scale, -1 / view.scale)
        const color =
          status === 'blocked'
            ? '#b45309'
            : status === 'done'
              ? '#059669'
              : status === 'current' || index === route.selected
                ? '#087abc'
                : '#64748b'
        // Keep heading at a fixed screen size, matching ROS +X/yaw convention.
        ctx.save()
        ctx.rotate(-target.yaw)
        ctx.strokeStyle = color
        ctx.lineWidth = 2
        ctx.beginPath()
        ctx.moveTo(13, 0)
        ctx.lineTo(28, 0)
        ctx.moveTo(23, -4)
        ctx.lineTo(28, 0)
        ctx.lineTo(23, 4)
        ctx.stroke()
        ctx.restore()
        ctx.fillStyle = index === route.selected ? '#dbeafe' : '#fff'
        ctx.strokeStyle = color
        ctx.lineWidth = index === route.selected ? 3 : 2
        ctx.beginPath()
        ctx.arc(0, 0, 13, 0, Math.PI * 2)
        ctx.fill()
        ctx.stroke()
        ctx.fillStyle = color
        ctx.font = 'bold 12px sans-serif'
        ctx.textAlign = 'center'
        ctx.textBaseline = 'middle'
        ctx.fillText(label, 0, 0)
        if (status === 'done') {
          ctx.font = 'bold 11px sans-serif'
          ctx.fillText('✓', 15, -14)
        }
        ctx.restore()
      })
      ctx.restore()
    }
    if (pose) {
      ctx.save()
      ctx.translate(pose.x, pose.y)
      ctx.rotate(pose.yaw)
      // Keep the chassis compact at every zoom level; its nose follows +X.
      ctx.scale(1 / view.scale, 1 / view.scale)
      ctx.fillStyle = '#334155'
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 1.5
      for (const y of [-12, 7]) {
        ctx.beginPath()
        ctx.roundRect(-6, y, 12, 5, 2)
        ctx.fill()
        ctx.stroke()
      }
      ctx.fillStyle = '#059669'
      ctx.beginPath()
      ctx.roundRect(-13, -8, 26, 16, 4)
      ctx.fill()
      ctx.stroke()
      ctx.fillStyle = '#a7f3d0'
      ctx.beginPath()
      ctx.arc(-3, 0, 3.5, 0, 2 * Math.PI)
      ctx.fill()
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 2
      ctx.lineCap = 'round'
      ctx.lineJoin = 'round'
      ctx.beginPath()
      ctx.moveTo(6, -3)
      ctx.lineTo(9, 0)
      ctx.lineTo(6, 3)
      ctx.stroke()
      ctx.restore()
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    const barMetres = 10 ** Math.floor(Math.log10(90 / view.scale))
    const barWidth = barMetres * view.scale
    ctx.strokeStyle = '#334155'
    ctx.fillStyle = '#334155'
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.moveTo(20, size.height - 24)
    ctx.lineTo(20 + barWidth, size.height - 24)
    ctx.stroke()
    ctx.font = '12px sans-serif'
    ctx.fillText(
      `${barMetres >= 1 ? barMetres + ' m' : Math.round(barMetres * 100) + ' cm'}`,
      20,
      size.height - 34,
    )
    ctx.fillText('↑ +Y   → +X', size.width - 100, size.height - 24)
  }, [bitmap, pose, view, size, editor, overlay, route])

  const worldPoint = (clientX: number, clientY: number): Point => {
    const rect = canvas.current!.getBoundingClientRect()
    return [
      view!.x + (clientX - rect.left - size.width / 2) / view!.scale,
      view!.y - (clientY - rect.top - size.height / 2) / view!.scale,
    ]
  }

  return (
    <div ref={container} className={`map-canvas ${fill ? 'map-canvas-fill' : ''}`}>
      <canvas
        ref={canvas}
        aria-label={label ?? (editor ? '区域编辑地图' : '实时 SLAM 地图')}
        role="img"
        className="h-full w-full touch-none cursor-grab active:cursor-grabbing"
        onPointerDown={(event) => {
          if (!view || ![0, 1, 2].includes(event.button)) return
          event.preventDefault()
          event.currentTarget.setPointerCapture(event.pointerId)
          const start = worldPoint(event.clientX, event.clientY)
          const selected = editor?.regions.find((r) => r.id === editor.selectedId)
          const vertex =
            selected?.polygon.findIndex(
              (p) => Math.hypot(p[0] - start[0], p[1] - start[1]) * view.scale <= 10,
            ) ?? -1
          const mode = event.button === 0 ? editor?.mode : 'pan'
          const kind =
            mode === 'draw'
              ? 'point'
              : mode === 'target'
                ? 'target'
                : mode === 'edit' && vertex >= 0
                  ? 'vertex'
                  : 'pan'
          drag.current = {
            id: event.pointerId,
            x: event.clientX,
            y: event.clientY,
            start,
            startClient: [event.clientX, event.clientY],
            kind,
            vertex,
            moved: false,
          }
        }}
        onPointerMove={(event) => {
          const last = drag.current
          if (!last || last.id !== event.pointerId) return
          const dx = event.clientX - last.x,
            dy = event.clientY - last.y
          last.moved ||= Math.hypot(dx, dy) > 2
          last.x = event.clientX
          last.y = event.clientY
          if (last.kind === 'vertex') {
            editor?.onVertex(last.vertex, worldPoint(event.clientX, event.clientY))
            return
          }
          if (last.kind === 'target') {
            editor?.onTarget({
              x: last.start[0],
              y: last.start[1],
              // Showing the coordinate form can shift the page during this
              // gesture. Derive heading from the pointer drag, not the new rect.
              yaw: Math.atan2(
                last.startClient[1] - event.clientY,
                event.clientX - last.startClient[0],
              ),
            })
            return
          }
          if (last.kind !== 'pan' || !last.moved) return
          setAutoFit(false)
          setView((old) =>
            old ? { ...old, x: old.x - dx / old.scale, y: old.y + dy / old.scale } : old,
          )
        }}
        onPointerUp={(event) => {
          const last = drag.current
          if (last && view) {
            const point = worldPoint(event.clientX, event.clientY)
            if (last.kind === 'point' && !last.moved) editor?.onPoint(point)
            if (last.kind === 'target')
              editor?.onTarget({
                x: last.start[0],
                y: last.start[1],
                yaw: Math.atan2(
                  last.startClient[1] - event.clientY,
                  event.clientX - last.startClient[0],
                ),
              })
            if (last.kind === 'pan' && !last.moved && event.button === 0) {
              const station =
                route?.marks.findIndex(
                  ({ target }) =>
                    target &&
                    Math.hypot(target.x - point[0], target.y - point[1]) * view.scale <= 16,
                ) ?? -1
              if (station >= 0) {
                route?.onSelect(station)
                drag.current = null
                return
              }
              const hit = editor
                ? [...editor.regions].reverse().find((r) => contains(r.polygon, point))
                : undefined
              if (hit) editor?.onSelect(hit.id)
            }
          }
          drag.current = null
        }}
        onContextMenu={(event) => event.preventDefault()}
        onPointerCancel={() => {
          drag.current = null
        }}
        onLostPointerCapture={() => {
          drag.current = null
        }}
      />
      <div className="absolute right-3 top-3 flex gap-1 rounded-lg border border-slate-200 bg-white p-1 shadow-sm">
        {[
          { label: '放大地图', icon: Plus, action: () => zoom(1.3) },
          { label: '缩小地图', icon: Minus, action: () => zoom(1 / 1.3) },
          {
            label: '适应地图',
            icon: Maximize,
            action: () => {
              setAutoFit(true)
              setView(fitView(frame, size.width, size.height))
            },
          },
          {
            label: '居中小车',
            icon: Crosshair,
            action: () => {
              if (pose) {
                setAutoFit(false)
                setView((old) => ({
                  ...(old ?? fitView(frame, size.width, size.height)),
                  x: pose.x,
                  y: pose.y,
                }))
              }
            },
          },
        ]
          .filter(({ label }) => !editor || !!overlay || label !== '居中小车')
          .map(({ label, icon: Icon, action }) => (
            <button
              key={label}
              aria-label={label}
              title={label}
              disabled={label === '居中小车' && !pose}
              onClick={action}
              className="rounded-md p-2 text-slate-600 hover:bg-slate-100 disabled:opacity-30"
            >
              <Icon size={16} />
            </button>
          ))}
      </div>
    </div>
  )
}
