<!-- 2D navigation view: occupancy grid image in the map frame, with Nav2 costmaps, robot, laser points, Nav2 paths,
     waypoints and the goal. World units are meters, +y up. Wheel to zoom, drag to pan, double-click to fit.
     左键点选位置，按住拖动可调整朝向；右键或中键平移。 -->
<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { CostmapLayer, MapTool, NavMap, NavStatus, PickedPose, WaypointMark } from '@/types'
import { scenePalette } from '@/theme'
import { containsPoint, gridExtent, headingFromDrag, initialHeading, viewportPoint } from '@/navigation/gridGeometry'

type PickTool = Exclude<MapTool, 'pan'>

const props = withDefaults(defineProps<{
  map: NavMap | null
  image: ImageBitmap | null
  status: NavStatus | null
  tool: MapTool
  waypoints?: WaypointMark[]
  costmaps?: { global: CostmapLayer | null; local: CostmapLayer | null }
  preview?: { tool: PickTool; pose: PickedPose } | null
}>(), { waypoints: () => [], costmaps: () => ({ global: null, local: null }) })
const emit = defineEmits<{ pick: [tool: PickTool, pose: PickedPose]; outside: [] }>()

const TOOL_COLOR = { pose: '#7c3aed', goal: '#16a34a', waypoint: '#0891b2' } as const
const WAYPOINT_COLOR: Record<WaypointMark['kind'], string> = {
  draft: '#0891b2', waiting: '#64748b', active: '#16a34a', ok: '#16a34a', fail: '#e11d48',
}
function waypointColor(kind: WaypointMark['kind']) {
  return kind === 'draft' ? scenePalette.value.robotAccent : WAYPOINT_COLOR[kind]
}
function toolColor(tool: Exclude<MapTool, 'pan'>) {
  return tool === 'waypoint' ? scenePalette.value.robotAccent : TOOL_COLOR[tool]
}
// Pose being placed with the mouse (press = position, drag = heading)
let placing: { tool: PickTool; x: number; y: number; yaw: number } | null = null
let pointer: number | null = null
let defaultYaw = 0

const host = ref<HTMLDivElement | null>(null)
const canvas = ref<HTMLCanvasElement | null>(null)
// View: screen = (world - center) * scale, y flipped; scale in CSS px per meter
const view = { cx: 0, cy: 0, scale: 20 }
let autoFit = false
let raf = 0
let resizeObs: ResizeObserver | null = null

function size() {
  const el = host.value
  return { w: Math.max(1, el?.clientWidth ?? 1), h: Math.max(1, el?.clientHeight ?? 1) }
}

function fit() {
  const m = props.map
  if (!m) return
  const { w, h } = size()
  const bounds = gridExtent(m.grid)
  view.cx = bounds.cx
  view.cy = bounds.cy
  view.scale = Math.min(w / bounds.width, h / bounds.height) * 0.92
  autoFit = true
  request()
}

function request() {
  if (!raf) raf = requestAnimationFrame(draw)
}

function polyline(ctx: CanvasRenderingContext2D, pts: number[][], color: string, px: number, dash: number[] = []) {
  if (pts.length < 2) return
  ctx.beginPath()
  ctx.moveTo(pts[0][0], pts[0][1])
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1])
  ctx.strokeStyle = color
  ctx.lineWidth = px / view.scale
  ctx.setLineDash(dash.map((d) => d / view.scale))
  ctx.lineJoin = 'round'
  ctx.lineCap = 'round'
  ctx.stroke()
  ctx.setLineDash([])
}

function draw() {
  raf = 0
  const c = canvas.value
  if (!c) return
  const { w, h } = size()
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
    c.width = Math.round(w * dpr)
    c.height = Math.round(h * dpr)
  }
  const ctx = c.getContext('2d')!
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, w, h)
  // World transform: meters, +y up
  ctx.setTransform(dpr * view.scale, 0, 0, -dpr * view.scale, dpr * (w / 2 - view.cx * view.scale), dpr * (h / 2 + view.cy * view.scale))

  const m = props.map
  if (m && props.image) {
    const res = m.grid.resolution
    const [ox, oy, yaw] = m.grid.origin
    ctx.save()
    ctx.translate(ox, oy)
    ctx.rotate(yaw)
    // PGM row 0 is the top (largest y): flip the image back
    ctx.translate(0, m.grid.height * res)
    ctx.scale(1, -1)
    ctx.imageSmoothingEnabled = false
    ctx.drawImage(props.image, 0, 0, m.grid.width * res, m.grid.height * res)
    // Dark look: a thin shade over the map pixels only (nothing else is drawn yet), so a white map does not glare
    const shade = scenePalette.value.mapShade
    if (shade) {
      ctx.globalCompositeOperation = 'source-atop'
      ctx.fillStyle = shade
      ctx.fillRect(0, 0, m.grid.width * res, m.grid.height * res)
    }
    ctx.restore()
  }
  // Costmaps (semi-transparent; the local one is drawn on top)
  layer(ctx, props.costmaps.global, 0.55)
  layer(ctx, props.costmaps.local, 0.8)

  const s = props.status
  if (s?.tf_ok) {
    // Laser points
    ctx.fillStyle = '#e11d48'
    const r = 2.2 / view.scale
    for (const p of s.scan) ctx.fillRect(p[0] - r / 2, p[1] - r / 2, r, r)
    polyline(ctx, s.global_path, '#2a78d6', 3)
    polyline(ctx, s.local_path, '#eb6834', 3, [6, 4])
  }
  if (s?.pose) {
    const { x, y, yaw } = s.pose
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(yaw)
    const k = Math.max(1, 14 / (0.5 * view.scale)) // keep the marker visible when zoomed out
    ctx.scale(k, k)
    ctx.beginPath()
    ctx.roundRect(-0.28, -0.21, 0.56, 0.42, 0.08)
    ctx.fillStyle = '#ffffff'
    ctx.fill()
    ctx.lineWidth = 2 / (view.scale * k)
    ctx.strokeStyle = scenePalette.value.robotAccent
    ctx.stroke()
    ctx.beginPath()
    ctx.moveTo(0.22, 0)
    ctx.lineTo(-0.06, 0.13)
    ctx.lineTo(0.02, 0)
    ctx.lineTo(-0.06, -0.13)
    ctx.closePath()
    ctx.fillStyle = scenePalette.value.robotAccent
    ctx.fill()
    ctx.restore()
  }
  // Waypoints: dashed line in visiting order, numbered markers
  const wps = props.waypoints
  if (wps.length) {
    polyline(ctx, wps.map((p) => [p.x, p.y]), 'rgba(100, 116, 139, 0.7)', 1.5, [5, 5])
    wps.forEach((p, i) => waypoint(ctx, p, i + 1))
  }
  // Goal of the running task (cleared once it finishes)
  const g = s?.goal
  if (g && (g.state === 'pending' || g.state === 'active' || g.state === 'canceling')) {
    arrow(ctx, g.x, g.y, g.yaw, TOOL_COLOR.goal, g.state === 'canceling')
  }
  if (placing) arrow(ctx, placing.x, placing.y, placing.yaw, toolColor(placing.tool), false, true)
  else if (props.preview) {
    const { tool, pose: p } = props.preview
    arrow(ctx, p.x, p.y, p.yaw, toolColor(tool), false, true)
  }
}

function layer(ctx: CanvasRenderingContext2D, c: CostmapLayer | null, alpha: number) {
  if (!c) return
  ctx.save()
  ctx.globalAlpha = alpha
  ctx.translate(c.origin[0], c.origin[1])
  ctx.rotate(c.origin[2])
  ctx.translate(0, c.height * c.resolution)
  ctx.scale(1, -1)
  ctx.imageSmoothingEnabled = false
  ctx.drawImage(c.image, 0, 0, c.width * c.resolution, c.height * c.resolution)
  ctx.restore()
}

/** Numbered waypoint: disc with the number and a short heading tick (constant size on screen) */
function waypoint(ctx: CanvasRenderingContext2D, p: WaypointMark, n: number) {
  const u = 1 / view.scale
  const color = waypointColor(p.kind)
  const hollow = p.kind === 'draft' || p.kind === 'waiting'
  ctx.save()
  ctx.translate(p.x, p.y)
  ctx.rotate(p.yaw)
  ctx.beginPath()
  ctx.moveTo(9 * u, 0)
  ctx.lineTo(20 * u, 0)
  ctx.strokeStyle = color
  ctx.lineWidth = 2.5 * u
  ctx.stroke()
  ctx.rotate(-p.yaw)
  ctx.beginPath()
  ctx.arc(0, 0, 9 * u, 0, Math.PI * 2)
  ctx.fillStyle = hollow ? '#ffffff' : color
  ctx.fill()
  ctx.lineWidth = 2 * u
  ctx.stroke()
  // Text in screen orientation (the world transform flips y)
  ctx.scale(u, -u)
  ctx.fillStyle = hollow ? color : '#ffffff'
  ctx.font = '600 10px ui-monospace, monospace'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillText(String(n), 0, 0.5)
  ctx.restore()
}

/** Pose marker: ring at the position plus an arrow along the heading (constant size on screen) */
function arrow(ctx: CanvasRenderingContext2D, x: number, y: number, yaw: number, color: string, faded: boolean, draft = false) {
  const u = 1 / view.scale // one screen pixel in meters
  ctx.save()
  ctx.globalAlpha = faded ? 0.45 : 1
  ctx.translate(x, y)
  if (draft) {
    ctx.beginPath()
    ctx.arc(0, 0, 14 * u, 0, Math.PI * 2)
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 4 * u
    ctx.stroke()
    ctx.strokeStyle = color
    ctx.lineWidth = 2 * u
    ctx.setLineDash([3 * u, 3 * u])
    ctx.stroke()
    ctx.setLineDash([])
  }
  ctx.beginPath()
  ctx.arc(0, 0, 7 * u, 0, Math.PI * 2)
  ctx.fillStyle = '#ffffff'
  ctx.fill()
  ctx.lineWidth = 2.5 * u
  ctx.strokeStyle = color
  ctx.stroke()
  ctx.rotate(yaw)
  ctx.beginPath()
  ctx.moveTo(7 * u, 0)
  ctx.lineTo(30 * u, 0)
  ctx.stroke()
  ctx.beginPath()
  ctx.moveTo(36 * u, 0)
  ctx.lineTo(26 * u, 6 * u)
  ctx.lineTo(26 * u, -6 * u)
  ctx.closePath()
  ctx.fillStyle = color
  ctx.fill()
  ctx.restore()
}

/** 将浏览器事件的视觉像素换回画布的布局像素（兼容控制台界面缩放）。 */
function canvasPoint(e: MouseEvent) {
  const rect = canvas.value!.getBoundingClientRect()
  const { w, h } = size()
  return viewportPoint({ x: e.clientX, y: e.clientY }, rect, w, h)
}
function toWorld(p: { x: number; y: number }) {
  const { w, h } = size()
  return { x: view.cx + (p.x - w / 2) / view.scale, y: view.cy - (p.y - h / 2) / view.scale }
}

// ---------------- Pan & zoom, or placing a pose ----------------
let drag: { x: number; y: number; cx: number; cy: number } | null = null
function onDown(e: PointerEvent) {
  if (pointer !== null || !e.isPrimary || ![0, 1, 2].includes(e.button)) return
  const start = canvasPoint(e)
  if (props.tool !== 'pan' && e.button === 0) {
    const p = toWorld(start)
    if (!props.map || !props.image || !containsPoint(props.map.grid, p)) {
      emit('outside')
      return
    }
    defaultYaw = initialHeading(p, props.status?.pose, props.tool === 'goal')
    placing = { tool: props.tool, ...p, yaw: defaultYaw }
  } else {
    drag = { ...start, cx: view.cx, cy: view.cy }
  }
  pointer = e.pointerId
  canvas.value!.setPointerCapture(e.pointerId)
  request()
}
function onMove(e: PointerEvent) {
  if (e.pointerId !== pointer) return
  const p = canvasPoint(e)
  if (placing) {
    placing.yaw = headingFromDrag(placing, toWorld(p), view.scale, defaultYaw)
    request()
  } else if (drag) {
    view.cx = drag.cx - (p.x - drag.x) / view.scale
    view.cy = drag.cy + (p.y - drag.y) / view.scale
    autoFit = false
    request()
  }
}
function resetGesture() {
  pointer = null
  drag = null
  placing = null
  request()
}
function onUp(e: PointerEvent) {
  if (e.pointerId !== pointer) return
  const p = placing
  if (p && e.type === 'pointerup' && p.tool === props.tool) {
    const yaw = headingFromDrag(p, toWorld(canvasPoint(e)), view.scale, defaultYaw)
    emit('pick', p.tool, { x: p.x, y: p.y, yaw })
  }
  resetGesture()
}
function onWheel(e: WheelEvent) {
  if (pointer !== null) return
  const { w, h } = size()
  const p = canvasPoint(e)
  const { x, y } = toWorld(p)
  // Keep the point under the cursor fixed.
  const min = Math.min(1, view.scale)
  const max = Math.max(400, view.scale)
  view.scale = Math.min(max, Math.max(min, view.scale * Math.exp(-e.deltaY * 0.0015)))
  view.cx = x - (p.x - w / 2) / view.scale
  view.cy = y + (p.y - h / 2) / view.scale
  autoFit = false
  request()
}

watch(() => [props.map?.name, props.image] as const, ([name, image]) => {
  resetGesture()
  if (name && image) fit()
})
watch(() => props.tool, resetGesture)
watch(() => props.status, request)
watch(scenePalette, request)
watch(() => [props.waypoints, props.preview, props.costmaps.global, props.costmaps.local], request)

onMounted(() => {
  if (props.image) fit()
  resizeObs = new ResizeObserver(() => {
    if (autoFit && host.value?.clientWidth && host.value.clientHeight) fit()
    else request()
  })
  resizeObs.observe(host.value!)
})
onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  resizeObs?.disconnect()
})

defineExpose({ fit })
</script>

<template>
  <div ref="host" class="grid2d" :class="{ picking: tool !== 'pan' }">
    <canvas
      ref="canvas"
      @pointerdown="onDown"
      @pointermove="onMove"
      @pointerup="onUp"
      @pointercancel="onUp"
      @lostpointercapture="onUp"
      @contextmenu.prevent
      @wheel.prevent="onWheel"
      @dblclick="tool === 'pan' && fit()"
    />
  </div>
</template>

<style scoped>
.grid2d {
  position: absolute;
  inset: 0;
  cursor: grab;
}
.grid2d:active {
  cursor: grabbing;
}
.grid2d.picking,
.grid2d.picking:active {
  cursor: crosshair;
}
canvas {
  display: block;
  width: 100%;
  height: 100%;
  touch-action: none;
}
</style>
