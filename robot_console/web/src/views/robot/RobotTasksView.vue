<!-- 实车任务中心（移植自 desktop_app TasksPage.tsx + route-model.ts）：
     按 fishos 导航流程：选地图 → 启动定位（自动 / 手动标注初始位姿）→ 确认定位 → 下发区域停车点 / 临时点 / 多点巡航。
     所有校验（区域版本、过滤掩码、速度守护、导航状态机）都在 fishos fanmao_navigation 中完成。 -->
<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import RobotMapCanvas from '@/robot/RobotMapCanvas.vue'
import PoseInputs from '@/robot/PoseInputs.vue'
import { useRobotStore } from '@/robot/store'
import {
  terminalTaskStatuses, type MapEntry, type NavigationGoal, type ParkingPose, type RegionDocument,
} from '@/robot/types'

interface RouteStopDraft {
  regionId: string
  name: string
  dwell: number
  yaw?: number
}

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const nav = computed(() => robot.value.navigation)

const maps = ref<MapEntry[]>([])
const doc = ref<RegionDocument | null>(null)
const regionName = ref('')
const goalKind = ref<'region' | 'point'>('region')
const target = ref<ParkingPose | null>(null)
const initial = ref<ParkingPose | null>(null)
const mode = ref<'view' | 'initial' | 'goal'>('view')
const timeout = ref(180)
const routeMode = ref(false)
const selectedStop = ref(-1)
const stationRegion = ref('')
const busy = ref('')
const error = ref('')
const notice = ref('')
const layers = reactive({ plan: true, trail: true, local: true, scan: true })
const routeDraft = reactive({
  id: '', name: '巡航路线', waypoints: [] as RouteStopDraft[],
  repeat: 1, timeout: 180, totalTimeout: 3600,
})

const errText = (e: unknown) => fishosError(e) ?? errorText(e)
const task = computed(() => nav.value.task)
const activeTask = computed(() => !!task.value && !terminalTaskStatuses.includes(task.value.status))
const activeRoute = computed(() => activeTask.value && !!task.value?.routeLength)
const active = computed(() => nav.value.status !== 'idle')
const sameMap = computed(() => !!doc.value && nav.value.mapPath === doc.value.path && nav.value.mapRevision === doc.value.mapRevision)
const sameTaskMap = computed(() => sameMap.value && !!task.value && !!doc.value &&
  task.value.mapPath === doc.value.path && (!task.value.mapRevision || task.value.mapRevision === doc.value.mapRevision))
const visualization = computed(() => sameTaskMap.value && nav.value.visualization?.taskId === task.value?.id
  ? nav.value.visualization : undefined)
const filtersMatch = computed(() => !!doc.value && nav.value.filterRevision === doc.value.revision)
const region = computed(() => doc.value?.regions.find((r) => r.name === regionName.value) ?? null)
const goal = computed<ParkingPose | null>(() => goalKind.value === 'region' ? (region.value?.target ?? null) : target.value)
const routeView = computed(() => routeMode.value || activeRoute.value)
const autoInitializing = computed(() => ['waiting', 'requesting'].includes(nav.value.autoStatus))
const autoRunning = computed(() => autoInitializing.value || nav.value.autoStatus === 'searching')
const targets = computed(() => (doc.value?.regions ?? []).filter((r) => r.target && (!r.kind || r.kind === 'work')))
const history = computed(() => nav.value.history.filter((item) => terminalTaskStatuses.includes(item.status)).slice().reverse())
const canvasMode = computed(() => (activeTask.value || mode.value === 'view') ? 'pan' : 'target')
const canvasRegions = computed(() => routeView.value && doc.value
  ? doc.value.regions.map((r) => ({ ...r, target: null }))
  : (doc.value?.regions ?? []))
const canvasSelected = computed(() => routeView.value ? null : (region.value?.id ?? null))

const canStart = computed(() => !busy.value && !!doc.value && robot.value.connected &&
  robot.value.odom.fresh && robot.value.scan.fresh &&
  !['starting', 'running', 'stopping'].includes(robot.value.mapping.status))
const canLocate = computed(() => !busy.value && !activeTask.value && !autoInitializing.value &&
  sameMap.value && ['localizing', 'ready'].includes(nav.value.status))
const routeValid = computed(() => {
  const d = doc.value
  if (!d || !routeDraft.name.trim() || routeDraft.name.length > 48) return false
  if (routeDraft.waypoints.length < 2 || routeDraft.waypoints.length > 20) return false
  if (!Number.isInteger(routeDraft.repeat) || routeDraft.repeat < 1 || routeDraft.repeat > 100) return false
  if (!Number.isFinite(routeDraft.timeout) || routeDraft.timeout < 10 || routeDraft.timeout > 1800) return false
  if (!Number.isFinite(routeDraft.totalTimeout) || routeDraft.totalTimeout < 10 || routeDraft.totalTimeout > 86400) return false
  return routeDraft.waypoints.every((stop) => {
    const r = d.regions.find((x) => x.id === stop.regionId)
    return !!r && !!r.target && (!r.kind || r.kind === 'work') &&
      Number.isFinite(stop.dwell) && stop.dwell >= 0 && stop.dwell <= 300 &&
      (stop.yaw === undefined || (Number.isFinite(stop.yaw) && Math.abs(stop.yaw) <= Math.PI))
  })
})
const canSend = computed(() => !busy.value && sameMap.value && filtersMatch.value && nav.value.canNavigate &&
  !activeTask.value && (routeMode.value ? routeValid.value
    : !!goal.value && timeout.value >= 10 && timeout.value <= 1800))

const preparationReason = computed(() => {
  if (!doc.value) return t('tasks.reason.selectMap')
  if (!robot.value.connected) return t('tasks.reason.connect')
  if (!sameMap.value) return t('tasks.reason.sameMap')
  if (!filtersMatch.value) return t('tasks.reason.filters')
  if (!nav.value.confirmed) return nav.value.blockReason || t('tasks.reason.confirm')
  if (routeMode.value && !routeValid.value) return t('tasks.reason.route')
  if (!routeMode.value && !goal.value) return t('tasks.reason.noGoal')
  return nav.value.blockReason || t('tasks.reason.ready')
})

const routeStations = computed(() => {
  if (activeRoute.value && task.value) {
    return (task.value.stations ?? []).map((s) => ({ name: s.name, regionId: s.regionId, target: s.target as ParkingPose | null }))
  }
  return routeDraft.waypoints.map((stop) => {
    const pose = doc.value?.regions.find((r) => r.id === stop.regionId)?.target
    return {
      name: stop.name, regionId: stop.regionId,
      target: pose ? { ...pose, yaw: stop.yaw ?? pose.yaw } : null,
    }
  })
})
const routeMarks = computed(() => routeStations.value.map((station, index) => {
  const current = activeRoute.value && index === (task.value?.waypointIndex ?? 1) - 1
  const result = activeRoute.value
    ? task.value?.stationResults?.filter((r) => r.cycle === task.value?.routeCycle && r.index === index + 1).at(-1)
    : null
  const status = current && task.value?.status === 'route_blocked' ? 'blocked'
    : result?.outcome === 'succeeded' ? 'done' : current ? 'current' : 'pending'
  return { target: station.target, label: String(index + 1), status }
}))
const overlay = computed(() => ({
  scan: sameMap.value && layers.scan && robot.value.connected ? nav.value.scanPoints : [],
  path: sameMap.value && layers.plan ? nav.value.path : [],
  trail: sameMap.value && layers.trail && visualization.value ? visualization.value.trail : [],
  localPath: sameMap.value && layers.local && robot.value.connected && robot.value.bridge === 'ready' &&
    task.value?.status === 'running' && nav.value.status === 'ready' && !!nav.value.pose &&
    visualization.value?.localFresh ? visualization.value.localPath : [],
  goal: activeTask.value ? task.value?.target ?? null : routeView.value ? null : goal.value,
  initial: initial.value,
}))

async function run(key: string, operation: () => Promise<unknown>, message = '') {
  busy.value = key
  error.value = ''
  notice.value = ''
  try {
    await operation()
    if (message) notice.value = message
  } catch (e) {
    error.value = errText(e)
  } finally {
    busy.value = ''
  }
}

function accept(next: RegionDocument) {
  const changed = doc.value?.path !== next.path
  doc.value = next
  regionName.value = next.regions.find((r) => r.target)?.name ?? ''
  target.value = null
  initial.value = null
  mode.value = 'view'
  error.value = ''
  if (changed) {
    routeDraft.id = ''
    routeDraft.name = t('tasks.defaultRouteName')
    routeDraft.waypoints = []
    routeDraft.repeat = 1
    routeDraft.timeout = 180
    routeDraft.totalTimeout = 3600
    selectedStop.value = -1
  }
}
function loadMaps() {
  return robotApi.regionMaps().then((next) => { maps.value = next })
}
function loadDocument(path: string) {
  return robotApi.loadRegions(path).then(accept)
}
function open(path: string) {
  if (!path) return
  void run('load', () => loadDocument(path))
}

function startNav(auto: boolean) {
  const d = doc.value
  if (!d) return
  void run('start', () => robotApi.startNavigation(d.path, d.mapRevision, auto))
}
const stopEnv = () => run('stop-env', () => robotApi.stopNavigation())
const retryAuto = () => run('auto', async () => { await robotApi.autoLocalize(); mode.value = 'view'; initial.value = null })
const sendInitial = () => run('initial', async () => {
  if (!initial.value) return
  await robotApi.initialPose(initial.value)
  mode.value = 'view'
  initial.value = null
}, t('tasks.initialSent'))
const confirmLoc = () => run('confirm', () => robotApi.confirmLocalization())
const cancelNav = () => run('cancel', () => robotApi.cancelNavigation())
const pauseRoute = () => run('pause', () => task.value?.status === 'paused' ? robotApi.resumeRoute() : robotApi.pauseRoute())
const routeAction = (action: 'retry' | 'skip') => run(action, () => robotApi.routeAction(action))

function buildGoal(): NavigationGoal | null {
  const d = doc.value
  if (!d) return null
  const base = { path: d.path, mapRevision: d.mapRevision, revision: d.revision }
  if (routeMode.value) {
    if (!routeValid.value) return null
    return {
      ...base, timeout: routeDraft.timeout, totalTimeout: routeDraft.totalTimeout,
      routeId: routeDraft.id, routeName: routeDraft.name.trim(), repeat: routeDraft.repeat,
      waypoints: routeDraft.waypoints.map(({ regionId, dwell, yaw }) => ({
        regionId, dwell, ...(yaw === undefined ? {} : { yaw }),
      })),
    }
  }
  if (goalKind.value === 'region') {
    if (!region.value?.target) return null
    return { ...base, timeout: timeout.value, regionName: region.value.name }
  }
  if (!target.value) return null
  return { ...base, timeout: timeout.value, target: target.value }
}
function sendGoal() {
  const payload = buildGoal()
  if (!payload) return
  void run('goal', async () => {
    await robotApi.sendGoal(payload)
    mode.value = 'view'
  })
}

function addStation() {
  const r = doc.value?.regions.find((x) => x.id === stationRegion.value)
  if (!r || !r.target || (r.kind && r.kind !== 'work') || routeDraft.waypoints.length >= 20) return
  if (!routeDraft.id) routeDraft.id = crypto.randomUUID()
  routeDraft.waypoints.push({ regionId: r.id, name: r.name, dwell: 0 })
  selectedStop.value = routeDraft.waypoints.length - 1
  stationRegion.value = ''
}
function removeStation(index: number) {
  routeDraft.waypoints.splice(index, 1)
  if (selectedStop.value >= routeDraft.waypoints.length) selectedStop.value = routeDraft.waypoints.length - 1
}
function selectStop(index: number) { selectedStop.value = index }
function setStopYaw(index: number, value: number | undefined) {
  const stop = routeDraft.waypoints[index]
  if (!stop) return
  if (value === undefined || !Number.isFinite(value)) delete stop.yaw
  else stop.yaw = (value * Math.PI) / 180
}
const stopYawDeg = (stop: RouteStopDraft) => stop.yaw === undefined ? undefined : Number(((stop.yaw * 180) / Math.PI).toFixed(1))

function onCanvasSelect(id: string) {
  if (routeView.value) {
    const index = routeStations.value.findIndex((r) => r.regionId === id)
    if (index >= 0) selectStop(index)
    return
  }
  const r = doc.value?.regions.find((x) => x.id === id)
  if (r && (!r.kind || r.kind === 'work')) {
    regionName.value = r.name
    goalKind.value = 'region'
  }
}
function onCanvasTarget(pose: ParkingPose) {
  if (mode.value === 'initial') initial.value = pose
  else if (mode.value === 'goal') target.value = pose
}
async function confirmStop() {
  try {
    await ElMessageBox.confirm(t('tasks.stopEnvConfirm'), t('tasks.stopEnv'), { type: 'warning' })
    void stopEnv()
  } catch { /* cancelled */ }
}

watch(() => nav.value.mapPath, (path) => {
  if (path) void run('load-auto', () => loadDocument(path))
})
onMounted(async () => {
  await store.ensure()
  void run('list', async () => {
    await loadMaps()
    const path = nav.value.mapPath
    if (path && !doc.value) await loadDocument(path)
  })
})
</script>

<template>
  <div class="robot-page tasks-page">
    <el-alert v-if="error || nav.error" type="error" :closable="false" show-icon :title="error || nav.error" />
    <el-alert v-if="notice" type="success" :closable="false" show-icon :title="notice" />
    <el-alert v-if="doc?.issues.length" type="warning" :closable="false" show-icon :title="doc.issues.join('；')" />

    <GlassPanel v-if="activeTask && task">
      <div class="exec-bar">
        <div class="exec-info">
          <strong>
            {{ task.name }} · {{ t(`tasks.outcome.${task.status}`) }}
            <template v-if="activeRoute"> · {{ t('tasks.routeProgress', { cycle: task.routeCycle ?? 1, repeat: task.routeRepeat ?? 1, index: task.waypointIndex ?? 1, total: task.routeLength ?? 0 }) }}</template>
          </strong>
          <p role="status">{{ task.status === 'dwell' ? t('tasks.routeDwell', { s: Math.ceil(task.dwellRemaining ?? 0) }) : task.message }}</p>
          <small>
            {{ t('tasks.distance') }} {{ task.distance != null ? `${task.distance.toFixed(2)} m` : '—' }} ·
            {{ t('tasks.elapsed') }} {{ Math.round(task.elapsed) }} s ·
            {{ t('tasks.recoveries') }} {{ task.recoveries }}
          </small>
        </div>
        <div class="exec-actions">
          <template v-if="activeRoute">
            <template v-if="task.status === 'route_blocked'">
              <el-button type="primary" :loading="busy === 'retry'" :disabled="!!busy || task.routeChecking || !!nav.blockReason" @click="routeAction('retry')">{{ t('tasks.retryStop') }}</el-button>
              <el-button :loading="busy === 'skip'" :disabled="!!busy || task.routeChecking || !!nav.blockReason" @click="routeAction('skip')">{{ t('tasks.skipStop') }}</el-button>
            </template>
            <el-button v-else type="primary" :loading="busy === 'pause'"
                       :disabled="!!busy || task.routeChecking || !['enabling', 'sending', 'running', 'dwell', 'paused'].includes(task.status)"
                       @click="pauseRoute">{{ task.status === 'paused' ? t('tasks.resume') : t('tasks.pause') }}</el-button>
          </template>
          <el-button type="danger" :loading="busy === 'cancel'" :disabled="task.status === 'cancelling'" @click="cancelNav">{{ t('tasks.cancel') }}</el-button>
        </div>
      </div>
    </GlassPanel>

    <div class="task-layout">
      <GlassPanel :title="t('tasks.mapTitle')">
        <template #extra>
          <el-checkbox v-model="layers.plan" size="small">{{ t('tasks.layer.plan') }}</el-checkbox>
          <el-checkbox v-model="layers.trail" size="small">{{ t('tasks.layer.trail') }}</el-checkbox>
          <el-checkbox v-model="layers.local" size="small">{{ t('tasks.layer.local') }}</el-checkbox>
          <el-checkbox v-model="layers.scan" size="small">{{ t('tasks.layer.scan') }}</el-checkbox>
        </template>
        <div class="map-toolbar">
          <label class="selector">
            <span>{{ t('tasks.navMap') }}</span>
            <el-select :model-value="doc?.path ?? ''" filterable :disabled="!!busy || active" :placeholder="t('tasks.mapSelect')"
                       style="min-width: 220px" @update:model-value="open">
              <el-option v-for="item in maps" :key="item.path" :label="item.name" :value="item.path" />
            </el-select>
          </label>
          <el-button size="small" :loading="busy === 'list'" :disabled="!!busy" @click="run('list', loadMaps)">{{ t('tasks.refresh') }}</el-button>
          <el-button size="small" :disabled="!!busy || !doc" @click="doc && run('reload', () => loadDocument(doc!.path))">{{ t('tasks.reloadRegions') }}</el-button>
          <el-button v-if="!active" size="small" type="primary" :loading="busy === 'start'" :disabled="!canStart || !doc" @click="startNav(true)">{{ t('tasks.autoStart') }}</el-button>
          <el-button v-if="!active" size="small" :loading="busy === 'start'" :disabled="!canStart || !doc" @click="startNav(false)">{{ t('tasks.manualStart') }}</el-button>
          <el-button v-if="active" size="small" type="danger" :loading="busy === 'stop-env'" :disabled="!!busy || activeTask" @click="confirmStop">{{ t('tasks.stopEnv') }}</el-button>
        </div>
        <div class="canvas-wrap">
          <RobotMapCanvas
            v-if="doc" :frame="doc.frame" :pose="sameMap ? nav.pose : null"
            :editor="{ mode: canvasMode, regions: canvasRegions, selectedId: canvasSelected }"
            :overlay="overlay" :route="routeView ? { marks: routeMarks, selected: selectedStop } : null"
            :label="t('tasks.mapLabel')"
            @select="onCanvasSelect" @target="onCanvasTarget" @select-route="selectStop"
          />
          <div v-else class="empty"><p class="muted">{{ t('regions.pickMapHint') }}</p></div>
        </div>
        <p class="muted small">{{ t('tasks.mapHint') }}</p>
      </GlassPanel>

      <div class="inspector">
        <GlassPanel :title="t('tasks.localizationTitle')">
          <template #extra>
            <el-tag size="small" :type="nav.confirmed ? 'success' : active ? 'warning' : 'info'">
              {{ nav.confirmed ? t('tasks.confirmed') : t(`tasks.stage.${nav.status}`) }}
            </el-tag>
          </template>
          <dl class="props">
            <div><dt>{{ t('tasks.currentMap') }}</dt><dd :title="doc?.path">{{ doc ? (maps.find((m) => m.path === doc!.path)?.name ?? doc.path.split('/').slice(-2).join('/')) : t('tasks.noneSelected') }}</dd></div>
            <div><dt>{{ t('tasks.locStatus') }}</dt>
              <dd :class="{ ok: nav.confirmed }">
                {{ nav.confirmed ? t('tasks.confirmed')
                  : nav.status === 'localizing' && nav.autoStatus && nav.autoStatus !== 'idle' ? t(`tasks.auto.${nav.autoStatus}`)
                    : t(`tasks.stage.${nav.status}`) }}
              </dd></div>
          </dl>
          <el-alert v-if="active && !nav.confirmed && nav.autoStatus !== 'idle'" type="info" :closable="false"
                    :title="nav.autoMessage" class="gap" />
          <div v-if="!active" class="stack">
            <el-button type="primary" :loading="busy === 'start'" :disabled="!canStart || !doc" @click="startNav(true)">{{ t('tasks.autoStart') }}</el-button>
            <el-button :loading="busy === 'start'" :disabled="!canStart || !doc" @click="startNav(false)">{{ t('tasks.manualStart') }}</el-button>
            <p class="muted small">{{ t('tasks.autoStartHint') }}</p>
          </div>
          <div v-if="nav.status === 'localizing'" class="stack">
            <el-button :loading="busy === 'auto'" :disabled="!!busy || activeTask || autoRunning || !sameMap" @click="retryAuto">
              {{ autoRunning ? t('tasks.autoRunning') : t('tasks.retryAuto') }}
            </el-button>
            <el-button text type="primary" :disabled="!canLocate || mode === 'initial'" @click="mode = 'initial'">{{ t('tasks.markInitial') }}</el-button>
          </div>
          <div v-if="initial" class="stack draft">
            <h4>{{ t('tasks.initialDraft') }}</h4>
            <PoseInputs :model-value="initial" @update:model-value="(p: ParkingPose) => (initial = p)" />
            <el-button type="primary" :loading="busy === 'initial'" :disabled="!canLocate" @click="sendInitial">{{ t('tasks.sendInitial') }}</el-button>
          </div>
          <template v-if="!nav.confirmed && active">
            <p class="muted small">{{ nav.localizationReason || t('tasks.checkAlign') }}</p>
            <el-button type="primary" class="full" :loading="busy === 'confirm'" :disabled="!!busy || !sameMap || !nav.canConfirm" @click="confirmLoc">
              {{ t('tasks.confirm') }}
            </el-button>
          </template>
          <details class="pose-tech">
            <summary>{{ t('tasks.poseTitle') }}</summary>
            <p class="mono small">
              {{ sameMap && nav.pose ? `x ${nav.pose.x.toFixed(2)} m · y ${nav.pose.y.toFixed(2)} m · yaw ${(nav.pose.yaw * 180 / Math.PI).toFixed(1)}°` : '—' }}
            </p>
          </details>
        </GlassPanel>

        <GlassPanel :title="t('tasks.goalTitle')">
          <div class="seg">
            <el-radio-group :model-value="routeMode ? 'route' : 'single'" size="small" :disabled="!!busy || activeTask"
                            @update:model-value="(v) => { routeMode = v === 'route'; mode = 'view'; selectedStop = -1 }">
              <el-radio-button value="single">{{ t('tasks.single') }}</el-radio-button>
              <el-radio-button value="route">{{ t('tasks.route') }}</el-radio-button>
            </el-radio-group>
          </div>

          <template v-if="!routeMode">
            <label class="field">
              <span>{{ t('tasks.targetType') }}</span>
              <el-select v-model="goalKind" :disabled="!!busy || activeTask" @change="mode = 'view'">
                <el-option value="region" :label="t('tasks.targetRegion')" />
                <el-option value="point" :label="t('tasks.targetPoint')" />
              </el-select>
            </label>
            <template v-if="goalKind === 'region'">
              <label class="field">
                <span>{{ t('tasks.targetRegion') }}</span>
                <el-select v-model="regionName" :disabled="!!busy || activeTask" :placeholder="t('tasks.pickRegion')">
                  <el-option v-for="r in doc?.regions ?? []" :key="r.id" :value="r.name"
                             :label="r.target ? r.name : `${r.name} (${t('tasks.regionNoTarget')})`" :disabled="!r.target" />
                </el-select>
              </label>
            </template>
            <template v-else>
              <el-button class="full" :disabled="!!busy || activeTask || !doc" @click="mode = mode === 'goal' ? 'view' : 'goal'">
                {{ mode === 'goal' ? t('tasks.stopPick') : t('tasks.pickOnMap') }}
              </el-button>
              <PoseInputs v-if="target" :model-value="target" @update:model-value="(p: ParkingPose) => (target = p)" />
            </template>
            <label class="field">
              <span>{{ t('tasks.timeout') }}</span>
              <el-input-number v-model="timeout" :min="10" :max="1800" :step="10" :disabled="!!busy || activeTask" />
            </label>
          </template>

          <template v-if="routeMode">
            <label class="field">
              <span>{{ t('tasks.routeName') }}</span>
              <el-input v-model="routeDraft.name" maxlength="48" :disabled="!!busy || activeTask" />
            </label>
            <div class="station-add">
              <el-select v-model="stationRegion" :disabled="!!busy || activeTask" :placeholder="t('tasks.selectStationRegion')" style="flex: 1">
                <el-option v-for="r in targets" :key="r.id" :value="r.id" :label="r.name" />
              </el-select>
              <el-button :disabled="!!busy || activeTask || !stationRegion || routeDraft.waypoints.length >= 20" @click="addStation">{{ t('tasks.addStation') }}</el-button>
            </div>
            <p v-if="!routeDraft.waypoints.length" class="muted">{{ t('tasks.noStations') }}</p>
            <div class="stations">
              <div v-for="(stop, index) in routeDraft.waypoints" :key="`${stop.regionId}-${index}`"
                   class="station" :class="{ active: selectedStop === index }" @click="selectStop(index)">
                <span class="no mono">{{ index + 1 }}</span>
                <strong>{{ stop.name }}</strong>
                <label class="dwell">{{ t('tasks.stationDwell') }}
                  <el-input-number v-model="stop.dwell" :min="0" :max="300" :step="1" size="small" :controls="false" style="width: 70px" />
                </label>
                <label class="dwell">{{ t('tasks.stationYaw') }}
                  <el-input-number :model-value="stopYawDeg(stop)" :step="5" size="small" :controls="false" style="width: 78px"
                                   @update:model-value="(v: number | undefined) => setStopYaw(index, v)" />
                </label>
                <el-button text type="danger" size="small" :disabled="!!busy || activeTask" @click.stop="removeStation(index)">✕</el-button>
              </div>
            </div>
            <div class="route-opts">
              <label class="field"><span>{{ t('tasks.repeat') }}</span>
                <el-input-number v-model="routeDraft.repeat" :min="1" :max="100" :step="1" :disabled="!!busy || activeTask" /></label>
              <label class="field"><span>{{ t('tasks.timeout') }}</span>
                <el-input-number v-model="routeDraft.timeout" :min="10" :max="1800" :step="10" :disabled="!!busy || activeTask" /></label>
              <label class="field"><span>{{ t('tasks.totalTimeout') }}</span>
                <el-input-number v-model="routeDraft.totalTimeout" :min="10" :max="86400" :step="60" :disabled="!!busy || activeTask" /></label>
            </div>
          </template>

          <div class="goal-summary">
            <strong>{{ routeMode ? (routeDraft.name || t('tasks.defaultRouteName')) : goalKind === 'region' ? (region?.name || t('tasks.summaryRegion')) : target ? t('tasks.summaryPoint') : t('tasks.summaryNone') }}</strong>
            <span class="muted">{{ routeMode ? t('tasks.summaryRoute', { n: routeDraft.waypoints.length, repeat: routeDraft.repeat }) : goalKind === 'region' ? t('tasks.summaryRegionSub') : t('tasks.summaryPointSub') }}</span>
          </div>
          <p class="muted small">{{ preparationReason }}</p>
          <el-button type="primary" class="full" :loading="busy === 'goal'" :disabled="!canSend" @click="sendGoal">
            {{ routeMode ? t('tasks.startRoute') : t('tasks.startGo') }}
          </el-button>
        </GlassPanel>
      </div>
    </div>

    <GlassPanel :title="t('tasks.historyTitle')">
      <p v-if="!history.length" class="muted">{{ t('tasks.historyEmpty') }}</p>
      <el-table v-else :data="history" size="small" max-height="260">
        <el-table-column prop="name" :label="t('tasks.colName')" min-width="140" show-overflow-tooltip />
        <el-table-column :label="t('tasks.colStatus')" width="120">
          <template #default="{ row }">{{ t(`tasks.outcome.${row.status}`) }}</template>
        </el-table-column>
        <el-table-column :label="t('tasks.colStart')" width="150">
          <template #default="{ row }">{{ new Date(row.startedAt).toLocaleString() }}</template>
        </el-table-column>
        <el-table-column :label="t('tasks.colElapsed')" width="90">
          <template #default="{ row }">{{ Math.round(row.elapsed) }} s</template>
        </el-table-column>
        <el-table-column :label="t('tasks.colDistance')" width="100">
          <template #default="{ row }">{{ row.distance != null ? `${row.distance.toFixed(2)} m` : '—' }}</template>
        </el-table-column>
        <el-table-column prop="message" :label="t('tasks.colMessage')" min-width="180" show-overflow-tooltip />
      </el-table>
    </GlassPanel>
  </div>
</template>

<style scoped>
.tasks-page { display: flex; flex-direction: column; gap: 12px; }
.exec-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }
.exec-info { min-width: 0; }
.exec-info strong { font-size: 14px; }
.exec-info p { margin: 4px 0; font-size: 13px; color: var(--ink-2); }
.exec-info small { font-size: 12px; color: var(--ink-3); }
.exec-actions { display: flex; flex-wrap: wrap; gap: 8px; }
.task-layout { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(320px, 1fr); gap: 12px; align-items: start; }
@media (max-width: 1100px) { .task-layout { grid-template-columns: 1fr; } }
.map-toolbar { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 8px; margin-bottom: 10px; }
.selector { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: var(--ink-2); }
.canvas-wrap { height: 480px; border-radius: 12px; overflow: hidden; background: var(--canvas-bg); }
.empty { height: 100%; display: flex; align-items: center; justify-content: center; }
.inspector { display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.stack { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }
.draft { padding: 10px; border-radius: 10px; background: rgba(var(--tint-rgb), 0.04); }
.draft h4 { margin: 0; font-size: 13px; }
.full { width: 100%; margin-top: 8px; }
.props { margin: 0; display: grid; gap: 8px; }
.props div { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; }
.props dt { color: var(--ink-3); }
.props dd { margin: 0; font-weight: 600; text-align: right; word-break: break-all; }
.props dd.ok { color: var(--ok); }
.pose-tech { margin-top: 10px; font-size: 12px; }
.pose-tech summary { cursor: pointer; color: var(--ink-2); }
.gap { margin-top: 8px; }
.field { display: flex; flex-direction: column; gap: 5px; margin: 10px 0; font-size: 12px; color: var(--ink-2); }
.seg { margin-bottom: 4px; }
.station-add { display: flex; gap: 6px; margin: 8px 0; }
.stations { display: flex; flex-direction: column; gap: 6px; margin: 8px 0; }
.station { display: flex; align-items: center; gap: 8px; padding: 6px 8px; border-radius: 10px; border: 1px solid var(--hairline); cursor: pointer; }
.station.active { border-color: var(--accent); background: rgba(var(--accent-rgb), 0.08); }
.station strong { flex: 1; min-width: 0; font-size: 12.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.station .no { width: 18px; height: 18px; border-radius: 50%; background: rgba(var(--tint-rgb), 0.1); display: grid; place-items: center; font-size: 11px; }
.station .dwell { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--ink-3); white-space: nowrap; }
.route-opts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.route-opts .field { margin: 4px 0; }
.route-opts :deep(.el-input-number) { width: 100%; }
.goal-summary { display: flex; flex-direction: column; gap: 2px; margin-top: 10px; padding: 8px 10px; border-radius: 10px; background: rgba(var(--tint-rgb), 0.04); }
.goal-summary strong { font-size: 13px; }
.goal-summary span { font-size: 12px; }
.muted { font-size: 12px; color: var(--ink-3); }
.small { margin: 8px 0 0; }
</style>
