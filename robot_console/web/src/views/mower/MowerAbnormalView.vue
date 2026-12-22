<!-- 08 异常场景仿真：内置异常场景（定位漂移/跳变、障碍识别失效、幻影障碍、安全联锁）与自定义异常场景生成运行 -->
<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { dateTime, duration, jobStateText, jobTone, missionTone, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerJobs, useMowerStatus } from '@/mower/useMower'
import type { MowerScenario } from '@/mower/types'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status } = useMowerStatus(2000)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useMowerJobs(['abnormal'], 1500)

const scenarios = ref<MowerScenario[]>([])
const busy = ref('')
const FAULT_TYPES = ['localization_drift', 'localization_jump', 'perception_blind_dynamic', 'perception_blind_all',
  'phantom_obstacle', 'estop', 'bumper', 'tilted']

const customForm = ref({
  name: 'my_abnormal', fault_type: 'localization_drift', description: '',
  at_sec: 1, drift_x: 0, drift_y: 0.1, drift_yaw: 0, jump_x: 1.5, jump_y: 1.2, jump_yaw: 0.6,
  spawn_at: 4, distance: 0.4, radius: 0.18, hold_sec: 2.5, timeout_sec: 150,
  expected_final: 'ABORTED', expected_coverage: 0, expected_min_contact: 0,
  limit_max_contact: false, expected_max_contact: 0,
})

const running = computed(() => !!status.value?.running)
const presets = computed(() => scenarios.value.filter((s) => s.abnormal && !s.custom))

async function loadScenarios() {
  try {
    scenarios.value = (await mowerApi.scenarios()).scenarios
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}
onMounted(() => { void loadScenarios() })

// 切换异常类型时给出合理的默认判定条件
watch(() => customForm.value.fault_type, (type) => {
  if (type === 'localization_drift' || type === 'localization_jump') {
    customForm.value.expected_final = 'ABORTED'; customForm.value.expected_min_contact = 0
  } else if (type === 'perception_blind_dynamic' || type === 'perception_blind_all') {
    customForm.value.expected_final = 'COMPLETED'; customForm.value.expected_min_contact = 1
    customForm.value.expected_coverage = 0.05
  } else if (type === 'phantom_obstacle') {
    customForm.value.expected_final = 'COMPLETED'; customForm.value.expected_min_contact = 0
    customForm.value.expected_coverage = 0.05
  } else {
    customForm.value.expected_final = 'ABORTED'; customForm.value.expected_min_contact = 0
    customForm.value.expected_coverage = 0
  }
})

function stateText(state: string | null | undefined): string {
  if (!state) return '—'
  const key = `common.missionState.${state}`
  return te(key) ? t(key) : state
}
const faultLabel = (type: string) => {
  const key = `abnormal.fault.${type}`
  return te(key) ? t(key) : type
}
const faultDesc = (type: string) => {
  const key = `abnormal.fault.desc.${type}`
  return te(key) ? t(key) : ''
}

function buildCustomBody() {
  const f = customForm.value
  const params: Record<string, unknown> = { timeout_sec: f.timeout_sec }
  if (f.fault_type === 'localization_drift') {
    params.at_sec = f.at_sec; params.drift_x = f.drift_x; params.drift_y = f.drift_y; params.drift_yaw = f.drift_yaw
  } else if (f.fault_type === 'localization_jump') {
    params.at_sec = f.at_sec; params.jump_x = f.jump_x; params.jump_y = f.jump_y; params.jump_yaw = f.jump_yaw
  } else if (f.fault_type === 'perception_blind_dynamic' || f.fault_type === 'perception_blind_all') {
    params.at_sec = f.at_sec; params.spawn_at = f.spawn_at; params.distance = f.distance; params.radius = f.radius
  } else if (f.fault_type === 'phantom_obstacle') {
    params.at_sec = f.at_sec; params.hold_sec = f.hold_sec; params.distance = f.distance; params.radius = f.radius
  } else {
    params.at_sec = f.at_sec
  }
  const expected: Record<string, unknown> = {
    final_state: f.expected_final,
    minimum_coverage_ratio: f.expected_coverage,
    minimum_contact_count: f.expected_min_contact,
  }
  if (f.limit_max_contact) expected.maximum_contact_count = f.expected_max_contact
  return { name: f.name, fault_type: f.fault_type, description: f.description, params, expected }
}

function runPresetRow(row: unknown) {
  return runPreset(row as MowerScenario)
}
async function runPreset(item: MowerScenario) {
  if (!running.value) { ElMessage.warning(t('common.needRunning')); return }
  busy.value = item.id
  try {
    const job = await mowerApi.runAbnormal({ scenario_id: item.id })
    await refreshJobs()
    await show(job.id)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = ''
  }
}
async function runCustom() {
  if (!running.value) { ElMessage.warning(t('common.needRunning')); return }
  busy.value = 'custom'
  try {
    const job = await mowerApi.runAbnormal({ custom: buildCustomBody() })
    ElMessage.success(job.title)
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

const latestRun = computed(() => detail.value?.runs?.[0] ?? null)
const evidenceFiles = computed(() => {
  const files: Record<string, string> = { ...(latestRun.value?.files || {}) }
  if (latestRun.value?.generated_file) files.yaml = latestRun.value.generated_file
  return Object.entries(files)
})
const missingItems = computed(() => {
  const run = latestRun.value
  if (!run) return []
  const items: string[] = []
  for (const item of run.missing_mission_states || []) items.push(`state: ${item}`)
  for (const item of run.missing_voice_events || []) items.push(`voice: ${item}`)
  return items
})
function go(path: string) {
  void router.push(path)
}
</script>

<template>
  <div class="mower-page">
    <div v-if="status && !running" class="mower-banner">
      {{ t('common.needRunning') }}
      <el-button class="push" size="small" type="primary" @click="go('/mower/overview')">{{ t('common.startToUse') }}</el-button>
    </div>

    <GlassPanel :title="t('abnormal.presets.title')" :tip="t('abnormal.presets.hint')">
      <el-table :data="presets" size="small">
        <el-table-column label="ID" min-width="200">
          <template #default="{ row }">
            <span class="mono" style="font-weight: 600">{{ row.id }}</span>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.description')" min-width="250">
          <template #default="{ row }"><span style="font-size: 12.5px">{{ row.description }}</span></template>
        </el-table-column>
        <el-table-column :label="t('abnormal.presets.events')" min-width="200">
          <template #default="{ row }">
            <div class="mower-chips">
              <span v-for="(event, index) in row.events" :key="index" class="chip info mono">{{ event.at_sec }}s · {{ event.type }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column :label="t('abnormal.presets.expected')" min-width="170">
          <template #default="{ row }">
            <div class="mower-chips">
              <span v-if="row.expected?.final_state" class="chip" :class="missionTone(row.expected.final_state)">{{ stateText(row.expected.final_state) }}</span>
              <span v-if="row.expected?.minimum_coverage_ratio" class="chip info">cov ≥ {{ pct(row.expected.minimum_coverage_ratio, 0) }}</span>
              <span v-if="row.expected?.minimum_contact_count" class="chip warning">contact ≥ {{ row.expected.minimum_contact_count }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.col.action')" width="110" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" :loading="busy === row.id" :disabled="!running || !!activeId" @click="runPresetRow(row)">
              {{ t('abnormal.presets.run') }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="!presets.length" class="mower-empty">{{ t('scenarios.empty') }}</div>
    </GlassPanel>

    <GlassPanel :title="t('abnormal.custom.title')" :tip="t('abnormal.custom.hint')">
      <div class="mower-form">
        <label class="mower-field">
          <span>{{ t('abnormal.custom.name') }}</span>
          <el-input v-model="customForm.name" size="small" :placeholder="t('abnormal.custom.namePlaceholder')" />
        </label>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.faultType') }}</span>
          <el-select v-model="customForm.fault_type" size="small">
            <el-option v-for="item in FAULT_TYPES" :key="item" :value="item" :label="faultLabel(item)" />
          </el-select>
        </label>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.atSec') }}</span>
          <el-input-number v-model="customForm.at_sec" :min="0" :max="120" :step="0.5" :precision="1" size="small" controls-position="right" />
        </label>
        <template v-if="customForm.fault_type === 'localization_drift'">
          <label class="mower-field"><span>{{ t('abnormal.custom.driftX') }}</span><el-input-number v-model="customForm.drift_x" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.driftY') }}</span><el-input-number v-model="customForm.drift_y" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.driftYaw') }}</span><el-input-number v-model="customForm.drift_yaw" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
        </template>
        <template v-else-if="customForm.fault_type === 'localization_jump'">
          <label class="mower-field"><span>{{ t('abnormal.custom.jumpX') }}</span><el-input-number v-model="customForm.jump_x" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.jumpY') }}</span><el-input-number v-model="customForm.jump_y" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.jumpYaw') }}</span><el-input-number v-model="customForm.jump_yaw" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
        </template>
        <template v-else-if="customForm.fault_type === 'perception_blind_dynamic' || customForm.fault_type === 'perception_blind_all'">
          <label class="mower-field"><span>{{ t('abnormal.custom.spawnAt') }}</span><el-input-number v-model="customForm.spawn_at" :min="0" :max="120" :step="0.5" :precision="1" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.distance') }}</span><el-input-number v-model="customForm.distance" :min="0.25" :max="2" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.radius') }}</span><el-input-number v-model="customForm.radius" :min="0.05" :max="1" :step="0.01" :precision="2" size="small" controls-position="right" /></label>
        </template>
        <template v-else-if="customForm.fault_type === 'phantom_obstacle'">
          <label class="mower-field"><span>{{ t('abnormal.custom.distance') }}</span><el-input-number v-model="customForm.distance" :min="0.1" :max="2" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.radius') }}</span><el-input-number v-model="customForm.radius" :min="0.05" :max="2" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('abnormal.custom.holdSec') }}</span><el-input-number v-model="customForm.hold_sec" :min="0.5" :max="60" :step="0.5" :precision="1" size="small" controls-position="right" /></label>
        </template>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.expectedFinal') }}</span>
          <el-select v-model="customForm.expected_final" size="small">
            <el-option value="ABORTED" :label="stateText('ABORTED')" />
            <el-option value="COMPLETED" :label="stateText('COMPLETED')" />
            <el-option value="CANCELED" :label="stateText('CANCELED')" />
          </el-select>
        </label>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.expectedCoverage') }}</span>
          <el-input-number v-model="customForm.expected_coverage" :min="0" :max="1" :step="0.05" :precision="2" size="small" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.expectedMinContact') }}</span>
          <el-input-number v-model="customForm.expected_min_contact" :min="0" :max="100" :step="1" size="small" controls-position="right" />
        </label>
        <label class="mower-field check">
          <el-checkbox v-model="customForm.limit_max_contact" size="small">{{ t('abnormal.custom.expectedMaxContact') }}</el-checkbox>
        </label>
        <label v-if="customForm.limit_max_contact" class="mower-field">
          <span>{{ t('abnormal.custom.expectedMaxContact') }}</span>
          <el-input-number v-model="customForm.expected_max_contact" :min="0" :max="100" :step="1" size="small" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('abnormal.custom.timeout') }}</span>
          <el-input-number v-model="customForm.timeout_sec" :min="10" :max="600" :step="10" size="small" controls-position="right" />
        </label>
        <label class="mower-field" style="grid-column: span 2">
          <span>{{ t('abnormal.custom.description') }}</span>
          <el-input v-model="customForm.description" size="small" :placeholder="t('abnormal.custom.descPlaceholder')" />
        </label>
      </div>
      <p class="mower-hint" style="margin-top: 8px">{{ faultDesc(customForm.fault_type) }} {{ t('abnormal.custom.durationHint') }} {{ t('abnormal.custom.holdHint') }}</p>
      <div class="mower-actions">
        <el-button type="primary" :loading="busy === 'custom'" :disabled="!running || !!activeId" @click="runCustom">{{ t('abnormal.custom.start') }}</el-button>
        <el-button v-if="activeId" type="danger" plain @click="cancelCurrent">{{ t('scenarios.cancel') }}</el-button>
      </div>
    </GlassPanel>

    <div v-if="detail" class="mower-cols">
      <GlassPanel :title="t('abnormal.result.title')">
        <div v-if="!latestRun && !detail.log?.length" class="mower-empty">{{ t('abnormal.result.empty') }}</div>
        <template v-else>
          <div class="mower-chips" style="margin-bottom: 10px; align-items: center">
            <span class="chip" :class="jobTone(detail.state)">{{ jobStateText(detail.state, t) }}</span>
            <span class="chip info mono">{{ detail.title }}</span>
            <span class="chip info mono">{{ dateTime(detail.started_at) }}</span>
            <span v-if="detail.error" class="chip danger">{{ detail.error }}</span>
          </div>
          <template v-if="latestRun">
            <div class="mower-stat-grid">
              <div class="mower-stat" :class="latestRun.passed ? 'ok' : 'bad'">
                <div class="label">{{ t('abnormal.result.finalState') }}</div>
                <div class="value"><span class="chip" :class="missionTone(latestRun.final_state)">{{ stateText(latestRun.final_state) }}</span></div>
                <div class="sub">{{ latestRun.passed ? t('abnormal.result.passed') : t('abnormal.result.failed') }}</div>
              </div>
              <div class="mower-stat"><div class="label">{{ t('abnormal.result.coverage') }}</div><div class="value mono">{{ pct(latestRun.coverage_ratio) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('abnormal.result.duration') }}</div><div class="value mono">{{ duration(latestRun.duration_sec) }}</div></div>
              <div class="mower-stat" :class="latestRun.contact_count ? 'warn' : ''"><div class="label">{{ t('abnormal.result.contact') }}</div><div class="value mono">{{ latestRun.contact_count }}</div></div>
            </div>
            <p v-if="latestRun.message" class="mower-hint" style="margin-top: 10px">{{ latestRun.message }}</p>
            <div v-if="latestRun.mission_states?.length" class="mower-section-title">{{ t('abnormal.result.states') }}</div>
            <div v-if="latestRun.mission_states?.length" class="mower-chips">
              <span v-for="(item, index) in latestRun.mission_states" :key="index" class="chip info mono">{{ item }}</span>
            </div>
            <div v-if="latestRun.voice_events?.length" class="mower-section-title">{{ t('abnormal.result.voices') }}</div>
            <div v-if="latestRun.voice_events?.length" class="mower-chips">
              <span v-for="(item, index) in latestRun.voice_events" :key="index" class="chip primary">{{ item }}</span>
            </div>
            <template v-if="missingItems.length">
              <div class="mower-section-title">{{ t('abnormal.result.missing') }}</div>
              <div class="mower-chips">
                <span v-for="item in missingItems" :key="item" class="chip danger mono">{{ item }}</span>
              </div>
            </template>
            <template v-if="evidenceFiles.length">
              <div class="mower-section-title">{{ t('abnormal.result.evidence') }}</div>
              <div class="mower-chips">
                <a v-for="[kind, path] in evidenceFiles" :key="kind" class="mower-link" :href="mowerApi.evidenceUrl(path)" target="_blank" rel="noopener">
                  {{ kind === 'yaml' ? t('abnormal.result.yaml') : kind === 'md' ? t('common.job.markdown') : kind === 'xml' ? t('common.job.junit') : kind === 'json' ? t('common.job.json') : kind }} ↗
                </a>
              </div>
            </template>
            <div v-if="latestRun.stdout_tail?.length" class="mower-section-title">{{ t('scenarios.result.stdout') }}</div>
            <pre v-if="latestRun.stdout_tail?.length" class="mower-monitor">{{ latestRun.stdout_tail.join('\n') }}</pre>
          </template>
          <pre v-else class="mower-monitor">{{ (detail.log || []).join('\n') }}</pre>
        </template>
      </GlassPanel>

      <GlassPanel :title="t('abnormal.history')">
        <el-table :data="jobs" size="small" max-height="420" highlight-current-row @row-click="(row: { id: string }) => show(row.id)">
          <el-table-column :label="t('common.job.start')" width="112"><template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template></el-table-column>
          <el-table-column label="ID" min-width="150">
            <template #default="{ row }">
              <span class="mono">{{ row.title }}</span>
              <span v-if="row.summary?.final_state" class="chip" :class="missionTone(row.summary.final_state)" style="margin-left: 6px">{{ stateText(row.summary.final_state) }}</span>
            </template>
          </el-table-column>
          <el-table-column :label="t('common.job.progress')" width="104"><template #default="{ row }"><span class="chip" :class="jobTone(row.state)">{{ jobStateText(row.state, t) }}</span></template></el-table-column>
          <el-table-column :label="t('abnormal.result.passed')" width="84">
            <template #default="{ row }">
              <span v-if="row.summary?.passed === true" class="chip success">{{ t('abnormal.result.passed') }}</span>
              <span v-else-if="row.summary?.passed === false" class="chip danger">{{ t('abnormal.result.failed') }}</span>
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
