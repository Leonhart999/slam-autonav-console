<!-- 前视摄像头预览（移植自 desktop_app CameraPreview.tsx）：
     后端通过 fishos fanmao_camera.node 的本地 Unix socket 取 MJPEG，并在 /api/robot/camera/stream 代理成浏览器可播放的流。
     状态（会话、连接中/实时/中断/错误、FPS、最近一帧时间）随 /ws 的 robot 状态推送。
     头部复刻原界面：预览状态 + 物体识别开关 + 识别设置 + 放大/还原操作区。 -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Refresh, VideoCamera, VideoPlay } from '@element-plus/icons-vue'
import { fishosError, robotApi } from './api'
import { robotMessages } from './messages'
import { useRobotStore } from './store'

const props = withDefaults(defineProps<{ expanded?: boolean }>(), { expanded: false })
const emit = defineEmits<{ 'toggle-expand': [] }>()
const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const camera = computed(() => store.camera)
const ip = computed(() => camera.value.ip || robot.value.config?.cameraIp || '')

const busy = ref(false)
const action = ref<'' | 'start' | 'stop' | 'reconnect'>('')
const error = ref('')
const imgError = ref(false)
const now = ref(Date.now())
let timer: number | undefined

// ---------------- 识别设置（复刻原界面；识别后端尚未接入，仅保存到本机） ----------------
type VisionDevice = 'auto' | 'cpu' | 'gpu'
const VISION_KEY = 'slam.vision.settings'
const VISION_CATEGORIES = ['person', 'chair', 'dining', 'sofa', 'bottle', 'cat', 'dog'] as const
const vision = reactive<{ threshold: number; category: string; device: VisionDevice; autoNav: boolean }>({
  threshold: 0.4, category: '', device: 'auto',
  autoNav: localStorage.getItem('fanmao.vision.auto') === 'true',
})
try {
  const saved = JSON.parse(localStorage.getItem(VISION_KEY) || 'null') as Partial<typeof vision> | null
  if (saved) {
    if (typeof saved.threshold === 'number' && saved.threshold >= 0.15 && saved.threshold <= 0.9) vision.threshold = saved.threshold
    if (typeof saved.category === 'string') vision.category = saved.category
    if (saved.device === 'auto' || saved.device === 'cpu' || saved.device === 'gpu') vision.device = saved.device
  }
} catch { /* 无效的本机设置忽略 */ }
watch(vision, (value) => {
  try {
    localStorage.setItem(VISION_KEY, JSON.stringify({ threshold: value.threshold, category: value.category, device: value.device }))
    localStorage.setItem('fanmao.vision.auto', String(value.autoNav))
  } catch { /* ignore */ }
})
const settingsOpen = ref(false)
const settingsPanel = ref<HTMLElement | null>(null)
const settingsButton = ref<HTMLButtonElement | null>(null)

function closeOnOutside(event: PointerEvent) {
  const target = event.target as Node | null
  if (target && (settingsPanel.value?.contains(target) || settingsButton.value?.contains(target))) return
  settingsOpen.value = false
}
function closeOnEscape(event: KeyboardEvent) {
  if (event.key !== 'Escape') return
  settingsOpen.value = false
  settingsButton.value?.focus()
}
watch(settingsOpen, (open) => {
  if (open) {
    document.addEventListener('pointerdown', closeOnOutside)
    document.addEventListener('keydown', closeOnEscape)
  } else {
    document.removeEventListener('pointerdown', closeOnOutside)
    document.removeEventListener('keydown', closeOnEscape)
  }
})
onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', closeOnOutside)
  document.removeEventListener('keydown', closeOnEscape)
})
function toggleVision() {
  ElMessage.info(t('camera.visionUnavailable'))
}

const active = computed(() => camera.value.status === 'connecting' || camera.value.status === 'live')
const stale = computed(() =>
  camera.value.status === 'interrupted' ||
  (camera.value.status === 'live' && camera.value.lastFrameAt != null && now.value - camera.value.lastFrameAt > 2000))
const badgeText = computed(() => stale.value ? t('camera.badge.interrupted') : t(`camera.badge.${camera.value.status}`))
const streamUrl = computed(() => active.value
  ? `/api/robot/camera/stream?session=${camera.value.session}` : '')
const showPlaceholder = computed(() => !(camera.value.status === 'live' && !stale.value && !imgError.value))
const placeholderTitle = computed(() => {
  if (error.value) return error.value
  if (stale.value) return t('camera.badge.interrupted')
  const status = camera.value.status
  if (status === 'error') return camera.value.message || t('camera.badge.error')
  if (status === 'connecting') return camera.value.message || t('camera.badge.connecting')
  if (!ip.value) return t('camera.notFound')
  return t('camera.ready')
})
const placeholderSub = computed(() => {
  if (stale.value) return t('camera.staleHint')
  if (!ip.value) return t('camera.notFoundHint')
  if (camera.value.status === 'connecting') return t('camera.connectingHint')
  return t('camera.readyHint')
})

async function startPreview() {
  if (!ip.value) return
  action.value = active.value || camera.value.status === 'error' || camera.value.status === 'interrupted'
    ? 'reconnect' : 'start'
  busy.value = true
  error.value = ''
  imgError.value = false
  try {
    const next = await robotApi.startCamera(ip.value)
    store.setCamera(next)
  } catch (e) {
    error.value = fishosError(e) ?? (e instanceof Error ? e.message : String(e))
  } finally {
    busy.value = false
    action.value = ''
  }
}

async function stopPreview() {
  action.value = 'stop'
  busy.value = true
  error.value = ''
  imgError.value = false
  try {
    store.setCamera(await robotApi.stopCamera())
  } catch (e) {
    error.value = fishosError(e) ?? (e instanceof Error ? e.message : String(e))
  } finally {
    busy.value = false
    action.value = ''
  }
}

function onImgError() {
  if (!active.value) return
  imgError.value = true
  error.value = t('camera.streamFailed')
}

onMounted(async () => {
  timer = window.setInterval(() => (now.value = Date.now()), 250)
  try {
    store.setCamera(await robotApi.cameraState())
  } catch {
    /* 后端暂时不可用时保留仓库里的状态 */
  }
})

onBeforeUnmount(() => {
  window.clearInterval(timer)
  // 与桌面端 CameraPreview 一致：离开页面释放摄像头预览使用权
  if (active.value) void robotApi.stopCamera().catch(() => {})
})
</script>

<template>
  <section class="camera-panel" :aria-label="t('camera.title')">
    <div class="cam-head">
      <h4><el-icon :size="16"><VideoCamera /></el-icon>{{ t('camera.title') }}</h4>
      <div class="cam-head-actions">
        <span class="cam-badge" :class="{ live: camera.status === 'live' && !stale }" role="status">{{ badgeText }}</span>
        <button type="button" class="cam-icon-btn" :title="t('camera.visionToggle')" :aria-label="t('camera.visionToggle')"
                @click="toggleVision">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 7V5a2 2 0 0 1 2-2h2" /><path d="M17 3h2a2 2 0 0 1 2 2v2" />
            <path d="M21 17v2a2 2 0 0 1-2 2h-2" /><path d="M7 21H5a2 2 0 0 1-2-2v-2" />
            <circle cx="12" cy="12" r="1" />
            <path d="M18.94 12.33a1 1 0 0 0 0-.66 7.5 7.5 0 0 0-13.88 0 1 1 0 0 0 0 .66 7.5 7.5 0 0 0 13.88 0" />
          </svg>
        </button>
        <button ref="settingsButton" type="button" class="cam-icon-btn" :class="{ on: settingsOpen }"
                :title="t('camera.visionSettings')" :aria-label="t('camera.visionSettings')" :aria-expanded="settingsOpen"
                @click="settingsOpen = !settingsOpen">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M20 7h-9" /><path d="M14 17H5" /><circle cx="17" cy="17" r="3" /><circle cx="7" cy="7" r="3" />
          </svg>
        </button>
        <button type="button" class="cam-icon-btn" :title="props.expanded ? t('camera.collapse') : t('camera.expand')"
                :aria-label="props.expanded ? t('camera.collapse') : t('camera.expand')" :aria-pressed="props.expanded"
                @click="emit('toggle-expand')">
          <svg v-if="props.expanded" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor"
               stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M8 3v3a2 2 0 0 1-2 2H3" /><path d="M21 8h-3a2 2 0 0 1-2-2V3" />
            <path d="M3 16h3a2 2 0 0 1 2 2v3" /><path d="M16 21v-3a2 2 0 0 1 2-2h3" />
          </svg>
          <svg v-else viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor"
               stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M8 3H5a2 2 0 0 0-2 2v3" /><path d="M21 8V5a2 2 0 0 0-2-2h-3" />
            <path d="M3 16v3a2 2 0 0 0 2 2h3" /><path d="M16 21h3a2 2 0 0 0 2-2v-3" />
          </svg>
        </button>
      </div>
    </div>

    <div v-if="settingsOpen" ref="settingsPanel" class="vision-settings" role="dialog" :aria-label="t('vision.title')">
      <div class="vs-head">
        <strong>{{ t('vision.title') }}</strong>
        <button type="button" class="vs-close" :aria-label="t('vision.close')" :title="t('vision.close')"
                @click="settingsOpen = false; settingsButton?.focus()">✕</button>
      </div>
      <label class="vs-row">
        <span>{{ t('vision.confidence') }}</span>
        <span class="vs-range">
          <input v-model.number="vision.threshold" type="range" min="0.15" max="0.9" step="0.05" />
          <b class="mono">{{ (vision.threshold * 100).toFixed(0) }}%</b>
        </span>
      </label>
      <label class="vs-row">
        <span>{{ t('vision.category') }}</span>
        <select v-model="vision.category">
          <option value="">{{ t('vision.categoryAll') }}</option>
          <option v-for="key in VISION_CATEGORIES" :key="key" :value="key">{{ t(`vision.categories.${key}`) }}</option>
        </select>
      </label>
      <label class="vs-row">
        <span>{{ t('vision.device') }}</span>
        <select v-model="vision.device">
          <option value="auto">{{ t('vision.deviceAuto') }}</option>
          <option value="gpu">{{ t('vision.deviceGpu') }}</option>
          <option value="cpu">{{ t('vision.deviceCpu') }}</option>
        </select>
      </label>
      <label class="vs-check">
        <input v-model="vision.autoNav" type="checkbox" />{{ t('vision.autoNav') }}
      </label>
      <p class="vs-note">{{ t('vision.note') }}</p>
      <p class="vs-note muted">{{ t('vision.unavailableNote') }}</p>
    </div>

    <div class="cam-screen">
      <img
        v-if="active && !imgError" :key="`${camera.session}`" :src="streamUrl" class="cam-image"
        :alt="t('camera.alt')" @error="onImgError"
      />
      <div v-if="showPlaceholder" class="cam-placeholder" :class="{ over: active || camera.lastFrameAt != null }" role="status">
        <el-icon :size="34"><VideoCamera /></el-icon>
        <strong>{{ placeholderTitle }}</strong>
        <span>{{ placeholderSub }}</span>
      </div>
    </div>
    <div class="cam-foot">
      <div class="cam-metrics" :title="`${camera.ip || ip || t('camera.waitingIp')}`">
        <span>{{ camera.ip || ip || t('camera.waitingIp') }}</span>
        <span>{{ t('camera.fps', { n: camera.status === 'live' && !stale ? camera.fps : '—' }) }}</span>
        <span>
          {{ camera.lastFrameAt
            ? t('camera.lastFrame', { s: Math.max(0, (now - camera.lastFrameAt) / 1000).toFixed(1) })
            : t('camera.noFrame') }}
        </span>
      </div>
      <div class="cam-actions">
        <el-button v-if="active" :loading="busy && action === 'stop'" :disabled="busy" @click="stopPreview">
          {{ t('camera.stop') }}
        </el-button>
        <el-button v-else type="primary" :icon="VideoPlay" :loading="busy && action === 'start'"
                   :disabled="busy || !ip" @click="startPreview">
          {{ t('camera.start') }}
        </el-button>
        <el-button :icon="Refresh" :loading="busy && action === 'reconnect'" :disabled="busy || !ip" @click="startPreview">
          {{ t('camera.reconnect') }}
        </el-button>
      </div>
    </div>
    <p v-if="error && camera.status !== 'error'" class="cam-error" role="alert">{{ error }}</p>
  </section>
</template>

<style scoped>
.camera-panel { position: relative; display: flex; flex-direction: column; gap: 8px; min-width: 0; height: 100%; }
.cam-head { height: 30px; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex: none; }
.cam-head h4 { display: flex; align-items: center; gap: 6px; margin: 0; font-size: 13.5px; font-weight: 600; color: var(--ink); white-space: nowrap; }
.cam-head-actions { display: flex; align-items: center; gap: 5px; min-width: 0; }
.cam-badge {
  padding: 2px 9px; border-radius: 999px; font-size: 11.5px; color: var(--ink-3);
  background: rgba(var(--tint-rgb), 0.08); white-space: nowrap; margin-right: 2px;
}
.cam-badge.live { color: var(--ok); background: color-mix(in srgb, var(--ok) 12%, transparent); }
.cam-icon-btn {
  width: 26px; height: 26px; padding: 0; border-radius: 8px; border: 1px solid var(--hairline);
  background: rgba(var(--paper-rgb), 0.65); color: var(--ink-2); display: grid; place-items: center;
  cursor: pointer; flex: none; transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.cam-icon-btn:hover, .cam-icon-btn.on { border-color: var(--accent); color: var(--accent); background: rgba(var(--accent-rgb), 0.08); }
.cam-icon-btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.vision-settings {
  position: absolute; top: 36px; right: 0; z-index: 20; width: 286px; max-width: calc(100% - 8px);
  padding: 12px 14px; border-radius: 14px; background: var(--drawer-bg); backdrop-filter: var(--blur);
  -webkit-backdrop-filter: var(--blur); border: 1px solid var(--glass-edge); box-shadow: var(--shadow);
  display: flex; flex-direction: column; gap: 9px; font-size: 12px; color: var(--ink-2);
}
.vs-head { display: flex; align-items: center; justify-content: space-between; color: var(--ink); }
.vs-close { border: none; background: transparent; color: var(--ink-3); cursor: pointer; font-size: 13px; padding: 2px 4px; border-radius: 6px; }
.vs-close:hover { background: var(--hairline); color: var(--ink); }
.vs-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.vs-row > span:first-child { white-space: nowrap; }
.vs-range { display: flex; align-items: center; gap: 8px; flex: 1; justify-content: flex-end; }
.vs-range input { flex: 1; max-width: 130px; accent-color: var(--accent); }
.vs-row select {
  flex: 1; max-width: 168px; height: 28px; border-radius: 8px; border: 1px solid var(--hairline);
  background: var(--paper); color: var(--ink); font: inherit; font-size: 12px; padding: 0 6px;
}
.vs-check { display: flex; align-items: center; gap: 7px; cursor: pointer; }
.vs-check input { accent-color: var(--accent); }
.vs-note { margin: 0; font-size: 11.5px; line-height: 1.55; color: var(--ink-3); }
.vs-note.muted { color: var(--warn); }
.cam-screen {
  position: relative; height: var(--observe-screen-height, 320px); border-radius: 12px; overflow: hidden; flex: none;
  background: radial-gradient(circle at 50% 45%, #1c2a38, #0f1720 85%);
  display: flex; align-items: center; justify-content: center;
}
.cam-image { width: 100%; height: 100%; object-fit: contain; background: #0b1219; }
.cam-image.stale { opacity: 0.55; }
.cam-placeholder {
  position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 8px; padding: 20px; text-align: center; color: #cbd5e1;
}
.cam-placeholder.over { background: rgba(8, 13, 24, 0.72); backdrop-filter: blur(2px); }
.cam-placeholder strong { font-size: 14px; font-weight: 600; max-width: 90%; word-break: break-word; }
.cam-placeholder span { font-size: 12px; line-height: 1.6; color: #94a3b8; max-width: 92%; }
.cam-foot { min-height: 34px; display: flex; flex-wrap: nowrap; align-items: center; justify-content: space-between; gap: 8px; flex: none; }
.cam-metrics { display: flex; flex-wrap: nowrap; align-items: center; gap: 3px 12px; font-size: 12px; color: var(--ink-3); min-width: 0; overflow: hidden; white-space: nowrap; }
.cam-metrics span { overflow: hidden; text-overflow: ellipsis; }
.cam-metrics span:first-child { color: var(--ink-2); font-weight: 500; flex: none; }
.cam-actions { display: flex; align-items: center; gap: 8px; flex: none; }
.cam-actions :deep(.el-button) { height: 30px; padding: 0 11px; }
.cam-actions :deep(.el-button + .el-button) { margin-left: 0; }
.cam-error { margin: 0; font-size: 12px; color: var(--bad); }
</style>
