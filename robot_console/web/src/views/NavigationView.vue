<!-- 2D-first navigation workspace with optional 3D context. Navigation and waypoint editing use the 2D map. -->
<script setup lang="ts">
import { Aim, Operation } from '@element-plus/icons-vue'
import { computed, onBeforeUnmount, onMounted, reactive, ref, shallowRef, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import { useMapAssets } from '@/navigation/useMapAssets'
import { useCostmaps } from '@/navigation/useCostmaps'
import { useQuery } from '@/composables/useQuery'
import { errorText } from '@/messages'
import { pick as pickText } from '@/i18n'
import { useStatusStore } from '@/stores/status'
import type {
  MappingPreset,
  MapTool, NavGoalState, NavMap, NavMission, NavStatus, NavTarget, PickedPose, StackState, WaypointMark,
} from '@/types'
import type { NavLocalizer } from '@/evaluation/navBatch'
import type { ViewMode } from '@/mapping/stream'
import NavGrid2D from '@/components/NavGrid2D.vue'
import NavScene3D from '@/components/NavScene3D.vue'
import NavigationImportDialog from '@/components/NavigationImportDialog.vue'
import InfoTip from '@/components/InfoTip.vue'
import WaypointPanel from '@/components/WaypointPanel.vue'
import MapScenePanel from '@/components/MapScenePanel.vue'

type TagType = 'success' | 'warning' | 'danger' | 'info' | 'primary'

const { t } = useI18n()
const store = useStatusStore()

// ---------------- Saved preferences ----------------
const PREF_KEY = 'robot_console.navigation_view'
const saved = (() => {
  try {
    return JSON.parse(localStorage.getItem(PREF_KEY) ?? '{}') ?? {}
  } catch {
    return {}
  }
})()
// ?map=<name>, ?model=cloud|solid and ?view=follow|free|top in the address override the saved choice
const route = useRoute()
const qMap = typeof route.query.map === 'string' ? route.query.map : null
const qModel = route.query.model === 'solid' || route.query.model === 'cloud' ? route.query.model : null
const chosen = ref<string>(qMap ?? (typeof saved.map === 'string' ? saved.map : ''))
const showCloud = ref<boolean>(saved.cloud !== false)
const showGrid = ref<boolean>(saved.grid !== false)
const model3d = ref<'cloud' | 'solid'>(qModel ?? (saved.model === 'solid' ? 'solid' : 'cloud'))
// The 2D map is the primary navigation surface. Split view remains available when 3D context is needed.
const VIEW_LAYOUTS = ['2d', 'split', '3d'] as const
type ViewLayout = typeof VIEW_LAYOUTS[number]
const VIEW_MODES: ViewMode[] = ['follow', 'free', 'top']
const qView = VIEW_MODES.find(m => m === route.query.view)
const viewLayout = ref<ViewLayout>(qModel || qView ? '3d' : saved.layout === 'split' || saved.layout === '3d' ? saved.layout : '2d')
const sideCollapsed = ref(saved.sideCollapsed === true)
const view3d = ref<ViewMode>(qView ?? (VIEW_MODES.includes(saved.view) ? saved.view : 'free'))
const showCost = reactive({ global: saved.costGlobal === true, local: saved.costLocal !== false })
const variant = ref<string>(typeof saved.variant === 'string' ? saved.variant : '')
const localizer = ref<NavLocalizer>(saved.localizer === 'gt' ? 'gt' : 'amcl')
const navBatchRunning = ref(false)
watch([chosen, showCloud, showGrid, model3d, viewLayout, sideCollapsed, view3d, () => showCost.global, () => showCost.local, variant, localizer], () => {
  try {
    localStorage.setItem(
      PREF_KEY,
      JSON.stringify({
        map: chosen.value, cloud: showCloud.value, grid: showGrid.value, model: model3d.value,
        layout: viewLayout.value, sideCollapsed: sideCollapsed.value, view: view3d.value,
        costGlobal: showCost.global, costLocal: showCost.local, variant: variant.value, localizer: localizer.value,
      }),
    )
  } catch {
    // Storage disabled: preferences are just not remembered
  }
})

// ---------------- Map list ----------------
const maps = ref<NavMap[]>([])
const mapQuery = useQuery()
const mapsError = mapQuery.error
async function loadMaps() { await mapQuery.run(signal => api.navigationMaps(signal), value => { maps.value = value }) }

// ---------------- Nav2 parameter variants (nav2_params_<variant>.yaml) ----------------
const variants = ref<string[]>([])
async function loadVariants() {
  try {
    const r = await api.navigationVariants()
    variants.value = r.variants
    if (!r.variants.includes(variant.value)) variant.value = r.default
  } catch {
    // Older backend: start without choosing (its default)
  }
}

// ---------------- Status polling ----------------
const nav = shallowRef<NavStatus | null>(null)
const statusQuery = useQuery()
const statusError = statusQuery.error
const statusFresh = ref(false)
let pollTimer = 0
let alive = true
async function poll() {
  if (!document.hidden) {
    await statusQuery.run(signal => api.navigationStatus(signal), value => { nav.value = value })
    statusFresh.value = !statusQuery.error.value
  }
  if (alive) pollTimer = window.setTimeout(poll, 300)
}

onMounted(() => {
  loadMaps()
  loadPresets()
  loadVariants()
  poll()
})
onBeforeUnmount(() => {
  alive = false
  clearTimeout(pollTimer)
})
watch(
  () => store.connected,
  (c) => {
    if (c) {
      loadMaps()
      loadPresets()
      loadVariants()
    }
  },
)

// ---------------- Active / selected map ----------------
const state = computed<StackState>(() => nav.value?.state ?? 'idle')
const active = computed(() => state.value === 'running' || state.value === 'stopping')
// While navigation runs, the view must show the map Nav2 actually loaded
const effectiveName = computed(() => {
  if (active.value && nav.value?.map) return nav.value.map
  if (maps.value.some((m) => m.name === chosen.value)) return chosen.value
  return maps.value[0]?.name ?? ''
})
const effectiveMap = computed(() => maps.value.find((m) => m.name === effectiveName.value) ?? null)
const selectValue = computed({
  get: () => effectiveName.value,
  set: (v: string) => {
    if (!active.value && !busy.value && !navBatchRunning.value) chosen.value = v
  },
})

const { image, cloud, solid, loadingAssets, assetError } = useMapAssets(effectiveMap)

// ---------------- Simulation switch (independent of the mapping page) ----------------
// There is only one Gazebo. Starting it here uses the scene recorded in the map, so the robot spawns at the
// map origin, which is AMCL's default initial pose.
const simInfo = computed(() => nav.value?.sim ?? null)
const simState = computed<StackState>(() => simInfo.value?.state ?? 'idle')
const simJob = computed(() => simInfo.value?.job ?? 'idle')
const simBusy = ref(false)
const mapScene = computed(() => effectiveMap.value?.preset ?? null)
// Scene labels from the presets (a scene generated from a map is named after the map, which is long: it is shown
// as a short "generated from the map" label, the full name stays in the tooltip)
const presetList = ref<MappingPreset[]>([])
async function loadPresets() {
  try {
    presetList.value = await api.mappingPresets()
  } catch {
    // keep the raw names
  }
}
function sceneLabel(name: string | null | undefined): string {
  if (!name) return '—'
  const m = effectiveMap.value
  if (m?.scene_source === 'generated' && m.preset === name) return t('navigation.mapScene.short.generated')
  const p = presetList.value.find((x) => x.name === name)
  return p ? pickText(p.label) : name
}
const simSceneName = computed(() => (simState.value === 'running' ? nav.value?.sim_preset : mapScene.value) ?? null)
// Simulation started from another page: the robot may have left its spawn point
const simForeign = computed(() => simState.value === 'running' && simInfo.value?.origin !== 'navigation')
const simSwitchBlock = computed(() => {
  if (!store.connected) return t('navigation.block.offline')
  if (active.value) return t('navigation.sim.stopNavFirst')
  if (!effectiveMap.value) return t('navigation.block.noMap')
  if (!mapScene.value && simState.value !== 'running') return t('navigation.sim.noScene')
  return ''
})
const simOn = computed({
  get: () => simState.value === 'running' || simState.value === 'stopping' || simJob.value === 'restarting',
  set: (on: boolean) => {
    void toggleSim(on)
  },
})
async function toggleSim(on: boolean) {
  const m = effectiveMap.value
  simBusy.value = true
  try {
    if (on && m) {
      await api.startNavSim(m.name)
      ElMessage.success(t('navigation.sim.started', { scene: m.preset ?? '' }))
    } else if (!on) {
      await api.stopNavSim()
    }
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    simBusy.value = false
  }
}
async function restartSim() {
  const m = effectiveMap.value
  if (!m) return
  simBusy.value = true
  try {
    await api.restartNavSim(m.name)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    simBusy.value = false
  }
}

// ---------------- Start / stop ----------------
const busy = ref(false)
const simRunning = computed(() => !!nav.value?.sim_running)
const sceneMismatch = computed(() => {
  const m = effectiveMap.value
  const sim = nav.value?.sim_preset
  return !active.value && !!m?.preset && !!sim && simRunning.value && m.preset !== sim
})
const startBlock = computed(() => {
  if (!store.connected) return t('navigation.block.offline')
  if (!effectiveMap.value) return t('navigation.block.noMap')
  if (!simRunning.value) return t('navigation.block.noSim')
  if (sceneMismatch.value) {
    return t('navigation.block.scene', { map: effectiveMap.value!.preset!, sim: nav.value!.sim_preset! })
  }
  return ''
})

async function start() {
  const m = effectiveMap.value
  if (!m) return
  busy.value = true
  try {
    await api.startNavigation(m.name, variant.value || undefined, localizer.value)
    ElMessage.success(t('navigation.started', { name: m.name }))
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}
async function stop() {
  busy.value = true
  try {
    await api.stopNavigation()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}

// ---------------- Display helpers ----------------
const STATE_TAG: Record<StackState, TagType> = { idle: 'info', running: 'success', stopping: 'warning', exited: 'info' }
const running = computed(() => state.value === 'running')
const localization = computed(() => {
  const s = nav.value
  if (!running.value || !s) return { type: 'info' as TagType, text: t('navigation.loc.idle') }
  if (s.tf_ok) return { type: 'success' as TagType, text: t('navigation.loc.ok', { age: (s.age ?? 0).toFixed(1) }) }
  return { type: 'warning' as TagType, text: t('navigation.loc.waiting') }
})
const nav2Ready = computed(() => running.value && !!nav.value?.ready)
const sizeText = computed(() => {
  const g = effectiveMap.value?.grid
  return g ? `${(g.width * g.resolution).toFixed(1)} × ${(g.height * g.resolution).toFixed(1)} m` : '—'
})
const poseText = computed(() => {
  const p = nav.value?.pose
  if (!p) return null
  return { x: p.x.toFixed(2), y: p.y.toFixed(2), yaw: ((p.yaw * 180) / Math.PI).toFixed(0) }
})
const counts = computed(() => ({
  scan: nav.value?.scan.length ?? 0,
  global: nav.value?.global_path.length ?? 0,
  local: nav.value?.local_path.length ?? 0,
}))

// Both models exist -> user may switch; otherwise show whichever exists
const canSwitchModel = computed(() => !!cloud.value && !!solid.value)
const shownModel = computed<'cloud' | 'solid'>(() => {
  if (canSwitchModel.value) return model3d.value
  return solid.value && !cloud.value ? 'solid' : 'cloud'
})

// ---------------- Initial pose, goal, cancel (3b) ----------------
const tool = ref<MapTool>('pan')
const sending = ref(false)
const pickPreview = ref<{ tool: 'goal' | 'pose'; pose: PickedPose; target: NavTarget } | null>(null)
const pickOutside = ref(false)
const pickHint = computed(() => {
  if (pickOutside.value) return t('navigation.goal.outside')
  if (pickPreview.value) return t(`navigation.goal.preview.${pickPreview.value.tool}`)
  return tool.value === 'pan' ? '' : t(`navigation.goal.how.${tool.value}`)
})

const target = computed<NavTarget | null>(() => {
  const s = nav.value
  return s?.state === 'running' && s.map && s.instance ? { map: s.map, instance: s.instance } : null
})

const goal = computed(() => nav.value?.goal ?? null)
const goalActive = computed(() => !!goal.value && ['pending', 'active', 'canceling'].includes(goal.value.state))
const canPick = computed(() => store.connected && statusFresh.value && !!image.value && running.value
  && !!target.value && target.value.map === effectiveName.value && !navBatchRunning.value && !busy.value)
const canPose = computed(() => canPick.value && nav.value?.localizer !== 'gt')
const canGoal = computed(() => canPick.value && !!nav.value?.tf_ok && nav2Ready.value)
const goalUnavailable = computed(() => {
  if (!store.connected) return t('navigation.block.offline')
  if (statusError.value) return statusError.value
  if (busy.value) return t('navigation.goal.switching')
  if (!running.value) return t('navigation.goal.needNav')
  if (!image.value) return t('navigation.goal.needGrid')
  if (navBatchRunning.value) return t('navigation.goal.batchBusy')
  if (!nav.value?.tf_ok) return t('navigation.goal.needLoc')
  return t('navigation.goal.needReady')
})
const mission = computed<NavMission | null>(() => nav.value?.mission ?? null)
const missionRunning = computed(() => mission.value?.state === 'running')
const canPickWaypoints = computed(() => !!effectiveMap.value && !!image.value && !navBatchRunning.value && !missionRunning.value)

function canUseTool(kind: Exclude<MapTool, 'pan'>) {
  return kind === 'goal' ? canGoal.value : kind === 'pose' ? canPose.value : canPickWaypoints.value
}
function endPick() {
  tool.value = 'pan'
  pickPreview.value = null
  pickOutside.value = false
}
function toggleTool(next: Exclude<MapTool, 'pan'>) {
  if (sending.value || !canUseTool(next)) return
  const wasSelected = tool.value === next
  endPick()
  if (wasSelected) return
  if (viewLayout.value === '3d') viewLayout.value = '2d'
  tool.value = next
}
function changeLayout(next: ViewLayout) {
  if (next === '3d') endPick()
  viewLayout.value = next
}
watch([effectiveName, () => target.value?.instance], endPick, { flush: 'sync' })
watch(() => tool.value === 'pan' || canUseTool(tool.value), (allowed) => {
  if (!allowed) endPick()
})
function onKey(e: KeyboardEvent) {
  if (e.defaultPrevented || e.key !== 'Escape' || tool.value === 'pan' || sending.value || importOpen.value) return
  endPick()
}
onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))

function onPick(kind: Exclude<MapTool, 'pan'>, p: PickedPose) {
  if (kind !== tool.value || sending.value || !canUseTool(kind)) return
  pickOutside.value = false
  if (kind === 'waypoint') {
    // Adding a waypoint edits the local draft only; the mission still needs its own start command.
    waypoints.value = [...waypoints.value, p]
    return
  }
  if (target.value) pickPreview.value = { tool: kind, pose: p, target: target.value }
}

function onOutside() {
  if (sending.value) return
  pickPreview.value = null
  pickOutside.value = true
}

async function confirmPick() {
  const draft = pickPreview.value
  if (!draft || sending.value || pickOutside.value || !canUseTool(draft.tool)) return
  sending.value = true
  try {
    const p = draft.pose
    if (draft.tool === 'pose') {
      await api.setInitialPose(p, draft.target)
      ElMessage.success(t('navigation.goal.poseSet', { x: p.x.toFixed(2), y: p.y.toFixed(2) }))
    } else if (draft.tool === 'goal') {
      await api.sendGoal(p, draft.target)
    }
    if (pickPreview.value === draft) endPick()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    sending.value = false
  }
}

async function cancelGoal() {
  sending.value = true
  try {
    await api.cancelGoal()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    sending.value = false
  }
}

// ---------------- Speed multiplier ----------------
// Local value follows the backend except while the user is dragging / the request is in flight
const speedInfo = computed(() => nav.value?.speed ?? null)
const speedScale = ref(1)
const speedBusy = ref(false)
let speedDragging = false
watch(
  () => speedInfo.value?.scale,
  (k) => {
    if (k != null && !speedDragging && !speedBusy.value) speedScale.value = k
  },
  { immediate: true },
)
const speedPreview = computed(() => {
  const s = speedInfo.value
  if (!s?.max_v) return null
  // Linear speed limit = 1x speed x multiplier (same formula as the backend)
  return { v: ((s.max_v / s.scale) * speedScale.value).toFixed(2) }
})
// Line under the slider: the resulting speed limit, and whether/when the multiplier takes effect
const speedNote = computed(() => {
  const s = speedInfo.value
  const parts: string[] = []
  if (speedPreview.value) parts.push(t('navigation.speed.limit', { v: speedPreview.value.v }))
  if (running.value && s && !s.applied && !s.error) parts.push(t('navigation.speed.applying'))
  else if (!running.value) parts.push(t('navigation.speed.later'))
  return parts.join(' · ')
})
function onSpeedInput() {
  speedDragging = true
}
async function onSpeedChange(k: number) {
  speedDragging = false
  speedBusy.value = true
  try {
    await api.setNavSpeed(k)
  } catch (e) {
    ElMessage.error(errorText(e))
    if (speedInfo.value) speedScale.value = speedInfo.value.scale
  } finally {
    speedBusy.value = false
  }
}
const speedMarks = computed(() => ({ 1: '1×' }))

// One notice per goal when it ends (arrived / failed / cancelled / rejected)
const GOAL_END: Partial<Record<NavGoalState, 'success' | 'error' | 'warning' | 'info'>> = {
  succeeded: 'success', aborted: 'error', canceled: 'info', rejected: 'warning',
}
let notified = 0
watch(goal, (g) => {
  if (!g || g.seq === notified) return
  const kind = GOAL_END[g.state]
  if (!kind) return
  notified = g.seq
  ElMessage({ type: kind, message: t(`navigation.goal.end.${g.state}`, { time: g.elapsed.toFixed(1) }), duration: 5000 })
})

const GOAL_TAG: Record<NavGoalState, TagType> = {
  pending: 'warning', active: 'primary', canceling: 'warning',
  succeeded: 'success', aborted: 'danger', canceled: 'info', rejected: 'danger',
}
const amclText = computed(() => {
  const a = nav.value?.amcl
  if (!a) return null
  const xy = Math.max(a.std_x, a.std_y)
  return { xy: xy.toFixed(2), yaw: ((a.std_yaw * 180) / Math.PI).toFixed(1), good: xy < 0.3 }
})

// 导入只登记导航地图；可选绑定已有场景，绝不自动启动仿真。
const importOpen = ref(false)
async function onImported(map: NavMap) {
  await loadMaps()
  if (!maps.value.some((m) => m.name === map.name)) maps.value.push(map)
  chosen.value = map.name
}

const grid2d = ref<InstanceType<typeof NavGrid2D> | null>(null)
const scene3d = ref<InstanceType<typeof NavScene3D> | null>(null)

// ---------------- Waypoint missions (3b) ----------------
const waypoints = ref<PickedPose[]>([])
// While a mission runs the map shows its goals with their results; otherwise the editable draft
const marks = computed<WaypointMark[]>(() => {
  const m = mission.value
  if (m?.state === 'running' && m.total > 1) {
    return m.goals.map((g) => ({
      x: g.x, y: g.y, yaw: g.yaw,
      kind: g.result ? (g.result === 'succeeded' ? 'ok' : 'fail') : g.state === 'waiting' ? 'waiting' : 'active',
    }))
  }
  return waypoints.value.map((p) => ({ ...p, kind: 'draft' as const }))
})
// One notice when a mission of several goals ends (single goals already get the per-goal notice)
watch(
  () => [mission.value?.id, mission.value?.state] as const,
  ([id, st], old) => {
    const m = mission.value
    if (navBatchRunning.value || !m || !old || id !== old[0] || old[1] !== 'running' || st === 'running' || m.total < 2) return
    ElMessage({
      type: m.summary.succeeded === m.total ? 'success' : 'warning',
      message: t('navMission.ended', { ok: m.summary.succeeded, n: m.total, id: m.id, runs: store.paths.runs }),
      duration: 6000,
    })
  },
)

const costmaps = useCostmaps(nav, showCost, running, effectiveName)
</script>

<template>
  <div class="navigation" :class="{ 'side-collapsed': sideCollapsed }">
    <header class="nav-toolbar glass">
      <div class="view-switch" role="group" :aria-label="t('navigation.layout.label')">
        <button v-for="layout in VIEW_LAYOUTS" :key="layout" type="button"
          :aria-pressed="viewLayout === layout" :class="{ active: viewLayout === layout }"
          @click="changeLayout(layout)">
          {{ t(`navigation.layout.${layout}`) }}
        </button>
      </div>
      <div class="nav-tools" role="group" :aria-label="t('navigation.steps.goal')">
        <el-button size="small" :type="tool === 'pose' ? 'primary' : 'default'" :aria-pressed="tool === 'pose'"
          :disabled="!canPose || sending" @click="toggleTool('pose')">
          <i class="dot pose" />{{ t('navigation.goal.setPose') }}
        </el-button>
        <el-button size="small" :type="tool === 'goal' ? 'primary' : 'default'" :aria-pressed="tool === 'goal'"
          :title="canGoal ? undefined : goalUnavailable" :disabled="!canGoal || sending" @click="toggleTool('goal')">
          <i class="dot goal" />{{ t('navigation.goal.pick') }}
        </el-button>
        <el-button v-if="goalActive" size="small" type="danger" plain :disabled="goal?.state === 'canceling' || sending"
          @click="cancelGoal">{{ t('navigation.goal.cancel') }}</el-button>
      </div>
      <el-button class="side-toggle" type="default" size="small" :aria-expanded="!sideCollapsed" aria-controls="nav-controls"
        @click="sideCollapsed = !sideCollapsed">
        <el-icon><Operation /></el-icon>{{ t('navigation.sidebar.controls') }}
      </el-button>
    </header>
    <div class="views">
      <div class="view-panels" :class="`layout-${viewLayout}`">
      <section v-show="viewLayout !== '3d'" class="viewport viewport-2d" :aria-label="t('navigation.view2d')">
        <div class="view-head">
          <span class="title">{{ t('navigation.view2d') }}</span>
          <el-checkbox v-model="showCost.global" size="small">{{ t('navigation.layers.costGlobal') }}</el-checkbox>
          <el-checkbox v-model="showCost.local" size="small">{{ t('navigation.layers.costLocal') }}</el-checkbox>
          <InfoTip :content="t('navigation.tips.costmap')" placement="bottom" />
          <el-button class="fit" size="small" circle :title="t('navigation.fit')" :aria-label="t('navigation.fit')" @click="grid2d?.fit()">
            <el-icon><Aim /></el-icon>
          </el-button>
        </div>
        <div class="map-canvas">
          <NavGrid2D
            ref="grid2d" :map="effectiveMap" :image="image" :status="nav" :tool="tool" :waypoints="marks"
            :preview="pickPreview" :costmaps="costmaps" @pick="onPick" @outside="onOutside"
          />
          <div v-if="loadingAssets && !image" class="empty">{{ t('navigation.loading') }}</div>
          <div v-else-if="!effectiveMap || !image" class="empty">{{ assetError || mapsError || t('navigation.noMaps') }}</div>
        </div>
        <div v-if="tool !== 'pan'" class="pick-bar">
          <div class="pick-copy" aria-live="polite">
            <strong v-if="pickPreview" class="mono pick-coordinates">
              X {{ pickPreview.pose.x.toFixed(2) }} m · Y {{ pickPreview.pose.y.toFixed(2) }} m · θ {{ (pickPreview.pose.yaw * 180 / Math.PI).toFixed(0) }}°
            </strong>
            <span :class="{ 'pick-warning': pickOutside }">{{ pickHint }}</span>
          </div>
          <div class="pick-actions">
            <el-button size="small" :disabled="sending" @click="endPick">{{ t('navigation.goal.discard') }}</el-button>
            <el-button v-if="pickPreview" size="small" type="primary" :loading="sending" :disabled="sending" @click="confirmPick">
              {{ t(`navigation.goal.confirm.${pickPreview.tool}`) }}
            </el-button>
          </div>
        </div>
        <div v-else class="legend view-foot">
          <span><i class="sw robot" />{{ t('navigation.legend.robot') }}</span>
          <span><i class="sw scan" />{{ t('navigation.legend.scan') }}</span>
          <span><i class="sw global" />{{ t('navigation.legend.global') }}</span>
          <span><i class="sw local" />{{ t('navigation.legend.local') }}</span>
          <span><i class="sw goal" />{{ t('navigation.legend.goal') }}</span>
          <span><i class="sw waypoint" />{{ t('navigation.legend.waypoint') }}</span>
          <span v-if="showCost.global || showCost.local"><i class="sw cost" />{{ t('navigation.legend.costmap') }}</span>
        </div>
      </section>

      <section v-if="viewLayout !== '2d'" class="viewport viewport-3d" :aria-label="t('navigation.view3d')">
        <div class="view-head">
          <span class="title">{{ t('navigation.view3d') }}</span>
          <el-radio-group v-if="canSwitchModel" v-model="model3d" size="small">
            <el-radio-button value="cloud">{{ t('navigation.model.cloud') }}</el-radio-button>
            <el-radio-button value="solid">{{ t('navigation.model.solid') }}</el-radio-button>
          </el-radio-group>
          <el-checkbox v-model="showCloud" size="small" :disabled="!cloud || shownModel === 'solid'">{{ t('navigation.layers.cloud') }}</el-checkbox>
          <el-checkbox v-model="showGrid" size="small">{{ t('navigation.layers.grid') }}</el-checkbox>
          <div class="view-switch" role="group" :aria-label="t('navigation.viewMode')">
            <button v-for="m in VIEW_MODES" :key="m" type="button" :aria-pressed="view3d === m"
              :class="{ active: view3d === m }" :title="m === 'follow' && !nav?.pose ? t('navigation.followNoPose') : undefined"
              @click="view3d = m">{{ t(`mapping.views.${m}`) }}</button>
          </div>
          <el-button class="fit" size="small" circle :title="t('navigation.fit')" :aria-label="t('navigation.fit')" @click="scene3d?.resetView()">
            <el-icon><Aim /></el-icon>
          </el-button>
        </div>
        <div class="map-canvas">
          <NavScene3D ref="scene3d" :map="effectiveMap" :image="image" :cloud="cloud" :solid="solid"
            :model="shownModel" :status="nav" :show-cloud="showCloud" :show-grid="showGrid" :mode="view3d" />
          <div v-if="loadingAssets" class="empty">{{ t('navigation.loading') }}</div>
        </div>
        <div v-if="effectiveMap && !effectiveMap.has_cloud && !effectiveMap.has_solid" class="view-foot">
          {{ t('navigation.noCloud') }}
        </div>
      </section>
      </div>
    </div>

    <aside v-show="!sideCollapsed" id="nav-controls" class="side glass">
      <section class="block">
        <h3>{{ t('navigation.steps.map') }}</h3>
        <el-select v-model="selectValue" class="wide" :disabled="active || busy || navBatchRunning || !maps.length" filterable>
          <el-option v-for="m in maps" :key="m.name" :label="m.name" :value="m.name">
            <span>{{ m.name }}</span>
            <span class="opt-tag">{{ m.has_cloud ? '2D + 3D' : '2D' }}</span>
          </el-option>
        </el-select>
        <p v-if="active" class="muted">{{ t('navigation.mapLocked') }}</p>
        <el-button
          class="wide import-btn" size="small" plain :disabled="active || busy || navBatchRunning || !store.connected"
          @click="importOpen = true"
        >{{ t('navigation.import.button') }}</el-button>
        <dl v-if="effectiveMap" class="facts">
          <dt>{{ t('navigation.facts.size') }}</dt>
          <dd>{{ sizeText }}</dd>
          <dt>{{ t('navigation.facts.resolution') }}</dt>
          <dd>{{ effectiveMap.grid.resolution }} m</dd>
          <dt>{{ effectiveMap.scene_source ? t('navigation.facts.simScene') : t('navigation.facts.scene') }}</dt>
          <dd :title="effectiveMap.preset ?? ''">
            {{ effectiveMap.preset ? sceneLabel(effectiveMap.preset) : t('navigation.facts.unknown') }}
          </dd>
          <dt>{{ t('navigation.facts.cloud') }}</dt>
          <dd>{{ cloud ? (cloud.length / 3).toLocaleString() : effectiveMap.has_cloud ? '…' : '—' }}</dd>
        </dl>
      </section>

      <section class="block">
        <!-- Same layout as ③ navigation: title + state tag, facts, one full-width start/stop button -->
        <h3>
          {{ t('navigation.steps.sim') }}
          <el-tag size="small" :type="simJob !== 'idle' ? 'warning' : STATE_TAG[simState]" effect="light">
            {{ simJob !== 'idle' ? t(`navigation.sim.${simJob}`) : t(`monitor.state.${simState}`) }}
          </el-tag>
        </h3>
        <dl class="facts sim-facts">
          <dt>{{ t('navigation.sim.scene') }}</dt>
          <dd :title="simSceneName ?? ''">{{ sceneLabel(simSceneName) }}</dd>
          <template v-if="simState === 'running' && simInfo?.origin">
            <dt>{{ t('navigation.sim.startedBy') }}</dt>
            <dd>{{ t(`navigation.sim.origin.${simInfo.origin}`) }}</dd>
          </template>
        </dl>
        <!-- Maps without a recorded scene (bag playback, imports): link a scene or generate one from the grid -->
        <MapScenePanel
          v-if="effectiveMap"
          :map="effectiveMap"
          :disabled="active || busy || simBusy || navBatchRunning || !store.connected"
          @changed="loadMaps(); loadPresets()"
        />
        <el-button
          class="wide"
          :type="simOn ? 'danger' : 'primary'"
          :plain="simOn"
          :loading="simBusy || simJob !== 'idle' || simState === 'stopping'"
          :disabled="!!simSwitchBlock || simBusy || navBatchRunning || simJob !== 'idle' || simState === 'stopping'"
          @click="simOn = !simOn"
        >
          {{ simOn ? t('navigation.sim.stop') : t('navigation.sim.start') }}
        </el-button>
        <p v-if="simSwitchBlock && simJob === 'idle'" class="warn">{{ simSwitchBlock }}</p>
        <template v-if="(simForeign || sceneMismatch) && simJob === 'idle'">
          <p class="warn">{{ sceneMismatch ? t('navigation.sim.mismatch') : t('navigation.sim.foreign') }}</p>
          <el-button
            class="wide restart"
            type="warning"
            plain
            :disabled="active || !mapScene || simBusy"
            @click="restartSim"
          >
            {{ t('navigation.sim.restart') }}
          </el-button>
        </template>
        <p v-if="simInfo?.error" class="warn mono">{{ simInfo.error }}</p>
      </section>

      <section class="block">
        <h3>
          {{ t('navigation.steps.nav') }}
          <el-tag size="small" :type="STATE_TAG[state]" effect="light">{{ t(`monitor.state.${state}`) }}</el-tag>
        </h3>
        <div v-if="variants.length" class="variant">
          <span>{{ t('navigation.variant.label') }}<InfoTip :content="t('navigation.tips.variant')" /></span>
          <el-select
            v-if="!active" v-model="variant" size="small" class="variant-select" :disabled="busy || navBatchRunning"
          >
            <el-option v-for="v in variants" :key="v" :label="v" :value="v" />
          </el-select>
          <b v-else class="mono">{{ nav?.variant ?? '—' }}</b>
        </div>
        <div class="variant">
          <span>{{ t('navigation.localizer.label') }}<InfoTip :content="t('navigation.tips.localizer')" /></span>
          <el-radio-group v-if="!active" v-model="localizer" size="small" :disabled="busy || navBatchRunning">
            <el-radio-button value="amcl">{{ t('navigation.localizer.amcl') }}</el-radio-button>
            <el-radio-button value="gt">{{ t('navigation.localizer.gt') }}</el-radio-button>
          </el-radio-group>
          <b v-else>{{ t(`navigation.localizer.${nav?.localizer === 'gt' ? 'gt' : 'amcl'}`) }}</b>
        </div>
        <el-button
          v-if="!active"
          class="wide"
          type="primary"
          :loading="busy"
          :disabled="!!startBlock || busy || navBatchRunning"
          @click="start"
        >
          {{ t('navigation.start') }}
        </el-button>
        <el-button v-else class="wide" type="danger" plain :loading="busy || state === 'stopping'" :disabled="navBatchRunning" @click="stop">
          {{ t('navigation.stop') }}
        </el-button>
        <p v-if="!active && startBlock" class="warn">{{ startBlock }}</p>
        <!-- Negative codes mean the process was stopped by a signal (normal stop); only show real failures -->
        <p v-if="state === 'exited' && (nav?.exit_code ?? 0) > 0" class="warn">
          {{ t('monitor.exitCode', { code: nav!.exit_code! }) }}
        </p>
        <p class="muted">{{ t('navigation.initialPoseHint') }}</p>
      </section>

      <section class="block">
        <h3>
          {{ t('navigation.steps.goal') }}
          <el-tag v-if="goal" size="small" :type="GOAL_TAG[goal.state]" effect="light">
            {{ t(`navigation.goal.state.${goal.state}`) }}
          </el-tag>
        </h3>
        <div class="speed">
          <div class="speed-head">
            <span>{{ t('navigation.speed.label') }}<InfoTip :content="t('navigation.tips.speed')" /></span>
            <b class="mono">{{ speedScale.toFixed(2) }}×</b>
          </div>
          <el-slider
            v-model="speedScale"
            :min="speedInfo?.range[0] ?? 0.5"
            :max="speedInfo?.range[1] ?? 4"
            :step="0.25"
            :marks="speedMarks"
            :show-tooltip="false"
            :disabled="!speedInfo?.max_v || speedBusy"
            size="small"
            @input="onSpeedInput"
            @change="(v: number | number[]) => onSpeedChange(Array.isArray(v) ? v[0] : v)"
          />
          <p v-if="speedNote" class="muted">{{ speedNote }}</p>
          <p v-if="speedInfo?.error" class="warn mono">{{ speedInfo.error }}</p>
        </div>
        <p v-if="running && nav?.localizer === 'gt'" class="muted">{{ t('navigation.goal.gtPoseDisabled') }}</p>
        <p v-if="!canGoal" class="muted">{{ goalUnavailable }}</p>
        <ul v-if="goal" class="kv goal-kv">
          <li>
            <span>{{ t('navigation.goal.target') }}</span>
            <b>x {{ goal.x.toFixed(2) }} · y {{ goal.y.toFixed(2) }} · θ {{ ((goal.yaw * 180) / Math.PI).toFixed(0) }}°</b>
          </li>
          <li>
            <span>{{ t('navigation.goal.remaining') }}</span>
            <!-- Nav2's first feedback is all zeros before the controller starts; hide it until it is real -->
            <b>{{ goal.feedback && goalActive && goal.feedback.nav_time > 0 ? `${goal.feedback.distance.toFixed(2)} m` : '—' }}</b>
          </li>
          <li>
            <span>{{ t('navigation.goal.elapsed') }}</span><b>{{ goal.elapsed.toFixed(1) }} s</b>
          </li>
          <li>
            <span>{{ t('navigation.goal.recoveries') }}<InfoTip :content="t('navigation.tips.recoveries')" /></span><b>{{ goal.feedback?.recoveries ?? 0 }}</b>
          </li>
        </ul>
      </section>

      <section class="block">
        <h3>{{ t('navigation.steps.mission') }}</h3>
        <WaypointPanel
          v-model="waypoints"
          :map-name="effectiveMap?.name ?? ''"
          :mission="mission"
          :picking="tool === 'waypoint'"
          :can-pick="canPickWaypoints"
          :target="target"
          :can-run="canGoal"
          :variant="variant"
          :localizer="localizer"
          :speed-scale="speedScale"
          :has-scene="!!effectiveMap?.preset"
          :nav-busy="active || busy || simBusy || !store.connected"
          @toggle-pick="toggleTool('waypoint')"
          @batch-running="navBatchRunning = $event"
        />
      </section>

      <section class="block">
        <h3>{{ t('navigation.steps.state') }}</h3>
        <ul class="kv">
          <li>
            <span>{{ t('navigation.amcl.label') }}<InfoTip :content="t('navigation.tips.amcl')" /></span>
            <b v-if="running && nav?.localizer === 'gt'" class="ok">{{ t('navigation.amcl.gtMode') }}</b>
            <b v-else-if="amclText" :class="{ ok: amclText.good, bad: !amclText.good }">
              ±{{ amclText.xy }} m · ±{{ amclText.yaw }}°
            </b>
            <b v-else>—</b>
          </li>
          <li>
            <span>{{ t('navigation.loc.label') }}</span>
            <el-tag size="small" :type="localization.type" effect="light">{{ localization.text }}</el-tag>
          </li>
          <li>
            <span>Nav2</span>
            <el-tag size="small" :type="nav2Ready ? 'success' : 'info'" effect="light">
              {{ nav2Ready ? t('navigation.nav2.ready') : t('navigation.nav2.waiting') }}
            </el-tag>
          </li>
          <li>
            <span>{{ t('navigation.pose') }}</span>
            <b v-if="poseText">x {{ poseText.x }} · y {{ poseText.y }} · θ {{ poseText.yaw }}°</b>
            <b v-else>—</b>
          </li>
          <li>
            <span>{{ t('navigation.legend.scan') }}</span><b>{{ counts.scan }}</b>
          </li>
          <li>
            <span>{{ t('navigation.legend.global') }}</span><b>{{ counts.global }}</b>
          </li>
          <li>
            <span>{{ t('navigation.legend.local') }}</span><b>{{ counts.local }}</b>
          </li>
        </ul>
        <p v-if="running && !nav?.tf_ok && nav?.error" class="warn mono">{{ nav.error }}</p>
        <p v-if="running && nav?.tf_ok && !counts.global" class="muted">{{ t('navigation.noPath') }}</p>
        <p v-if="statusError" class="warn">{{ statusError }}</p>
      </section>
    </aside>
    <NavigationImportDialog v-model="importOpen" :disabled="active || busy || !store.connected" @imported="onImported" />
  </div>
</template>

<style scoped>
.navigation {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(280px, 300px);
  grid-template-rows: auto minmax(0, 1fr);
  gap: 12px;
  height: 100%;
  min-height: 0;
}
.navigation.side-collapsed { grid-template-columns: minmax(0, 1fr); }
.nav-toolbar {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 12px;
  min-width: 0;
  padding: 7px 10px;
  border-radius: var(--radius);
}
.view-switch, .nav-tools, .pick-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
}
.view-switch {
  padding: 3px;
  border-radius: 9px;
  background: rgba(var(--tint-rgb), 0.07);
}
.view-switch button {
  padding: 6px 10px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--ink-2);
  font: 600 12px/1.25 var(--font-ui);
  cursor: pointer;
  white-space: nowrap;
}
.view-switch button.active {
  background: var(--paper);
  color: var(--ink);
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.view-switch button:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.nav-tools .el-button, .pick-actions .el-button { margin: 0; }
.side-toggle.el-button { margin-left: auto; }
.side-toggle .el-icon { margin-right: 4px; }
.views {
  container-type: inline-size;
  min-width: 0;
  min-height: 0;
  overflow: auto;
  margin: -3px;
  padding: 3px;
}
.view-panels {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 12px;
  height: 100%;
  grid-auto-rows: minmax(0, 1fr);
}
.view-panels.layout-split { grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); }
.viewport {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  border-radius: var(--radius);
  overflow: hidden;
  background: var(--stage-glow), var(--glass);
  box-shadow: var(--shadow);
}
.viewport-2d { min-height: 300px; }
.viewport-3d { min-height: 320px; }
.view-head, .view-foot, .pick-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 10px;
  padding: 7px 12px;
  font-size: 12px;
  color: var(--ink-2);
  background: rgba(var(--paper-rgb), 0.45);
}
.view-head { border-bottom: 1px solid var(--hairline); }
.view-head .el-checkbox { margin-right: 0; }
.view-head .title { font-weight: 650; color: var(--ink); }
.view-head .fit { margin-left: auto; }
.view-foot, .pick-bar { border-top: 1px solid var(--hairline); }
.map-canvas { position: relative; flex: 1; min-height: 200px; }
.pick-bar {
  justify-content: space-between;
  gap: 8px 12px;
  background: var(--card-solid);
}
.pick-copy { min-width: 0; flex: 1 1 220px; display: grid; gap: 2px; line-height: 1.4; }
.pick-coordinates { color: var(--ink); font-size: 13px; word-break: normal; }
.pick-warning { color: var(--note-ink); }
@container (max-width: 840px) {
  .view-panels.layout-split {
    grid-template-columns: minmax(0, 1fr);
    grid-auto-rows: auto;
    height: auto;
  }
  .view-panels.layout-split .viewport-2d { min-height: clamp(420px, 64vh, 660px); }
  .view-panels.layout-split .viewport-3d { min-height: 360px; }
}
.legend { gap: 5px 12px; }
.sw {
  display: inline-block;
  margin-right: 5px;
  vertical-align: middle;
}
.sw.robot {
  width: 12px;
  height: 9px;
  border: 1.5px solid #0891b2;
  border-radius: 2px;
  background: var(--paper);
}
.sw.scan {
  width: 6px;
  height: 6px;
  background: #e11d48;
}
.sw.global {
  width: 16px;
  height: 3px;
  border-radius: 2px;
  background: #2a78d6;
}
.sw.local {
  width: 16px;
  border-top: 3px dashed #eb6834;
}
.empty {
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  text-align: center;
  color: var(--ink-3);
  pointer-events: none;
}

.side {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 14px 16px;
  border-radius: var(--radius);
  overflow-y: auto;
}
.block {
  padding: 10px 0 12px;
  border-bottom: 1px solid var(--hairline);
}
.block:last-child {
  border-bottom: 0;
}
h3 {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 0 0 10px;
  font-size: 14px;
  font-weight: 650;
}
.wide {
  width: 100%;
}
.import-btn {
  margin-top: 8px;
}
.facts.sim-facts {
  margin: 0 0 10px;
}
.restart {
  margin: 8px 0 0;
}
.speed {
  margin-top: 12px;
  padding: 8px 10px 4px;
  border-radius: 10px;
  background: rgba(var(--accent-rgb), 0.05);
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.speed-head {
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  color: var(--ink-3);
}
.speed-head b {
  color: var(--ink);
}
.speed .el-slider {
  margin: 0 6px 14px;
}
.speed .muted {
  margin-top: 4px;
}
.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  margin-right: 6px;
  border-radius: 50%;
  border: 2px solid currentColor;
}
.dot.pose {
  color: #7c3aed;
}
html.dark .dot.pose {
  color: #a78bfa;
}
.dot.goal {
  color: #16a34a;
}
.sw.goal {
  width: 9px;
  height: 9px;
  border: 2px solid #16a34a;
  border-radius: 50%;
}
.sw.waypoint {
  width: 11px;
  height: 11px;
  border: 2px solid var(--accent);
  border-radius: 50%;
}
.sw.cost {
  width: 16px;
  height: 9px;
  border-radius: 2px;
  background: linear-gradient(90deg, rgba(56, 189, 248, 0.5), rgba(244, 63, 94, 0.7), #881337);
}
.variant {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
  font-size: 12.5px;
  color: var(--ink-3);
}
.variant > span {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
}
.variant-select {
  flex: 0 1 150px;
  min-width: 96px;
}
.variant b {
  color: var(--ink);
}
.goal-kv {
  margin-top: 10px;
}
.kv b.ok {
  color: var(--ok);
}
.kv b.bad {
  color: var(--warn);
}
.opt-tag {
  float: right;
  font-size: 11.5px;
  color: var(--ink-3);
}
.muted,
.warn {
  margin: 8px 0 0;
  font-size: 12px;
  line-height: 1.6;
  color: var(--ink-3);
}
.warn {
  color: var(--warn);
}
.mono {
  font-family: var(--font-mono);
  word-break: break-all;
}
.facts {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 4px 12px;
  margin: 10px 0 0;
  font-size: 12.5px;
}
.facts dt {
  color: var(--ink-3);
  white-space: nowrap;
}
.facts dd {
  min-width: 0;
  margin: 0;
  overflow: hidden;
  text-align: right;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.kv {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: 12.5px;
}
.kv li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.kv span {
  color: var(--ink-3);
}
.kv b {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

@media (max-width: 880px) {
  .navigation {
    grid-template-columns: minmax(0, 1fr);
    grid-template-rows: auto minmax(360px, 1fr) auto;
    height: auto;
  }
  .views { overflow: visible; }
  .side { max-height: 42vh; }
}
@media (max-width: 560px) {
  .view-switch button { padding-inline: 7px; }
  .view-head { align-items: flex-start; }
  .view-head .el-checkbox { flex: 1 1 auto; }
  .pick-actions { width: 100%; }
  .pick-actions .el-button { flex: 1; }
}

</style>
