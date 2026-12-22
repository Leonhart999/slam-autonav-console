<!-- 05 可靠性测试：多场景重复执行，统计通过率、耗时分布、最长连续失败与分场景结果 -->
<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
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
const { jobs, detail, activeId, refresh: refreshJobs, show } = useMowerJobs(['reliability'], 1500)

const scenarios = ref<MowerScenario[]>([])
const selected = ref<string[]>([])
const repeat = ref(3)
const stopOnFailure = ref(false)
const settle = ref(1)
const busy = ref(false)
const now = ref(Date.now() / 1000)
const tick = window.setInterval(() => (now.value = Date.now() / 1000), 1000)
onUnmounted(() => window.clearInterval(tick))

onMounted(async () => {
  try {
    const response = await mowerApi.scenarios()
    scenarios.value = response.scenarios
  } catch (e) {
    ElMessage.error(errorText(e))
  }
})

const running = computed(() => !!status.value?.running)
const standardScenarios = computed(() => scenarios.value.filter((s) => !s.abnormal))
const abnormalScenarios = computed(() => scenarios.value.filter((s) => s.abnormal))
const totalRuns = computed(() => selected.value.length * repeat.value)
const isActive = computed(() => !!detail.value && detail.value.kind === 'reliability' && detail.value.state === 'running')
const summary = computed(() => (detail.value?.state !== 'running' ? detail.value?.summary || null : null))
const elapsed = computed(() => {
  if (!detail.value) return 0
  const end = detail.value.finished_at || now.value
  return Math.max(0, end - detail.value.started_at)
})
const progressPercent = computed(() => {
  const progress = detail.value?.progress
  if (!progress?.total) return 0
  return Math.min(100, (progress.done / progress.total) * 100)
})

function stateText(state: string | null | undefined): string {
  if (!state) return '—'
  const key = `common.missionState.${state}`
  return te(key) ? t(key) : state
}
function quickSelect(kind: 'short' | 'all' | 'abnormal') {
  if (kind === 'short') selected.value = ['estop_during_mowing', 'phantom_obstacle'].filter((id) => scenarios.value.some((s) => s.id === id))
  else if (kind === 'all') selected.value = scenarios.value.map((s) => s.id)
  else selected.value = abnormalScenarios.value.map((s) => s.id)
}

async function startTest() {
  if (!selected.value.length) {
    ElMessage.warning(t('reliability.form.needOne'))
    return
  }
  busy.value = true
  try {
    const job = await mowerApi.runReliability({
      scenarios: selected.value, repeat: repeat.value, stop_on_failure: stopOnFailure.value, settle_sec: settle.value,
    })
    await refreshJobs()
    await show(job.id)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}
async function cancelTest() {
  if (!activeId.value) return
  try {
    await ElMessageBox.confirm(t('stress.form.confirmBody'), t('stress.form.confirmTitle'), { type: 'warning' })
  } catch {
    return
  }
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

    <GlassPanel :title="t('reliability.form.title')" :tip="t('reliability.form.hint')">
      <div class="mower-form" style="grid-template-columns: minmax(260px, 2fr) repeat(3, minmax(140px, 1fr))">
        <label class="mower-field">
          <span>{{ t('reliability.form.scenarios') }}</span>
          <el-select v-model="selected" multiple filterable collapse-tags collapse-tags-tooltip size="small" :disabled="isActive" style="width: 100%">
            <el-option-group :label="t('scenarios.standard')">
              <el-option v-for="item in standardScenarios" :key="item.id" :value="item.id" :label="item.id" />
            </el-option-group>
            <el-option-group :label="t('scenarios.abnormal')">
              <el-option v-for="item in abnormalScenarios" :key="item.id" :value="item.id" :label="item.id" />
            </el-option-group>
          </el-select>
        </label>
        <label class="mower-field">
          <span>{{ t('reliability.form.repeat') }}</span>
          <el-input-number v-model="repeat" :min="1" :max="50" :step="1" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('reliability.form.settle') }}</span>
          <el-input-number v-model="settle" :min="0" :max="10" :step="0.5" :precision="1" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field check">
          <el-switch v-model="stopOnFailure" size="small" :disabled="isActive" />
          <span>{{ t('reliability.form.stopOnFailure') }}</span>
        </label>
      </div>
      <div class="mower-actions">
        <el-button v-if="!isActive" type="primary" :loading="busy" :disabled="!running" @click="startTest">{{ t('reliability.form.start') }}</el-button>
        <el-button v-else type="danger" plain @click="cancelTest">{{ t('reliability.form.cancel') }}</el-button>
        <span class="mower-hint" style="margin: 0">{{ t('reliability.form.selected', { count: selected.length, total: totalRuns }) }}</span>
        <span class="mower-hint" style="margin: 0 0 0 auto">{{ t('reliability.form.quick') }}：</span>
        <el-button size="small" text :disabled="isActive" @click="quickSelect('short')">{{ t('reliability.form.quickShort') }}</el-button>
        <el-button size="small" text :disabled="isActive" @click="quickSelect('abnormal')">{{ t('reliability.form.quickAbnormal') }}</el-button>
        <el-button size="small" text :disabled="isActive" @click="quickSelect('all')">{{ t('reliability.form.quickAll') }}</el-button>
      </div>
    </GlassPanel>

    <template v-if="detail">
      <div class="mower-cols">
        <GlassPanel :title="t('reliability.progress.title')">
          <div class="mower-chips" style="margin-bottom: 8px; align-items: center">
            <span class="chip" :class="jobTone(detail.state)">{{ jobStateText(detail.state, t) }}</span>
            <span class="chip info">{{ detail.title }}</span>
            <span class="chip info mono">{{ dateTime(detail.started_at) }}</span>
            <span v-if="detail.error" class="chip danger">{{ detail.error }}</span>
          </div>
          <div class="mower-stat-grid">
            <div class="mower-stat"><div class="label">{{ t('reliability.progress.done') }} / {{ t('reliability.progress.total') }}</div><div class="value mono">{{ detail.progress.done }} / {{ detail.progress.total }}</div></div>
            <div class="mower-stat"><div class="label">{{ t('reliability.progress.phase') }}</div><div class="value mono" style="font-size: 13px">{{ detail.progress.phase || '—' }}</div></div>
            <div class="mower-stat"><div class="label">{{ t('reliability.progress.elapsed') }}</div><div class="value mono">{{ duration(elapsed) }}</div></div>
          </div>
          <div class="mower-bar"><i :style="{ width: `${progressPercent}%` }" /></div>
          <p class="mower-hint" style="margin-top: 8px">{{ t('reliability.form.estimated') }}</p>
        </GlassPanel>

        <GlassPanel :title="t('reliability.summary.title')">
          <template v-if="summary">
            <div class="mower-stat-grid">
              <div class="mower-stat" :class="summary.failed ? 'bad' : 'ok'">
                <div class="label">{{ t('reliability.summary.passRate') }}</div>
                <div class="value mono">{{ pct(summary.pass_rate, 1) }}</div>
                <div class="sub">{{ t('reliability.summary.passed') }} {{ summary.passed }} / {{ summary.total }} · {{ t('reliability.summary.failed') }} {{ summary.failed }}</div>
              </div>
              <div class="mower-stat"><div class="label">{{ t('reliability.summary.planned') }}</div><div class="value mono">{{ summary.planned }}</div><div class="sub">{{ t('reliability.summary.total') }} {{ summary.total }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('reliability.summary.meanDuration') }}</div><div class="value mono">{{ duration(summary.mean_duration) }}</div><div class="sub">{{ t('reliability.summary.p95') }} {{ duration(summary.p95_duration) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('reliability.summary.minMax') }}</div><div class="value mono" style="font-size: 13px">{{ (summary.min_duration || 0).toFixed(1) }} / {{ (summary.max_duration || 0).toFixed(1) }} s</div></div>
              <div class="mower-stat" :class="summary.longest_failure_streak ? 'warn' : ''"><div class="label">{{ t('reliability.summary.longestStreak') }}</div><div class="value mono">{{ summary.longest_failure_streak }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('reliability.summary.wall') }}</div><div class="value mono">{{ duration(summary.wall_duration) }}</div><div class="sub">{{ t('reliability.summary.stoppedEarly') }}: {{ summary.stopped_early ? t('common.yes') : t('common.no') }}</div></div>
            </div>
          </template>
          <div v-else class="mower-empty">{{ t('reliability.summary.noData') }}</div>
        </GlassPanel>
      </div>

      <GlassPanel v-if="summary" :title="t('reliability.summary.perScenario')">
        <div class="mower-cols">
          <el-table :data="Object.entries(summary.per_scenario || {}).map(([id, v]) => ({ id, ...(v as Record<string, any>) }))" size="small">
            <el-table-column :label="t('reliability.summary.scenario')" min-width="170"><template #default="{ row }"><span class="mono">{{ row.id }}</span></template></el-table-column>
            <el-table-column :label="t('reliability.summary.runs')" width="90"><template #default="{ row }"><span class="mono">{{ row.runs }}</span></template></el-table-column>
            <el-table-column :label="t('reliability.summary.rate')" width="96"><template #default="{ row }"><span class="mono">{{ pct(row.pass_rate, 0) }}</span></template></el-table-column>
            <el-table-column :label="t('reliability.summary.mean')" width="124"><template #default="{ row }"><span class="mono">{{ (row.mean_duration || 0).toFixed(1) }} s</span></template></el-table-column>
          </el-table>
          <div>
            <div class="mower-section-title">{{ t('reliability.summary.failures') }}</div>
            <ul v-if="summary.failures?.length" class="mower-list">
              <li v-for="item in summary.failures" :key="item.index">
                <span class="grow mono">#{{ item.index }} {{ item.scenario_id }}</span>
                <span style="color: var(--bad); font-size: 12px">{{ item.message }}</span>
              </li>
            </ul>
            <div v-else class="mower-empty">{{ t('reliability.summary.noFailures') }}</div>
          </div>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('reliability.runs.title')">
        <el-table :data="detail.runs" size="small" max-height="380">
          <el-table-column :label="t('reliability.runs.index')" width="48">
            <template #default="{ row }"><span class="mono">{{ row.index ?? '—' }}</span></template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.scenario')" min-width="190">
            <template #default="{ row }"><span class="mono">{{ row.scenario_id }}</span></template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.result')" width="96">
            <template #default="{ row }">
              <span class="chip" :class="row.passed ? 'success' : 'danger'">{{ row.passed ? t('reliability.runs.passed') : t('reliability.runs.failed') }}</span>
            </template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.state')" width="116">
            <template #default="{ row }">
              <span class="chip" :class="missionTone(row.final_state)">{{ stateText(row.final_state) }}</span>
            </template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.coverage')" width="88">
            <template #default="{ row }"><span class="mono">{{ pct(row.coverage_ratio, 0) }}</span></template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.duration')" width="88">
            <template #default="{ row }"><span class="mono">{{ (row.duration_sec || 0).toFixed(1) }} s</span></template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.contact')" width="84">
            <template #default="{ row }"><span class="mono">{{ row.contact_count }}</span></template>
          </el-table-column>
          <el-table-column :label="t('reliability.runs.message')" min-width="200">
            <template #default="{ row }"><span style="font-size: 12px">{{ row.error || row.message }}</span></template>
          </el-table-column>
        </el-table>
        <div v-if="!detail.runs.length" class="mower-empty">{{ t('reliability.runs.empty') }}</div>
      </GlassPanel>

      <GlassPanel :title="t('reliability.history')">
        <el-table :data="jobs" size="small" max-height="220" highlight-current-row @row-click="(row: { id: string }) => show(row.id)">
          <el-table-column :label="t('common.job.start')" width="118"><template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template></el-table-column>
          <el-table-column label="" min-width="220"><template #default="{ row }"><span class="mono">{{ row.title }}</span></template></el-table-column>
          <el-table-column :label="t('common.job.progress')" width="104"><template #default="{ row }"><span class="chip" :class="jobTone(row.state)">{{ jobStateText(row.state, t) }}</span></template></el-table-column>
          <el-table-column :label="t('reliability.summary.passRate')" width="110"><template #default="{ row }"><span class="mono">{{ row.summary?.pass_rate != null ? pct(row.summary.pass_rate, 0) : '—' }}</span></template></el-table-column>
          <el-table-column label="" width="70" align="right">
            <template #default="{ row }">
              <el-button link type="danger" size="small" :disabled="row.state === 'running'" @click.stop="removeJob(row.id)">{{ t('common.job.delete') }}</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div v-if="!jobs.length" class="mower-empty">{{ t('common.job.noJobs') }}</div>
      </GlassPanel>
    </template>
  </div>
</template>
