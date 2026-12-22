<!-- 实车地图画布：移植自 desktop_app MapCanvas.tsx。
     世界坐标以米为单位、+Y 向上；滚轮缩放、拖动平移（右键/中键平移始终可用）；
     区域编辑（draw / edit / target / pan）、导航叠加层、巡航站点标记都画在同一张画布上。 -->
<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { robotMessages } from './messages'
import type { MapFrame, ParkingPose, Point, Region, RegionMode } from './types'

const props = withDefaults(defineProps<{
  frame: MapFrame | null
  pose?: { x: number; y: number; yaw: number } | null
  editor?: { mode: RegionMode; regions: Region[]; selectedId: string | null } | null
  overlay?: {
    scan?: Point[]
    path?: Point[]
    localPath?: Point[]
    trail?: { x: number; y: number; breakBefore: boolean }[]
    goal?: ParkingPose | null
    initial?: ParkingPose | null
  } | null
  route?: { marks: { target: ParkingPose | null; label: string; status: string }[]; selected: number } | null
  label?: string
}>(), { pose: null, editor: null, overlay: null, route: null, label: '' })

const emit = defineEmits<{
  point: [point: Point]
  vertex: [index: number, point: Point]
  target: [pose: ParkingPose]
  select: [id: string]
  'select-route': [index: number]
}>()

const { t } = useI18n({ useScope: 'local', messages: robotMessages })

const host = ref<HTMLDivElement | null>(null)
const canvas = ref<HTMLCanvasElement | null>(null)
const size = reactive({ w: 1, h: 1 })
const view = reactive({ x: 0, y: 0, scale: 20 })
const hasView = ref(false)
let autoFit = true
let image: HTMLImageElement | null = null
let imageKey = ''
let raf = 0
let observer: ResizeObserver | null = null

function contains(points: Point[], [x, y]: Point): boolean {
  let inside = false
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const a = points[i]
    const b = points[j]
    if (a[1] > y !== b[1] > y && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]) inside = !inside
  }
  return inside
}

function fit() {
  const frame = props.frame
  if (!frame) return
  const w = frame.width * frame.resolution
  const h = frame.height * frame.resolution
  const c = Math.cos(frame.origin.yaw)
  const s = Math.sin(frame.origin.yaw)
  view.x = frame.origin.x + (c * w) / 2 - (s * h) / 2
  view.y = frame.origin.y + (s * w) / 2 + (c * h) / 2
  view.scale = Math.max(1, Math.min(
    (size.w - 64) / (Math.abs(c * w) + Math.abs(s * h)),
    (size.h - 64) / (Math.abs(s * w) + Math.abs(c * h)),
  ))
  hasView.value = true
  autoFit = true
  requestDraw()
}

function requestDraw() {
  if (!raf) raf = requestAnimationFrame(draw)
}

function zoom(factor: number, px = size.w / 2, py = size.h / 2) {
  if (!hasView.value) return
  autoFit = false
  const next = Math.max(1, Math.min(1500, view.scale * factor))
  const dx = px - size.w / 2
  const dy = py - size.h / 2
  view.x = view.x + dx / view.scale - dx / next
  view.y = view.y - dy / view.scale + dy / next
  view.scale = next
  requestDraw()
}

function draw() {
  raf = 0
  const c = canvas.value
  if (!c) return
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  if (c.width !== Math.round(size.w * dpr) || c.height !== Math.round(size.h * dpr)) {
    c.width = Math.round(size.w * dpr)
    c.height = Math.round(size.h * dpr)
  }
  const ctx = c.getContext('2d')
  if (!ctx) return
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const css = getComputedStyle(c)
  ctx.fillStyle = css.getPropertyValue('--canvas-bg').trim() || '#eef2f8'
  ctx.fillRect(0, 0, size.w, size.h)
  const frame = props.frame
  if (!frame || !image || !hasView.value) return
  const dark = document.documentElement.classList.contains('dark')
  ctx.save()
  ctx.translate(size.w / 2, size.h / 2)
  ctx.scale(view.scale, -view.scale)
  ctx.translate(-view.x, -view.y)
  const halfW = size.w / view.scale / 2
  const halfH = size.h / view.scale / 2

  // 网格
  ctx.strokeStyle = dark ? 'rgba(130,170,240,0.16)' : '#dce4e9'
  ctx.lineWidth = 1 / view.scale
  ctx.beginPath()
  const spacing = Math.max(1, 10 ** Math.floor(Math.log10(40 / view.scale)))
  for (let x = Math.floor((view.x - halfW) / spacing) * spacing; x < view.x + halfW; x += spacing) {
    ctx.moveTo(x, view.y - halfH); ctx.lineTo(x, view.y + halfH)
  }
  for (let y = Math.floor((view.y - halfH) / spacing) * spacing; y < view.y + halfH; y += spacing) {
    ctx.moveTo(view.x - halfW, y); ctx.lineTo(view.x + halfW, y)
  }
  ctx.stroke()

  // 地图（MapFrame.image 是 data: PNG，第一行对应地图最大 y）
  ctx.save()
  ctx.translate(frame.origin.x, frame.origin.y)
  ctx.rotate(frame.origin.yaw)
  ctx.translate(0, frame.height * frame.resolution)
  ctx.scale(1, -1)
  ctx.imageSmoothingEnabled = false
  ctx.drawImage(image, 0, 0, frame.width * frame.resolution, frame.height * frame.resolution)
  ctx.restore()

  // 导航叠加层
  const overlay = props.overlay
  if (overlay) {
    if (overlay.trail?.length) {
      ctx.strokeStyle = '#0d9488'
      ctx.lineWidth = 3 / view.scale
      ctx.beginPath()
      overlay.trail.forEach(({ x, y, breakBefore }, index) => {
        if (index && !breakBefore) ctx.lineTo(x, y)
        else ctx.moveTo(x, y)
      })
      ctx.stroke()
    }
    if (overlay.path?.length) {
      ctx.strokeStyle = '#2563eb'
      ctx.lineWidth = 2.5 / view.scale
      ctx.beginPath()
      overlay.path.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
      ctx.stroke()
    }
    if (overlay.localPath?.length) {
      ctx.strokeStyle = '#c026d3'
      ctx.lineWidth = 3 / view.scale
      ctx.setLineDash([5 / view.scale, 3 / view.scale])
      ctx.beginPath()
      overlay.localPath.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
      ctx.stroke()
      ctx.setLineDash([])
    }
    if (overlay.scan?.length) {
      ctx.fillStyle = '#ef4444'
      for (const [x, y] of overlay.scan) {
        ctx.beginPath()
        ctx.arc(x, y, 1.8 / view.scale, 0, Math.PI * 2)
        ctx.fill()
      }
    }
    for (const [marker, color] of [[overlay.goal, '#d97706'], [overlay.initial, '#9333ea']] as const) {
      if (!marker) continue
      ctx.save()
      ctx.translate(marker.x, marker.y)
      ctx.rotate(marker.yaw)
      ctx.strokeStyle = color
      ctx.fillStyle = color
      ctx.lineWidth = 3 / view.scale
      const length = Math.max(0.3, 25 / view.scale)
      ctx.beginPath(); ctx.arc(0, 0, 7 / view.scale, 0, Math.PI * 2); ctx.stroke()
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(length, 0); ctx.stroke()
      ctx.beginPath()
      ctx.moveTo(length, 0)
      ctx.lineTo(length - 8 / view.scale, 5 / view.scale)
      ctx.lineTo(length - 8 / view.scale, -5 / view.scale)
      ctx.closePath(); ctx.fill()
      ctx.restore()
    }
  }

  // 区域编辑器
  const editor = props.editor
  if (editor) {
    for (const region of editor.regions) {
      const selected = region.id === editor.selectedId
      const kind = region.kind ?? 'work'
      const color = selected ? '#0284c7' : kind === 'keepout' ? '#dc2626' : kind === 'speed' ? '#d97706' : '#059669'
      const points = region.polygon
      if (!points.length) continue
      ctx.strokeStyle = color
      ctx.fillStyle = selected ? '#0284c72a' : kind === 'keepout' ? '#dc262620' : kind === 'speed' ? '#d9770620' : '#05966920'
      ctx.lineWidth = (selected ? 2.5 : 1.5) / view.scale
      ctx.beginPath()
      points.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)))
      if (!(selected && editor.mode === 'draw')) ctx.closePath()
      if (points.length >= 3) ctx.fill()
      ctx.stroke()
      if (selected) {
        points.forEach(([x, y], index) => {
          ctx.fillStyle = '#fff'
          ctx.beginPath(); ctx.arc(x, y, 5 / view.scale, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
          ctx.save()
          ctx.translate(x + 8 / view.scale, y + 8 / view.scale)
          ctx.scale(1, -1)
          ctx.fillStyle = color
          ctx.font = `${11 / view.scale}px sans-serif`
          ctx.fillText(String(index + 1), 0, 0)
          ctx.restore()
        })
      }
      const target = region.target
      if (target) {
        ctx.save()
        ctx.translate(target.x, target.y)
        ctx.rotate(target.yaw)
        ctx.strokeStyle = '#d97706'
        ctx.fillStyle = '#d97706'
        ctx.lineWidth = 2 / view.scale
        ctx.setLineDash([4 / view.scale, 3 / view.scale])
        ctx.beginPath(); ctx.arc(0, 0, 0.1, 0, Math.PI * 2); ctx.stroke()
        ctx.setLineDash([])
        const length = Math.max(0.3, 20 / view.scale)
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(length, 0); ctx.stroke()
        ctx.beginPath()
        ctx.moveTo(length, 0)
        ctx.lineTo(length - 8 / view.scale, 5 / view.scale)
        ctx.lineTo(length - 8 / view.scale, -5 / view.scale)
        ctx.closePath(); ctx.fill()
        ctx.beginPath(); ctx.arc(0, 0, 4 / view.scale, 0, Math.PI * 2); ctx.fill()
        ctx.restore()
      }
      const center = points.reduce((a, p) => [a[0] + p[0] / points.length, a[1] + p[1] / points.length], [0, 0])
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
      ctx.strokeText(region.name || '—', 0, -12 / view.scale)
      ctx.fillStyle = color
      ctx.fillText(region.name || '—', 0, -12 / view.scale)
      ctx.restore()
    }
  }

  // 巡航站点
  const route = props.route
  if (route) {
    ctx.save()
    ctx.strokeStyle = '#64748b'
    ctx.lineWidth = 1.5 / view.scale
    ctx.setLineDash([6 / view.scale, 5 / view.scale])
    ctx.beginPath()
    let connected = false
    route.marks.forEach(({ target }) => {
      if (!target) { connected = false; return }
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
      const color = status === 'blocked' ? '#b45309' : status === 'done' ? '#059669'
        : status === 'current' || index === route.selected ? '#087abc' : '#64748b'
      ctx.save()
      ctx.rotate(-target.yaw)
      ctx.strokeStyle = color
      ctx.lineWidth = 2
      ctx.beginPath()
      ctx.moveTo(13, 0); ctx.lineTo(28, 0)
      ctx.moveTo(23, -4); ctx.lineTo(28, 0); ctx.lineTo(23, 4)
      ctx.stroke()
      ctx.restore()
      ctx.fillStyle = index === route.selected ? '#dbeafe' : '#fff'
      ctx.strokeStyle = color
      ctx.lineWidth = index === route.selected ? 3 : 2
      ctx.beginPath(); ctx.arc(0, 0, 13, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
      ctx.fillStyle = color
      ctx.font = 'bold 12px sans-serif'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText(label, 0, 0)
      ctx.restore()
    })
    ctx.restore()
  }

  // 小车
  if (props.pose) {
    const pose = props.pose
    ctx.save()
    ctx.translate(pose.x, pose.y)
    ctx.rotate(pose.yaw)
    ctx.scale(1 / view.scale, 1 / view.scale)
    ctx.fillStyle = '#334155'
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 1.5
    for (const y of [-12, 7]) {
      ctx.beginPath(); ctx.roundRect(-6, y, 12, 5, 2); ctx.fill(); ctx.stroke()
    }
    ctx.fillStyle = '#059669'
    ctx.beginPath(); ctx.roundRect(-13, -8, 26, 16, 4); ctx.fill(); ctx.stroke()
    ctx.fillStyle = '#a7f3d0'
    ctx.beginPath(); ctx.arc(-3, 0, 3.5, 0, 2 * Math.PI); ctx.fill()
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 2
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'
    ctx.beginPath(); ctx.moveTo(6, -3); ctx.lineTo(9, 0); ctx.lineTo(6, 3); ctx.stroke()
    ctx.restore()
  }
  ctx.restore()

  // 比例尺与坐标方向
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const barMetres = 10 ** Math.floor(Math.log10(90 / view.scale))
  const barWidth = barMetres * view.scale
  ctx.strokeStyle = dark ? '#aab6cb' : '#334155'
  ctx.fillStyle = dark ? '#aab6cb' : '#334155'
  ctx.lineWidth = 2
  ctx.beginPath(); ctx.moveTo(20, size.h - 24); ctx.lineTo(20 + barWidth, size.h - 24); ctx.stroke()
  ctx.font = '12px sans-serif'
  ctx.fillText(barMetres >= 1 ? `${barMetres} m` : `${Math.round(barMetres * 100)} cm`, 20, size.h - 34)
  ctx.fillText('↑ +Y   → +X', size.w - 100, size.h - 24)
}

function loadFrame() {
  const frame = props.frame
  if (!frame) {
    image = null
    imageKey = ''
    requestDraw()
    return
  }
  const key = `${frame.contentId}:${frame.revision}:${frame.width}x${frame.height}`
  if (imageKey !== key) {
    imageKey = key
    const img = new Image()
    img.onload = () => {
      if (imageKey !== key) return
      image = img
      if (autoFit || !hasView.value) fit()
      requestDraw()
    }
    img.src = frame.image
  } else if (autoFit) fit()
  else requestDraw()
}

watch(() => [props.frame, size.w, size.h, props.pose, props.editor, props.overlay, props.route], () => {
  if (props.frame && props.editor && props.editor.mode === 'target' && props.pose === null) {
    // 编辑模式切换只重绘
  }
  loadFrame()
}, { deep: true })

onMounted(() => {
  const el = host.value
  if (el) {
    size.w = Math.max(1, el.clientWidth)
    size.h = Math.max(1, el.clientHeight)
    observer = new ResizeObserver(([entry]) => {
      size.w = Math.max(1, Math.floor(entry.contentRect.width))
      size.h = Math.max(1, Math.floor(entry.contentRect.height))
    })
    observer.observe(el)
    el.addEventListener('wheel', onWheel, { passive: false })
  }
  loadFrame()
})

onBeforeUnmount(() => {
  observer?.disconnect()
  host.value?.removeEventListener('wheel', onWheel)
  if (raf) cancelAnimationFrame(raf)
})

function onWheel(event: WheelEvent) {
  event.preventDefault()
  const rect = canvas.value?.getBoundingClientRect()
  if (!rect) return
  zoom(event.deltaY < 0 ? 1.15 : 1 / 1.15, event.clientX - rect.left, event.clientY - rect.top)
}

// ---------------- 指针交互 ----------------
type DragKind = 'pan' | 'point' | 'vertex' | 'target'
let drag: {
  id: number; x: number; y: number; start: Point; startClient: Point
  kind: DragKind; vertex: number; moved: boolean; button: number
} | null = null

function worldPoint(clientX: number, clientY: number): Point {
  const rect = canvas.value!.getBoundingClientRect()
  return [
    view.x + (clientX - rect.left - size.w / 2) / view.scale,
    view.y - (clientY - rect.top - size.h / 2) / view.scale,
  ]
}

function onPointerDown(event: PointerEvent) {
  if (!hasView.value || ![0, 1, 2].includes(event.button)) return
  event.preventDefault()
  ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
  const start = worldPoint(event.clientX, event.clientY)
  const editor = props.editor
  const selected = editor?.regions.find((r) => r.id === editor.selectedId)
  const vertex = selected?.polygon.findIndex((p) => Math.hypot(p[0] - start[0], p[1] - start[1]) * view.scale <= 10) ?? -1
  const mode = event.button === 0 ? (editor?.mode ?? 'pan') : 'pan'
  const kind: DragKind = mode === 'draw' ? 'point' : mode === 'target' ? 'target'
    : mode === 'edit' && vertex >= 0 ? 'vertex' : 'pan'
  drag = {
    id: event.pointerId, x: event.clientX, y: event.clientY, start,
    startClient: [event.clientX, event.clientY], kind, vertex, moved: false, button: event.button,
  }
}

function onPointerMove(event: PointerEvent) {
  const last = drag
  if (!last || last.id !== event.pointerId) return
  const dx = event.clientX - last.x
  const dy = event.clientY - last.y
  last.moved ||= Math.hypot(dx, dy) > 2
  last.x = event.clientX
  last.y = event.clientY
  if (last.kind === 'vertex') {
    emit('vertex', last.vertex, worldPoint(event.clientX, event.clientY))
    return
  }
  if (last.kind === 'target') {
    emit('target', {
      x: last.start[0], y: last.start[1],
      yaw: Math.atan2(last.startClient[1] - event.clientY, event.clientX - last.startClient[0]),
    })
    return
  }
  if (last.kind !== 'pan' || !last.moved) return
  autoFit = false
  view.x -= dx / view.scale
  view.y += dy / view.scale
  requestDraw()
}

function onPointerUp(event: PointerEvent) {
  const last = drag
  if (last && hasView.value) {
    const point = worldPoint(event.clientX, event.clientY)
    if (last.kind === 'point' && !last.moved) emit('point', point)
    if (last.kind === 'target') {
      emit('target', {
        x: last.start[0], y: last.start[1],
        yaw: Math.atan2(last.startClient[1] - event.clientY, event.clientX - last.startClient[0]),
      })
    }
    if (last.kind === 'pan' && !last.moved && last.button === 0) {
      const station = props.route?.marks.findIndex(({ target }) =>
        target && Math.hypot(target.x - point[0], target.y - point[1]) * view.scale <= 16) ?? -1
      if (station >= 0) {
        emit('select-route', station)
        drag = null
        return
      }
      const hit = props.editor
        ? [...props.editor.regions].reverse().find((r) => contains(r.polygon, point))
        : undefined
      if (hit) emit('select', hit.id)
    }
  }
  drag = null
}

function centerRobot() {
  if (!props.pose || !hasView.value) return
  autoFit = false
  view.x = props.pose.x
  view.y = props.pose.y
  requestDraw()
}
</script>

<template>
  <div ref="host" class="robot-map-canvas">
    <canvas
      ref="canvas" class="robot-map-surface" :aria-label="label || t('map.label')" role="img"
      @pointerdown="onPointerDown" @pointermove="onPointerMove" @pointerup="onPointerUp"
      @pointercancel="drag = null" @lostpointercapture="drag = null" @contextmenu.prevent
    />
    <div class="robot-map-tools">
      <button type="button" :title="t('map.zoomIn')" :aria-label="t('map.zoomIn')" @click="zoom(1.3)">＋</button>
      <button type="button" :title="t('map.zoomOut')" :aria-label="t('map.zoomOut')" @click="zoom(1 / 1.3)">－</button>
      <button type="button" :title="t('map.fit')" :aria-label="t('map.fit')" @click="fit">⤢</button>
      <button v-if="pose && !editor" type="button" :title="t('map.center')" :aria-label="t('map.center')"
              @click="centerRobot">◎</button>
    </div>
  </div>
</template>

<style scoped>
.robot-map-canvas {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 260px;
  border-radius: 12px;
  overflow: hidden;
  background: var(--canvas-bg);
}
.robot-map-surface {
  display: block;
  width: 100%;
  height: 100%;
  touch-action: none;
  cursor: grab;
}
.robot-map-surface:active { cursor: grabbing; }
.robot-map-tools {
  position: absolute;
  top: 10px;
  right: 10px;
  display: flex;
  gap: 4px;
  padding: 4px;
  border-radius: 10px;
  background: var(--glass-strong);
  box-shadow: 0 4px 14px -8px rgba(20, 60, 120, 0.45);
}
.robot-map-tools button {
  width: 30px;
  height: 30px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: var(--ink-2);
  font-size: 15px;
  cursor: pointer;
}
.robot-map-tools button:hover { background: var(--hairline); color: var(--ink); }
</style>
