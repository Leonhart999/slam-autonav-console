<!-- 03 场景库：内置/异常/自定义场景列表、运行单个场景、查看最近结果与证据文件 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { dateTime, duration, jobStateText, jobTone, missionTone, num, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerJobs, useMowerStatus } from '@/mower/useMower'
import type { MowerJobRun, MowerScenario } from '@/mower/types'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status } = useMowerStatus(2000)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useMowerJobs(['scenario'], 1500)

const scenarios = ref<MowerScenario[]>([])
const loaded = ref(false)
const loadError = ref('')
const filter = ref<'all' | 'standard' | 'abnormal' | 'custom'>('all')
const search = ref('')
const busy = ref('')

async function loadScenarios() {
  try {
    const response = await mowerApi.scenarios()
    scenarios.value = response.scenarios
    loadError.value = ''
  } catch (e) {
    loadError.value = errorText(e)
  } finally {
    loaded.value = true
  }
}
onMounted(() => { void loadScenarios() })

const filtered = computed(() => {
  const keyword = search.value.trim().toLowerCase()
  return scenarios.value.filter((item) => {
    if (filter.value === 'standard' && (item.abnormal || item.custom)) return false
    if (filter.value === 'abnormal' && !item.abnormal) return false
    if (filter.value === 'custom' && !item.custom) return false
    if (!keyword) return true
    return item.id.toLowerCase().includes(keyword) || item.description.toLowerCase().includes(keyword)
  })
})

const running = computed(() => !!status.value?.running)

function evidenceLabel(kind: string): string {
  if (kind === 'md') return t('common.job.markdown')
  if (kind === 'xml') return t('common.job.junit')
  if (kind === 'json') return t('common.job.json')
  const key = `common.job.${kind}`
  return te(key) ? t(key) : kind
}
function stateText(state: string | null | undefined): string {
  if (!state) return '—'
  const key = `common.missionState.${state}`
  return te(key) ? t(key) : state
}

function expectedItems(expected: Record<string, any>): string[] {
  const items: string[] = []
  if (expected.final_state) items.push(t('scenarios.expect.finalState', { state: stateText(expected.final_state) }))
  if (expected.minimum_coverage_ratio != null)
    items.push(t('scenarios.expect.minCoverage', { value: pct(expected.minimum_coverage_ratio, 0) }))
  if (expected.minimum_return_count)
    items.push(t('scenarios.expect.minReturn', { count: expected.minimum_return_count }))
  if (expected.minimum_contact_count)
    items.push(t('scenarios.expect.minContact', { count: expected.minimum_contact_count }))
  if (expected.maximum_contact_count != null)
    items.push(t('scenarios.expect.maxContact', { count: expected.maximum_contact_count }))
  if (expected.minimum_replan_count)
    items.push(t('scenarios.expect.minReplan', { count: expected.minimum_replan_count }))
  if (expected.minimum_recovery_count)
    items.push(t('scenarios.expect.minRecovery', { count: expected.minimum_recovery_count }))
  if (expected.minimum_obstacle_stop_count)
    items.push(t('scenarios.expect.minObstacleStop', { count: expected.minimum_obstacle_stop_count }))
  if (Array.isArray(expected.required_mission_states) && expected.required_mission_states.length)
    items.push(t('scenarios.expect.states', { states: expected.required_mission_states.join(' → ') }))
  if (Array.isArray(expected.required_voice_events) && expected.required_voice_events.length)
    items.push(t('scenarios.expect.voices', { events: expected.required_voice_events.join(', ') }))
  return items.length ? items : [t('scenarios.expect.none')]
}

function runScenarioRow(row: unknown) {
  return runScenario(row as MowerScenario)
}
async function runScenario(item: MowerScenario) {
  if (!running.value) {
    ElMessage.warning(t('scenarios.needRunningHint'))
    return
  }
  busy.value = item.id
  try {
    const job = await mowerApi.runScenario(item.id)
    ElMessage.success(`${item.id} · ${item.timeout_sec.toFixed(0)} s`)
    await refreshJobs()
    await show(job.id)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = ''
  }
}
async function cancelCurrent() {
  if (!activeId.value) return
  try {
    await mowerApi.cancelJob(activeId.value)
    await refreshJobs()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}
async function removeJob(id: string) {
  try {
    await ElMessageBox.confirm(t('common.job.confirmDelete'), t('common.job.delete'), { type: 'warning' })
  } catch {
    return
  }
  try {
    await mowerApi.deleteJob(id)
    await refreshJobs()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

const latestRun = computed<MowerJobRun | null>(() => detail.value?.runs?.[0] ?? null)
const evidenceFiles = computed(() => Object.entries(latestRun.value?.files || {}))
function go(path: string) {
  void router.push(path)
}
</script>

<template>
  <div class="mower-page">
    <div v-if="status && !running" class="mower-banner">
      {{ t('scenarios.needRunningHint') }}
      <el-button class="push" size="small" type="primary" @click="go('/mower/overview')">{{ t('common.startToUse') }}</el-button>
    </div>

    <GlassPanel :title="t('scenarios.title')" :tip="t('scenarios.hint')">
      <template #extra>
        <el-radio-group v-model="filter" size="small">
          <el-radio-button value="all">{{ t('scenarios.all') }}</el-radio-button>
          <el-radio-button value="standard">{{ t('scenarios.standard') }}</el-radio-button>
          <el-radio-button value="abnormal">{{ t('scenarios.abnormal') }}</el-radio-button>
          <el-radio-button value="custom">{{ t('scenarios.custom') }}</el-radio-button>
        </el-radio-group>
        <el-input v-model="search" :placeholder="t('scenarios.search')" size="small" clearable style="width: 210px" />
        <el-button size="small" @click="loadScenarios">{{ t('scenarios.refresh') }}</el-button>
      </template>
      <div v-if="loadError" class="mower-banner danger">{{ t('scenarios.loadFailed', { reason: loadError }) }}</div>
      <el-table v-else :data="filtered" size="small" max-height="460">
        <el-table-column label="ID" min-width="200">
          <template #default="{ row }">
            <span class="mono" style="font-weight: 600">{{ row.id }}</span>
            <span v-if="row.abnormal" class="chip warning" style="margin-left: 6px">{{ row.custom ? t('scenarios.custom') : t('scenarios.abnormal') }}</span>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.description')" min-width="260">
          <template #default="{ row }"><span style="font-size: 12.5px">{{ row.description }}</span></template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.expected')" min-width="220">
          <template #default="{ row }">
            <div class="mower-expect">
              <div v-for="(text, index) in expectedItems(row.expected)" :key="index">· {{ text }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.timeout')" width="88">
          <template #default="{ row }"><span class="mono">{{ row.timeout_sec.toFixed(0) }} s</span></template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.events')" width="64">
          <template #default="{ row }"><span class="mono">{{ row.event_count }}</span></template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.action')" width="126" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" :loading="busy === row.id" :disabled="!running || !!activeId" @click.stop="runScenarioRow(row)">
              {{ activeId && detail?.params?.scenario_id === row.id ? t('scenarios.runningNow') : t('scenarios.run') }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="loaded && !filtered.length" class="mower-empty">{{ t('scenarios.empty') }}</div>
    </GlassPanel>

    <div class="mower-cols">
      <GlassPanel :title="t('scenarios.result.title')">
        <template #extra>
          <el-button v-if="activeId && detail?.id === activeId" size="small" @click="cancelCurrent">{{ t('scenarios.cancel') }}</el-button>
        </template>
        <div v-if="!detail" class="mower-empty">{{ t('scenarios.result.noResult') }}</div>
        <template v-else>
          <div class="mower-chips" style="margin-bottom: 10px; align-items: center">
            <span class="chip" :class="jobTone(detail.state)">{{ jobStateText(detail.state, t) }}</span>
            <span class="chip info mono">{{ detail.title }}</span>
            <span class="chip info">{{ dateTime(detail.started_at) }}</span>
            <span v-if="detail.error" class="chip danger">{{ detail.error }}</span>
          </div>
          <template v-if="latestRun">
            <div class="mower-stat-grid">
              <div class="mower-stat" :class="latestRun.passed ? 'ok' : 'bad'">
                <div class="label">{{ t('scenarios.result.finalState') }}</div>
                <div class="value"><span class="chip" :class="missionTone(latestRun.final_state)">{{ stateText(latestRun.final_state) }}</span></div>
                <div class="sub">{{ latestRun.passed ? t('scenarios.result.passed') : t('scenarios.result.failed') }}</div>
              </div>
              <div class="mower-stat"><div class="label">{{ t('scenarios.result.coverage') }}</div><div class="value mono">{{ pct(latestRun.coverage_ratio) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('scenarios.result.duration') }}</div><div class="value mono">{{ duration(latestRun.duration_sec) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('scenarios.result.distance') }}</div><div class="value mono">{{ num(latestRun.traveled_distance) }} m</div></div>
              <div class="mower-stat"><div class="label">{{ t('scenarios.result.contact') }}</div><div class="value mono">{{ latestRun.contact_count }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('scenarios.result.exitCode') }}</div><div class="value mono">{{ latestRun.exit_code ?? '—' }}</div></div>
            </div>
            <p v-if="latestRun.message" class="mower-hint" style="margin-top: 10px">{{ latestRun.message }}</p>
            <div v-if="latestRun.mission_states?.length" class="mower-section-title">{{ t('scenarios.result.states') }}</div>
            <div v-if="latestRun.mission_states?.length" class="mower-chips">
              <span v-for="(state, index) in latestRun.mission_states" :key="index" class="chip info mono">{{ state }}</span>
            </div>
            <div v-if="latestRun.voice_events?.length" class="mower-section-title">{{ t('scenarios.result.voices') }}</div>
            <div v-if="latestRun.voice_events?.length" class="mower-chips">
              <span v-for="(event, index) in latestRun.voice_events" :key="index" class="chip primary">{{ event }}</span>
            </div>
            <div v-if="latestRun.missing_mission_states?.length || latestRun.missing_voice_events?.length" class="mower-banner" style="margin-top: 10px">
              <span>{{ t('scenarios.result.missingStates') }}: {{ (latestRun.missing_mission_states || []).join(', ') || t('common.none') }}</span>
              <span>{{ t('scenarios.result.missingVoices') }}: {{ (latestRun.missing_voice_events || []).join(', ') || t('common.none') }}</span>
            </div>
            <div v-if="evidenceFiles.length" class="mower-section-title">{{ t('scenarios.result.evidence') }}</div>
            <div v-if="evidenceFiles.length" class="mower-chips">
              <a v-for="[kind, path] in evidenceFiles" :key="kind" class="mower-link" :href="mowerApi.evidenceUrl(path)" target="_blank" rel="noopener">
                {{ evidenceLabel(kind) }} ↗
              </a>
            </div>
            <div v-if="latestRun.stdout_tail?.length" class="mower-section-title">{{ t('scenarios.result.stdout') }}</div>
            <pre v-if="latestRun.stdout_tail?.length" class="mower-monitor">{{ latestRun.stdout_tail.join('\n') }}</pre>
          </template>
          <template v-else-if="detail.log?.length">
            <pre class="mower-monitor">{{ detail.log.join('\n') }}</pre>
          </template>
        </template>
      </GlassPanel>

      <GlassPanel :title="t('scenarios.history')">
        <el-table :data="jobs" size="small" max-height="420" highlight-current-row @row-click="(row: { id: string }) => show(row.id)">
          <el-table-column :label="t('common.job.start')" width="112">
            <template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template>
          </el-table-column>
          <el-table-column label="ID" min-width="150">
            <template #default="{ row }"><span class="mono">{{ row.title }}</span></template>
          </el-table-column>
          <el-table-column :label="t('common.job.progress')" width="100">
            <template #default="{ row }">
              <span class="chip" :class="jobTone(row.state)">{{ jobStateText(row.state, t) }}</span>
            </template>
          </el-table-column>
          <el-table-column :label="t('scenarios.result.passed')" width="84">
            <template #default="{ row }">
              <span v-if="row.summary?.passed === true" class="chip success">{{ t('scenarios.result.passed') }}</span>
              <span v-else-if="row.summary?.passed === false" class="chip danger">{{ t('scenarios.result.failed') }}</span>
              <span v-else>—</span>
            </template>
          </el-table-column>
          <el-table-column label="" width="60" align="right">
            <template #default="{ row }">
              <el-button link type="danger" size="small" :disabled="row.state === 'running'" @click.stop="removeJob(row.id)">{{ t('common.job.delete') }}</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div v-if="!jobs.length" class="mower-empty">{{ t('common.job.noJobs') }}</div>
      </GlassPanel>
    </div>
  </div>
</template>
