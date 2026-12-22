<!-- 实车区域管理（移植自 desktop_app RegionsPage.tsx）：离线编辑已保存地图的作业区/禁行区/限速区与停车点。
     区域文件读写走 fishos tools/run-region-store.sh（fanmao_navigation.region_store 校验多边形、停车点与版本）。 -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import RobotMapCanvas from '@/robot/RobotMapCanvas.vue'
import PoseInputs from '@/robot/PoseInputs.vue'
import type { MapEntry, ParkingPose, Point, Region, RegionDocument, RegionMode } from '@/robot/types'

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const maps = ref<MapEntry[]>([])
const mapPath = ref('')
const doc = ref<RegionDocument | null>(null)
const regions = ref<Region[]>([])
const selectedId = ref<string | null>(null)
const mode = ref<RegionMode>('pan')
const busy = ref('')
const error = ref('')
const notice = ref('')
const pendingPath = ref<string | null>(null)
const pendingDelete = ref<string | null>(null)
const pathInput = ref('')

const errText = (e: unknown) => fishosError(e) ?? errorText(e)
const selected = computed(() => regions.value.find((r) => r.id === selectedId.value) ?? null)
const dirty = computed(() => doc.value !== null && JSON.stringify(regions.value) !== JSON.stringify(doc.value.regions))

function guard(event: BeforeUnloadEvent) {
  event.preventDefault()
  event.returnValue = ''
}
watch(dirty, (value) => {
  if (value) window.addEventListener('beforeunload', guard)
  else window.removeEventListener('beforeunload', guard)
})
onBeforeUnmount(() => window.removeEventListener('beforeunload', guard))

function accept(next: RegionDocument) {
  doc.value = next
  regions.value = next.regions.map((r) => ({ ...r }))
  mapPath.value = next.path
  selectedId.value = next.regions[0]?.id ?? null
  mode.value = 'pan'
  error.value = ''
}

async function run(key: string, operation: () => Promise<void>) {
  busy.value = key
  error.value = ''
  notice.value = ''
  try {
    await operation()
  } catch (e) {
    error.value = errText(e)
  } finally {
    busy.value = ''
  }
}

function loadMaps() {
  return robotApi.regionMaps().then((next) => { maps.value = next })
}

function load(path: string) {
  pendingPath.value = null
  void run('load', async () => accept(await robotApi.loadRegions(path)))
}
function open(path: string) {
  if (!path) return
  if (dirty.value) pendingPath.value = path
  else load(path)
}
function openPath() {
  const value = pathInput.value.trim()
  if (!value) return
  void run('load', async () => {
    const result = await robotApi.allowRegionMap(value)
    if (dirty.value) {
      pendingPath.value = result.path
      await loadMaps()
    } else {
      pathInput.value = ''
      accept(await robotApi.loadRegions(result.path))
      await loadMaps()
    }
  })
}

function patch(change: Partial<Region>) {
  if (!selectedId.value) return
  regions.value = regions.value.map((r) => (r.id === selectedId.value ? { ...r, ...change } : r))
  notice.value = ''
}
function addPoint(point: Point) {
  const current = selected.value
  if (!current || current.polygon.length >= 100) return
  patch({ polygon: [...current.polygon, point] })
}
function setVertex(index: number, point: Point) {
  const current = selected.value
  if (current) patch({ polygon: current.polygon.map((p, i) => (i === index ? point : p)) })
}
function setTarget(pose: ParkingPose) {
  if (selected.value && (!selected.value.kind || selected.value.kind === 'work')) patch({ target: pose })
}
function addRegion() {
  let index = regions.value.length + 1
  while (regions.value.some((r) => r.name === `区域 ${index}`)) index++
  const region: Region = { id: crypto.randomUUID(), name: `区域 ${index}`, polygon: [], target: null, kind: 'work' }
  regions.value = [...regions.value, region]
  selectedId.value = region.id
  mode.value = 'draw'
  notice.value = ''
}
function select(id: string) {
  selectedId.value = id
  mode.value = (regions.value.find((r) => r.id === id)?.polygon.length ?? 0) < 3 ? 'draw' : 'edit'
}
function redraw() {
  patch({ polygon: [], target: null })
  mode.value = 'draw'
}
function confirmDelete() {
  if (!pendingDelete.value) return
  regions.value = regions.value.filter((r) => r.id !== pendingDelete.value)
  if (selectedId.value === pendingDelete.value) {
    selectedId.value = null
    mode.value = 'pan'
  }
  pendingDelete.value = null
}
function changeKind(value: string) {
  const current = selected.value
  if (!current) return
  const kind = value as NonNullable<Region['kind']>
  patch({ kind, target: kind === 'work' ? current.target : null })
}
function save() {
  void run('save', async () => {
    if (!doc.value) return
    const next = await robotApi.saveRegions({
      path: doc.value.path, mapRevision: doc.value.mapRevision, revision: doc.value.revision,
      regions: regions.value,
    })
    accept(next)
    notice.value = t('regions.savedNotice', { path: next.regionsPath })
    ElMessage.success(t('regions.saved'))
  })
}

onMounted(() => {
  void run('list', async () => { await loadMaps() })
})
</script>

<template>
  <div class="robot-page regions-page">
    <GlassPanel>
      <div class="toolbar">
        <label class="selector">
          <span>{{ t('regions.savedMap') }}</span>
          <el-select :model-value="mapPath" filterable :placeholder="t('regions.selectMap')"
                     :disabled="!!busy" style="min-width: 240px"
                     @update:model-value="(value: string) => open(value)">
            <el-option v-for="item in maps" :key="item.path" :label="item.name" :value="item.path" />
            <el-option v-if="doc && !maps.some((m) => m.path === doc!.path)" :label="doc.path" :value="doc.path" />
          </el-select>
        </label>
        <div class="path-open">
          <el-input v-model="pathInput" :placeholder="t('regions.pathPlaceholder')" clearable @keyup.enter="openPath" />
          <el-button :disabled="!!busy || !pathInput.trim()" @click="openPath">{{ t('regions.open') }}</el-button>
        </div>
        <div class="actions">
          <el-button :loading="busy === 'list'" :disabled="!!busy" @click="run('list', async () => { await loadMaps() })">
            {{ t('regions.refresh') }}
          </el-button>
          <el-button type="primary" :loading="busy === 'save'"
                     :disabled="!!busy || !doc || !dirty || mode === 'draw'" @click="save">
            {{ busy === 'save' ? t('regions.processing') : t('regions.saveAll') }}
          </el-button>
        </div>
      </div>
      <p class="intro">{{ t('regions.intro') }}</p>
      <details class="rules"><summary>{{ t('regions.rulesSummary') }}</summary><p>{{ t('regions.rules') }}</p></details>
    </GlassPanel>

    <el-alert v-if="pendingPath" type="warning" :closable="false" show-icon :title="t('regions.discardTitle')">
      <p>{{ t('regions.discardBody') }}</p>
      <div class="actions">
        <el-button size="small" @click="pendingPath = null">{{ t('regions.continueEdit') }}</el-button>
        <el-button size="small" type="danger" @click="pendingPath && load(pendingPath)">{{ t('regions.discardLoad') }}</el-button>
      </div>
    </el-alert>
    <el-alert v-if="error" type="error" :closable="false" show-icon :title="error" />
    <el-alert v-if="notice" type="success" :closable="false" show-icon :title="notice" />
    <el-alert v-if="doc?.issues.length" type="warning" :closable="false" show-icon
              :title="t('regions.issues', { issues: doc.issues.join('；') })" />

    <div v-if="doc" class="editor-layout">
      <GlassPanel :title="t('regions.mapAndRegions')">
        <template #extra>
          <span class="muted">{{ dirty ? t('regions.unsavedChanges') : t('regions.saved') }}</span>
          <el-radio-group :model-value="mode" size="small" :disabled="mode === 'draw'"
                          @update:model-value="(v) => (mode = v as RegionMode)">
            <el-radio-button value="pan">{{ t('regions.pan') }}</el-radio-button>
            <el-radio-button value="edit" :disabled="!selected || selected.polygon.length < 3">{{ t('regions.editBoundary') }}</el-radio-button>
            <el-radio-button value="target" :disabled="!selected || selected.polygon.length < 3">{{ t('regions.setTarget') }}</el-radio-button>
          </el-radio-group>
        </template>
        <div class="canvas-wrap">
          <RobotMapCanvas
            :frame="doc.frame" :editor="{ mode, regions, selectedId }" :label="t('regions.mapLabel')"
            @point="addPoint" @vertex="setVertex" @target="setTarget" @select="select"
          />
        </div>
        <p class="muted small">{{ t(`regions.hint.${mode}`) }}</p>
        <div v-if="mode === 'draw' && selected" class="actions">
          <el-button :disabled="!selected.polygon.length" @click="patch({ polygon: selected.polygon.slice(0, -1) })">
            {{ t('regions.undoVertex') }}
          </el-button>
          <el-button type="primary" :disabled="selected.polygon.length < 3" @click="mode = 'edit'">
            {{ t('regions.finishBoundary', { n: selected.polygon.length }) }}
          </el-button>
        </div>
        <p class="muted small">{{ t('regions.gridInfo', { w: doc.frame.width, h: doc.frame.height, res: doc.frame.resolution.toFixed(3) }) }}</p>
      </GlassPanel>

      <div class="side">
        <GlassPanel :title="t('regions.listTitle', { n: regions.length })">
          <template #extra>
            <el-button size="small" :disabled="mode === 'draw' || regions.length >= 200" @click="addRegion">{{ t('regions.add') }}</el-button>
          </template>
          <p v-if="!regions.length" class="muted">{{ t('regions.emptyList') }}</p>
          <div class="region-list">
            <div v-for="region in regions" :key="region.id" class="region-item" :class="{ active: selectedId === region.id }">
              <button type="button" class="region-pick" @click="select(region.id)">
                <strong>{{ region.name || t('regions.unnamed') }}</strong>
                <small>
                  {{ t('regions.vertices', { n: region.polygon.length }) }} ·
                  {{ (region.kind ?? 'work') === 'keepout' ? t('regions.kind.keepout')
                    : region.kind === 'speed' ? t('regions.kindSpeed', { n: region.speedPercent ?? 50 })
                      : region.target ? t('regions.targetSet') : t('regions.targetMissing') }}
                </small>
              </button>
              <el-button text type="danger" size="small" @click="pendingDelete = region.id">{{ t('regions.delete') }}</el-button>
            </div>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('regions.properties')">
          <template v-if="selected">
            <div class="prop-row">
              <label class="field">
                <span>{{ t('regions.name') }}</span>
                <el-input :model-value="selected.name" maxlength="64" @update:model-value="(v: string) => patch({ name: v })" />
              </label>
              <el-button @click="redraw">{{ t('regions.redraw') }}</el-button>
            </div>
            <label class="field">
              <span>{{ t('regions.kindLabel') }}</span>
              <el-select :model-value="selected.kind ?? 'work'" @update:model-value="changeKind">
                <el-option value="work" :label="t('regions.kind.work')" />
                <el-option value="keepout" :label="t('regions.kind.keepout')" />
                <el-option value="speed" :label="t('regions.kind.speed')" />
              </el-select>
            </label>
            <div v-if="selected.kind === 'speed'" class="field">
              <span>{{ t('regions.speedLabel') }}</span>
              <el-input-number :model-value="selected.speedPercent ?? 50" :min="1" :max="100" :step="1"
                               @update:model-value="(v: number | undefined) => patch({ speedPercent: Number(v) })" />
              <small class="muted">{{ t('regions.speedHint') }}</small>
            </div>
            <template v-if="!selected.kind || selected.kind === 'work'">
              <h4>{{ t('regions.targetHeading') }}</h4>
              <template v-if="selected.target">
                <PoseInputs :model-value="selected.target" @update:model-value="(p: ParkingPose) => patch({ target: p })" />
                <el-button size="small" @click="patch({ target: null })">{{ t('regions.clearTarget') }}</el-button>
              </template>
              <p v-else class="muted">{{ t('regions.targetNone') }}</p>
              <p class="muted small">{{ t('regions.targetNote') }}</p>
            </template>
            <p v-else class="muted small">{{ t('regions.zoneNote') }}</p>
            <details class="vertices">
              <summary>{{ t('regions.verticesCoords', { n: selected.polygon.length }) }}</summary>
              <div v-for="(point, index) in selected.polygon" :key="index" class="vertex-row">
                <span class="muted mono">{{ index + 1 }}</span>
                <el-input-number :model-value="Number(point[0].toFixed(4))" :step="0.01" :controls="false"
                                 @update:model-value="(v: number | undefined) => setVertex(index, [Number(v), point[1]])" />
                <el-input-number :model-value="Number(point[1].toFixed(4))" :step="0.01" :controls="false"
                                 @update:model-value="(v: number | undefined) => setVertex(index, [point[0], Number(v)])" />
                <el-button text type="danger" size="small" :disabled="selected.polygon.length <= 3 && mode !== 'draw'"
                           @click="patch({ polygon: selected.polygon.filter((_, i) => i !== index) })">✕</el-button>
              </div>
            </details>
          </template>
          <p v-else class="muted">{{ t('regions.selectHint') }}</p>
        </GlassPanel>
      </div>
    </div>

    <GlassPanel v-else>
      <div class="empty">
        <h3>{{ t('regions.pickMapTitle') }}</h3>
        <p class="muted">{{ t('regions.pickMapHint') }}</p>
      </div>
    </GlassPanel>

    <el-alert v-if="pendingDelete" type="error" :closable="false" show-icon
              :title="t('regions.deleteTitle', { name: regions.find((r) => r.id === pendingDelete)?.name ?? '' })">
      <div class="actions">
        <el-button size="small" @click="pendingDelete = null">{{ t('regions.cancelDelete') }}</el-button>
        <el-button size="small" type="danger" @click="confirmDelete">{{ t('regions.confirmDelete') }}</el-button>
      </div>
    </el-alert>

    <div v-if="doc" class="file-line">
      <span class="mono">{{ t('regions.regionsFile', { path: doc.regionsPath }) }}</span>
      <el-button size="small" @click="open(doc.path)">{{ t('regions.reload') }}</el-button>
    </div>
  </div>
</template>

<style scoped>
.regions-page { display: flex; flex-direction: column; gap: 12px; }
.toolbar { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 10px; }
.selector { display: flex; flex-direction: column; gap: 5px; font-size: 12px; color: var(--ink-2); }
.path-open { display: flex; gap: 6px; flex: 1 1 260px; max-width: 460px; }
.actions { display: flex; flex-wrap: wrap; gap: 8px; margin-left: auto; }
.intro { margin: 10px 0 0; font-size: 12.5px; color: var(--ink-2); }
.rules { margin-top: 6px; font-size: 12px; color: var(--ink-3); }
.rules p { margin: 6px 0 0; line-height: 1.7; }
.editor-layout { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(300px, 1fr); gap: 12px; align-items: start; }
@media (max-width: 1050px) { .editor-layout { grid-template-columns: 1fr; } }
.canvas-wrap { height: 480px; border-radius: 12px; overflow: hidden; }
.side { display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.muted { font-size: 12px; color: var(--ink-3); }
.small { margin: 8px 0 0; }
.region-list { display: flex; flex-direction: column; gap: 6px; max-height: 240px; overflow: auto; }
.region-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--hairline); }
.region-item.active { border-color: var(--accent); background: rgba(var(--accent-rgb), 0.08); }
.region-pick { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; text-align: left; background: none; border: none; color: var(--ink); cursor: pointer; font: inherit; }
.region-pick strong { font-size: 13px; word-break: break-all; }
.region-pick small { font-size: 11px; color: var(--ink-3); }
.prop-row { display: flex; align-items: flex-end; gap: 8px; margin-bottom: 10px; }
.field { display: flex; flex-direction: column; gap: 5px; margin-bottom: 10px; font-size: 12px; color: var(--ink-2); }
.prop-row .field { flex: 1; margin-bottom: 0; }
h4 { margin: 12px 0 8px; font-size: 13px; }
.vertices { margin-top: 12px; font-size: 12px; color: var(--ink-2); }
.vertices summary { cursor: pointer; }
.vertex-row { display: flex; align-items: center; gap: 6px; margin-top: 6px; }
.vertex-row :deep(.el-input-number) { width: 96px; }
.empty { padding: 26px 10px; text-align: center; }
.empty h3 { margin: 0 0 8px; font-size: 15px; }
.file-line { display: flex; align-items: center; gap: 10px; font-size: 12px; color: var(--ink-3); }
.file-line span { flex: 1; word-break: break-all; }
</style>
