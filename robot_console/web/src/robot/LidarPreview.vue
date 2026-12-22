<!-- 实时雷达扫描预览：移植自 desktop_app LidarPreview.tsx。雷达中心为原点，前方 +X 朝上。
     头部/画面高度/底部信息行与前视摄像头保持同样结构与尺寸，分屏时两张画面严格对齐。 -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { Odometer } from '@element-plus/icons-vue'
import { robotMessages } from './messages'
import type { RobotState } from './types'

const props = defineProps<{ robot: RobotState }>()
const { t } = useI18n({ useScope: 'local', messages: robotMessages })

const RADII = [0.5, 1, 2, 4, 8]
const host = ref<HTMLDivElement | null>(null)
const canvas = ref<HTMLCanvasElement | null>(null)
const size = reactive({ w: 1, h: 1 })
const radius = ref(2)
const pick = ref<{ x: number; y: number; ignored: boolean } | null>(null)
const now = ref(Date.now())
let observer: ResizeObserver | null = null
let timer: number | undefined

const frame = computed(() => props.robot.scanView ?? null)
const age = computed(() => (frame.value ? Math.max(0, now.value - frame.value.stampMs) : Infinity))
const fresh = computed(() => !!frame.value && props.robot.connected && props.robot.bridge === 'ready' &&
  props.robot.scan.fresh && age.value >= -100 && age.value <= 600)
const statusText = computed(() => !frame.value ? t('lidar.waiting') : !props.robot.connected ? t('lidar.disconnected')
  : age.value > 600 || props.robot.bridge !== 'ready' ? t('lidar.stale')
    : !props.robot.scan.fresh ? t('lidar.invalid')
      : t('lidar.live', { hz: props.robot.scan.hz.toFixed(1) }))
const scale = computed(() => Math.max(1, Math.min(size.w, size.h) - 44) / (2 * radius.value))
const nearest = computed(() => {
  const f = frame.value
  return f && f.nearestIndex != null ? f.points[f.nearestIndex] : null
})

function project(x: number, y: number): [number, number] {
  return [size.w / 2 - y * scale.value, size.h / 2 - x * scale.value]
}

function resetView() {
  radius.value = 2
  pick.value = null
}

function draw() {
  const el = canvas.value
  const ctx = el?.getContext('2d')
  if (!el || !ctx) return
  const dpr = window.devicePixelRatio || 1
  el.width = Math.max(1, Math.round(size.w * dpr))
  el.height = Math.max(1, Math.round(size.h * dpr))
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const cx = size.w / 2
  const cy = size.h / 2
  const s = scale.value
  ctx.clearRect(0, 0, size.w, size.h)
  ctx.font = '10px sans-serif'
  ctx.textAlign = 'center'
  for (let i = 1; i <= 4; i++) {
    const distance = (radius.value * i) / 4
    ctx.strokeStyle = '#344657'
    ctx.beginPath(); ctx.arc(cx, cy, distance * s, 0, Math.PI * 2); ctx.stroke()
    ctx.fillStyle = '#8499ac'
    ctx.fillText(`${distance.toFixed(distance < 1 ? 2 : 1)} m`, cx + 24, cy - distance * s + 11)
  }
  ctx.strokeStyle = '#344657'
  ctx.beginPath()
  ctx.moveTo(cx - radius.value * s, cy); ctx.lineTo(cx + radius.value * s, cy)
  ctx.moveTo(cx, cy - radius.value * s); ctx.lineTo(cx, cy + radius.value * s)
  ctx.stroke()
  ctx.fillStyle = '#b9cad8'
  ctx.fillText(t('lidar.forward'), cx, 14)
  ctx.fillText(t('lidar.back'), cx, size.h - 7)
  ctx.fillText(t('lidar.left'), 13, cy)
  ctx.fillText(t('lidar.right'), size.w - 13, cy)
  ctx.strokeStyle = '#ef7777'
  ctx.fillStyle = '#ef777718'
  ctx.beginPath(); ctx.arc(cx, cy, props.robot.limits.clearance * s, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
  const f = frame.value
  for (let index = 0; index < (f?.points.length ?? 0); index++) {
    const [x, y, ignored] = f!.points[index]
    if (Math.hypot(x, y) > radius.value) continue
    const px = cx - y * s
    const py = cy - x * s
    ctx.fillStyle = !fresh.value || ignored ? '#788897' : Math.hypot(x, y) < props.robot.limits.clearance ? '#ff7777' : '#4ed9db'
    ctx.lineWidth = 1
    if (ignored) {
      ctx.strokeStyle = '#788897'
      ctx.beginPath()
      ctx.moveTo(px - 3, py - 3); ctx.lineTo(px + 3, py + 3)
      ctx.moveTo(px - 3, py + 3); ctx.lineTo(px + 3, py - 3)
      ctx.stroke()
    } else {
      ctx.beginPath(); ctx.arc(px, py, 2, 0, Math.PI * 2); ctx.fill()
    }
    if (fresh.value && index === f!.nearestIndex) {
      ctx.strokeStyle = '#ffc366'
      ctx.lineWidth = 2
      ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.stroke()
      ctx.lineWidth = 1
    }
  }
  ctx.fillStyle = '#edf5fb'
  ctx.beginPath(); ctx.moveTo(cx, cy - 7); ctx.lineTo(cx - 5, cy + 5); ctx.lineTo(cx + 5, cy + 5); ctx.closePath(); ctx.fill()
  if (pick.value && Math.hypot(pick.value.x, pick.value.y) <= radius.value) {
    const [px, py] = project(pick.value.x, pick.value.y)
    ctx.strokeStyle = '#fff'
    ctx.strokeRect(px - 6, py - 6, 12, 12)
  }
}

function zoom(direction: number) {
  const index = RADII.indexOf(radius.value)
  radius.value = RADII[Math.max(0, Math.min(RADII.length - 1, index + direction))]
}

function onClick(event: MouseEvent) {
  const f = frame.value
  const el = canvas.value
  if (!fresh.value || !f || !el) return
  const rect = el.getBoundingClientRect()
  let best = 12
  let selected: { x: number; y: number; ignored: boolean } | null = null
  for (const [x, y, ignored] of f.points) {
    if (Math.hypot(x, y) > radius.value) continue
    const [px, py] = project(x, y)
    const distance = Math.hypot(event.clientX - rect.left - px, event.clientY - rect.top - py)
    if (distance < best) {
      best = distance
      selected = { x, y, ignored }
    }
  }
  pick.value = selected
}

watch([frame, size, radius, fresh, () => props.robot.limits.clearance, pick], draw, { deep: true })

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
  }
  timer = window.setInterval(() => (now.value = Date.now()), 200)
})
onBeforeUnmount(() => {
  observer?.disconnect()
  window.clearInterval(timer)
})
</script>

<template>
  <div class="lidar">
    <div class="lidar-head">
      <h4><el-icon :size="16"><Odometer /></el-icon>{{ t('control.lidarTitle') }}</h4>
      <div class="lidar-head-actions">
        <span class="lidar-status" :class="{ live: fresh }" role="status">{{ statusText }}</span>
        <label class="lidar-range">
          <span>{{ t('lidar.radius') }}</span>
          <el-select v-model="radius" size="small" style="width: 76px">
            <el-option v-for="v in RADII" :key="v" :label="`${v} m`" :value="v" />
          </el-select>
        </label>
        <button type="button" class="lidar-icon-btn" :title="t('lidar.reset')" :aria-label="t('lidar.reset')"
                @click="resetView">
          <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 12a9 9 0 1 0 3-6.7L3 8" /><path d="M3 3v5h5" />
          </svg>
        </button>
      </div>
    </div>
    <div ref="host" class="lidar-screen">
      <canvas
        ref="canvas" class="lidar-canvas" tabindex="0" :aria-label="t('lidar.label')"
        @wheel.prevent="zoom($event.deltaY > 0 ? 1 : -1)" @click="onClick"
      />
      <span v-if="frame && !fresh" class="lidar-stale">{{ t('lidar.lastFrame') }}</span>
    </div>
    <div class="lidar-foot">
      <span :title="t('lidar.nearest')">
        {{ t('lidar.nearest') }}
        <template v-if="fresh && nearest">
          {{ Math.hypot(nearest[0], nearest[1]).toFixed(2) }} m · {{ (Math.atan2(nearest[1], nearest[0]) * 180 / Math.PI).toFixed(1) }}°
        </template>
        <template v-else>—</template>
      </span>
      <span>{{ t('lidar.age', { s: frame ? (Math.max(0, age) / 1000).toFixed(1) : '—' }) }}</span>
      <span v-if="pick" class="lidar-pick">
        {{ t('lidar.picked', { d: Math.hypot(pick.x, pick.y).toFixed(2), a: (Math.atan2(pick.y, pick.x) * 180 / Math.PI).toFixed(1) }) }}{{ pick.ignored ? ` · ${t('lidar.ignored')}` : '' }}
      </span>
      <span v-else class="lidar-pick">{{ t('lidar.pickHint') }}</span>
    </div>
  </div>
</template>

<style scoped>
.lidar { display: flex; flex-direction: column; gap: 8px; min-width: 0; height: 100%; }
.lidar-head { height: 30px; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex: none; }
.lidar-head h4 { display: flex; align-items: center; gap: 6px; margin: 0; font-size: 13.5px; font-weight: 600; color: var(--ink); white-space: nowrap; }
.lidar-head-actions { display: flex; align-items: center; gap: 8px; min-width: 0; }
.lidar-status { font-size: 12px; color: var(--ink-3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lidar-status.live { color: var(--ok); }
.lidar-range { display: flex; align-items: center; gap: 5px; font-size: 12px; color: var(--ink-2); white-space: nowrap; }
.lidar-icon-btn {
  width: 26px; height: 26px; padding: 0; border-radius: 8px; border: 1px solid var(--hairline);
  background: rgba(var(--paper-rgb), 0.65); color: var(--ink-2); display: grid; place-items: center;
  cursor: pointer; flex: none; transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.lidar-icon-btn:hover { border-color: var(--accent); color: var(--accent); background: rgba(var(--accent-rgb), 0.08); }
.lidar-icon-btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.lidar-screen {
  position: relative; height: var(--observe-screen-height, 320px); border-radius: 12px; overflow: hidden; flex: none;
  background: radial-gradient(circle at 50% 50%, #20303f, #0f1720 80%);
}
.lidar-canvas { width: 100%; height: 100%; display: block; outline: none; cursor: crosshair; }
.lidar-stale {
  position: absolute; right: 8px; top: 8px; padding: 2px 8px; border-radius: 6px;
  font-size: 11px; color: #fde68a; background: rgba(0, 0, 0, 0.45);
}
.lidar-foot {
  min-height: 34px; display: flex; flex-wrap: nowrap; align-items: center; gap: 4px 14px;
  font-size: 12px; color: var(--ink-3); flex: none; white-space: nowrap; overflow: hidden;
}
.lidar-foot > span { overflow: hidden; text-overflow: ellipsis; }
.lidar-pick { margin-left: auto; }
</style>
