<!-- 实车运行监视（移植自 desktop_app RuntimeMonitorPage.tsx）：
     调用 fishos tools/run-monitor.sh（fanmao_device.monitor）只读查看 ROS 节点/话题/服务/动作及单话题实时样本。 -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import { useRobotStore } from '@/robot/store'
import type { MonitorKind, MonitorResource, MonitorSnapshot } from '@/robot/types'

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const KINDS: MonitorKind[] = ['node', 'topic', 'service', 'action']

const snapshot = ref<MonitorSnapshot | null>(null)
const category = ref<MonitorKind>('topic')
const selection = ref<{ kind: MonitorKind; name: string } | null>(null)
const paused = ref(false)
const search = ref('')
const error = ref('')
const loading = ref(true)
let initialSelection = false
let refreshNext = true
let active = true
let timer: ReturnType<typeof setTimeout> | undefined

const errText = (e: unknown) => fishosError(e) ?? errorText(e)
const resources = computed(() => snapshot.value?.resources ?? [])
const filtered = computed(() => resources.value.filter((resource) =>
  resource.kind === category.value &&
  `${resource.name} ${resource.types.join(' ')}`.toLowerCase().includes(search.value.toLowerCase())))
const detail = computed(() => {
  const sel = selection.value
  const d = snapshot.value?.detail
  return sel && d && d.resource.kind === sel.kind && d.resource.name === sel.name ? d : null
})
const sample = computed(() => {
  const sel = selection.value
  const s = snapshot.value?.sample
  return sel && sel.kind === 'topic' && s?.topic === sel.name ? s : null
})
const countByKind = (kind: MonitorKind) => resources.value.filter((r) => r.kind === kind).length
const pretty = computed(() => {
  try {
    return JSON.stringify(sample.value?.message ?? null, null, 2)
  } catch {
    return String(sample.value?.message)
  }
})

async function poll() {
  if (!active) return
  let delay = 800
  const requested = selection.value
  const refresh = refreshNext
  refreshNext = false
  try {
    const result = await robotApi.monitorSnapshot(requested, refresh)
    if (!active) return
    if (!paused.value && JSON.stringify(requested) === JSON.stringify(selection.value)) {
      snapshot.value = result
      error.value = ''
      loading.value = false
      if (!initialSelection) {
        initialSelection = true
        const first = result.resources.find((r) => r.kind === 'topic' && r.name === '/scan') ??
          result.resources.find((r) => r.kind === 'topic')
        if (first) selection.value = { kind: first.kind, name: first.name }
      }
    }
  } catch (e) {
    if (!active) return
    delay = 4000
    error.value = errText(e)
    loading.value = false
  } finally {
    if (active) timer = setTimeout(() => void poll(), delay)
  }
}

function choose(resource: MonitorResource) {
  initialSelection = true
  selection.value = { kind: resource.kind, name: resource.name }
  paused.value = false
  category.value = resource.kind
}
function changeCategory(kind: MonitorKind) {
  initialSelection = true
  category.value = kind
  selection.value = null
  paused.value = false
}
function refreshDirectory() {
  refreshNext = true
  paused.value = false
  void poll()
}
function togglePause() {
  paused.value = !paused.value
  if (!paused.value) void poll()
}
function chooseRow(row: unknown) { choose(row as MonitorResource) }
function observedRow(row: unknown) { return observed(row as MonitorResource) }
function observed(resource: MonitorResource): string {
  if (resource.kind !== 'topic' || selection.value?.name !== resource.name) return t('rmon.observed')
  const s = sample.value
  if (!s?.count) return t('rmon.notObserved')
  return s.ageMs != null && s.ageMs <= 2000 ? t('rmon.recent') : t('rmon.noRecent')
}

onMounted(() => {
  void store.ensure()
  timer = setTimeout(() => void poll(), 0)
})
onBeforeUnmount(() => {
  active = false
  if (timer) clearTimeout(timer)
  void robotApi.stopMonitor().catch(() => {})
})
</script>

<template>
  <div class="robot-page rmon">
    <GlassPanel>
      <div class="toolbar">
        <span class="state" :class="{ bad: !!error }">
          {{ error ? t('rmon.error') : loading ? t('rmon.loading') : paused ? t('rmon.paused') : t('rmon.live') }} · {{ t('rmon.readonly') }}
        </span>
        <span class="muted">{{ t('rmon.domain') }} <b class="mono">{{ snapshot?.domainId ?? robot.config?.domainId ?? '—' }}</b></span>
        <el-input v-model="search" :placeholder="t('rmon.search')" clearable style="max-width: 240px" />
        <el-button @click="refreshDirectory">{{ t('rmon.refresh') }}</el-button>
        <el-button @click="togglePause">{{ paused ? t('rmon.resume') : t('rmon.pause') }}</el-button>
      </div>
    </GlassPanel>
    <el-alert v-if="error" type="error" :closable="false" show-icon :title="error" />
    <el-alert v-if="snapshot?.error" type="warning" :closable="false" show-icon :title="snapshot.error" />
    <el-alert v-if="snapshot?.truncated" type="warning" :closable="false" show-icon :title="t('rmon.truncated')" />

    <div class="monitor-layout">
      <GlassPanel :title="t('rmon.directory')">
        <div class="kinds">
          <button v-for="kind in KINDS" :key="kind" type="button" class="kind" :class="{ active: category === kind }"
                  @click="changeCategory(kind)">
            <span>{{ t(`rmon.kind.${kind}`) }}</span><b class="mono">{{ countByKind(kind) }}</b>
          </button>
        </div>
        <p class="muted small">{{ t('rmon.note') }}</p>
      </GlassPanel>

      <GlassPanel :title="t(`rmon.kind.${category}`)">
        <template #extra><span class="muted">{{ t('rmon.found', { n: filtered.length }) }}</span></template>
        <p v-if="!filtered.length" class="muted">{{ t('rmon.empty') }}</p>
        <el-table v-else :data="filtered" size="small" max-height="460" @row-click="chooseRow">
          <el-table-column :label="t('rmon.colName')" min-width="220" show-overflow-tooltip>
            <template #default="{ row }">
              <button type="button" class="link" :class="{ active: selection?.kind === row.kind && selection?.name === row.name }"
                      @click.stop="chooseRow(row)">{{ row.name }}</button>
            </template>
          </el-table-column>
          <el-table-column :label="t('rmon.colType')" min-width="170" show-overflow-tooltip>
            <template #default="{ row }"><span class="mono small">{{ row.types.join(' · ') || '—' }}</span></template>
          </el-table-column>
          <el-table-column v-if="category === 'topic'" :label="t('rmon.colPubSub')" width="110">
            <template #default="{ row }">{{ row.publishers ?? '—' }} / {{ row.subscribers ?? '—' }}</template>
          </el-table-column>
          <el-table-column :label="t('rmon.colStatus')" width="130">
            <template #default="{ row }">{{ observedRow(row) }}</template>
          </el-table-column>
        </el-table>
      </GlassPanel>

      <GlassPanel :title="t('rmon.detail')">
        <p v-if="!selection" class="muted">{{ t('rmon.selectHint') }}</p>
        <template v-else>
          <h4 class="mono">{{ selection.name }}</h4>
          <template v-if="detail">
            <el-alert v-if="detail.error" type="warning" :closable="false" :title="detail.error" />
            <h5>{{ t('rmon.endpoints') }}</h5>
            <p v-if="!detail.endpoints.length" class="muted">—</p>
            <ul class="endpoints">
              <li v-for="(item, index) in detail.endpoints" :key="index">
                <span class="role">{{ item.role }}</span>
                <span class="mono">{{ item.node }}</span>
                <small v-if="item.qos" class="muted">{{ Object.entries(item.qos).map(([k, v]) => `${k}=${v}`).join(' ') }}</small>
              </li>
            </ul>
            <h5>{{ t('rmon.relations') }}</h5>
            <p v-if="!detail.relations.length" class="muted">—</p>
            <ul class="endpoints">
              <li v-for="(item, index) in detail.relations" :key="index">
                <span class="role">{{ item.role }}</span>
                <span class="mono">{{ item.kind }} {{ item.name }}</span>
              </li>
            </ul>
          </template>
          <template v-if="selection.kind === 'topic'">
            <h5>{{ t('rmon.sample') }}</h5>
            <p v-if="sample?.error" class="bad small">{{ sample.error }}</p>
            <p v-if="sample" class="sample-stats mono small">
              {{ t('rmon.hz') }} {{ sample.hz.toFixed(2) }} Hz · {{ t('rmon.count') }} {{ sample.count }} ·
              {{ t('rmon.age') }} {{ sample.ageMs != null ? `${(sample.ageMs / 1000).toFixed(1)} s` : '—' }}
            </p>
            <p v-if="!sample?.count" class="muted">{{ t('rmon.waitingData') }}</p>
            <pre v-else class="json mono">{{ pretty }}</pre>
          </template>
        </template>
      </GlassPanel>
    </div>
  </div>
</template>

<style scoped>
.rmon { display: flex; flex-direction: column; gap: 10px; }
.toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
.state { font-size: 12.5px; font-weight: 600; color: var(--ok); }
.state.bad { color: var(--bad); }
.muted { font-size: 12px; color: var(--ink-3); }
.small { margin: 6px 0 0; }
.monitor-layout { display: grid; grid-template-columns: 190px minmax(0, 1.1fr) minmax(260px, 1fr); gap: 12px; align-items: start; }
@media (max-width: 1150px) { .monitor-layout { grid-template-columns: 1fr; } }
.kinds { display: flex; flex-direction: column; gap: 4px; }
.kind { display: flex; align-items: center; justify-content: space-between; padding: 8px 10px; border-radius: 9px; border: none; background: transparent; color: var(--ink-2); font: inherit; font-size: 13px; cursor: pointer; }
.kind:hover { background: var(--hairline); }
.kind.active { background: rgba(var(--accent-rgb), 0.12); color: var(--accent); font-weight: 600; }
.link { border: none; background: none; padding: 0; color: var(--ink); font: inherit; font-size: 12.5px; cursor: pointer; text-align: left; word-break: break-all; }
.link:hover, .link.active { color: var(--accent); }
h4 { margin: 0 0 10px; font-size: 13px; word-break: break-all; }
h5 { margin: 12px 0 6px; font-size: 12px; color: var(--ink-2); }
.endpoints { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; font-size: 12px; }
.endpoints li { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: baseline; }
.role { padding: 0 6px; border-radius: 6px; background: rgba(var(--tint-rgb), 0.08); font-size: 11px; color: var(--ink-2); }
.sample-stats { margin: 4px 0; color: var(--ink-2); }
.bad { color: var(--bad); }
.json { margin: 6px 0 0; padding: 10px; border-radius: 10px; background: rgba(var(--tint-rgb), 0.05); font-size: 11px; line-height: 1.55; max-height: 300px; overflow: auto; white-space: pre-wrap; word-break: break-all; }
</style>
