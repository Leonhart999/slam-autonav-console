<!-- 07 性能测试：执行割草任务并采集耗时、覆盖率、能耗、速度、CPU/内存与话题频率，支持历史对比 -->
<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { dateTime, duration, jobStateText, jobTone, missionTone, num, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerJobs, useMowerStatus } from '@/mower/useMower'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status } = useMowerStatus(2000)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useMowerJobs(['performance'], 1500)

const form = ref({
  name: 'baseline_generic', lawn_id: 'simple_lawn_v1', target_coverage_ratio: 0.2,
  cutting_width: 0.42, overlap_ratio: 0.1, include_edge_pass: false, enable_recharge: false, timeout_sec: 300,
})
const busy = ref(false)
const now = ref(Date.now() / 1000)
const tick = window.setInterval(() => (now.value = Date.now() / 1000), 1000)
onUnmounted(() => window.clearInterval(tick))

const running = computed(() => !!status.value?.running)
const isActive = computed(() => !!detail.value && detail.value.kind === 'performance' && detail.value.state === 'running')
const summary = computed<Record<string, any> | null>(() => (detail.value?.state !== 'running' ? detail.value?.summary || null : null))
const resources = computed(() => summary.value?.resources || {})
const elapsed = computed(() => {
  if (!detail.value) return 0
  return Math.max(0, (detail.value.finished_at || now.value) - detail.value.started_at)
})
const rateRows = computed(() => Object.entries((summary.value?.rates || {}) as Record<string, number>)
  .map(([topic, hz]) => ({ topic, hz })))

function stateText(state: string | null | undefined): string {
  if (!state) return '—'
  const key = `common.missionState.${state}`
  return te(key) ? t(key) : state
}
function applyPreset(target: number, width?: number) {
  form.value.target_coverage_ratio = target
  if (width) form.value.cutting_width = width
}

async function startTest() {
  busy.value = true
  try {
    const job = await mowerApi.runPerformance({ ...form.value })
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

    <GlassPanel :title="t('performance.form.title')" :tip="t('performance.form.hint')">
      <div class="mower-form">
        <label class="mower-field">
          <span>{{ t('performance.form.name') }}</span>
          <el-input v-model="form.name" size="small" :placeholder="t('performance.form.namePlaceholder')" :disabled="isActive" />
        </label>
        <label class="mower-field">
          <span>{{ t('performance.form.lawnId') }}</span>
          <el-input v-model="form.lawn_id" size="small" :disabled="isActive" />
        </label>
        <label class="mower-field">
          <span>{{ t('performance.form.target') }}</span>
          <el-input-number v-model="form.target_coverage_ratio" :min="0.01" :max="1" :step="0.05" :precision="2" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('performance.form.cuttingWidth') }}</span>
          <el-input-number v-model="form.cutting_width" :min="0.1" :max="2" :step="0.01" :precision="2" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('performance.form.overlap') }}</span>
          <el-input-number v-model="form.overlap_ratio" :min="0" :max="0.9" :step="0.05" :precision="2" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field">
          <span>{{ t('performance.form.timeout') }}</span>
          <el-input-number v-model="form.timeout_sec" :min="30" :max="1800" :step="30" size="small" :disabled="isActive" controls-position="right" />
        </label>
        <label class="mower-field check">
          <el-switch v-model="form.include_edge_pass" size="small" :disabled="isActive" />
          <span>{{ t('performance.form.edgePass') }}</span>
        </label>
        <label class="mower-field check">
          <el-switch v-model="form.enable_recharge" size="small" :disabled="isActive" />
          <span>{{ t('performance.form.recharge') }}</span>
        </label>
      </div>
      <div class="mower-actions">
        <el-button v-if="!isActive" type="primary" :loading="busy" :disabled="!running" @click="startTest">{{ t('performance.form.start') }}</el-button>
        <el-button v-else type="danger" plain @click="cancelTest">{{ t('performance.form.cancel') }}</el-button>
        <span class="mower-hint" style="margin: 0 0 0 6px">{{ t('performance.form.presetQuick') }}</span>
        <el-button size="small" :disabled="isActive" @click="applyPreset(0.05)">{{ t('performance.form.presetQuick') }}</el-button>
        <el-button size="small" :disabled="isActive" @click="applyPreset(0.2)">{{ t('performance.form.presetStandard') }}</el-button>
        <el-button size="small" :disabled="isActive" @click="applyPreset(0.98)">{{ t('performance.form.presetFull') }}</el-button>
        <span class="mower-hint" style="margin: 0 0 0 auto">{{ t('performance.form.fullHint') }}</span>
      </div>
    </GlassPanel>

    <template v-if="detail">
      <div class="mower-cols">
        <GlassPanel :title="t('performance.kpi.title')">
          <template #extra>
            <span class="chip" :class="jobTone(detail.state)">{{ jobStateText(detail.state, t) }}</span>
          </template>
          <div class="mower-chips" style="margin-bottom: 8px; align-items: center">
            <span class="chip info mono">{{ detail.title }}</span>
            <span class="chip info mono">{{ dateTime(detail.started_at) }}</span>
            <span class="chip info mono">{{ duration(elapsed) }}</span>
            <span v-if="detail.error" class="chip danger">{{ detail.error }}</span>
          </div>
          <p v-if="isActive" class="mower-hint">{{ detail.progress.phase }}</p>
          <template v-if="summary && Object.keys(summary).length">
            <div class="mower-stat-grid">
              <div class="mower-stat" :class="summary.success ? 'ok' : 'bad'">
                <div class="label">{{ t('performance.kpi.finalState') }}</div>
                <div class="value"><span class="chip" :class="missionTone(summary.final_state)">{{ stateText(summary.final_state) }}</span></div>
                <div class="sub">{{ summary.message || '—' }}</div>
              </div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.duration') }}</div><div class="value mono">{{ duration(summary.duration_sec) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.distance') }}</div><div class="value mono">{{ num(summary.traveled_distance) }} m</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.coverage') }}</div><div class="value mono">{{ pct(summary.coverage_ratio, 2) }}</div><div class="mower-bar"><i :style="{ width: `${Math.min(100, (summary.coverage_ratio || 0) * 100)}%` }" /></div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.missed') }} / {{ t('performance.kpi.repeated') }}</div><div class="value mono" style="font-size: 13px">{{ pct(summary.missed_ratio) }} / {{ pct(summary.repeated_coverage_ratio) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.energy') }}</div><div class="value mono">{{ num(summary.energy_consumed, 4) }}</div><div class="sub">{{ t('performance.kpi.battery') }} {{ pct(summary.initial_battery, 0) }} → {{ pct(summary.final_battery, 0) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.bladeTime') }}</div><div class="value mono">{{ duration(summary.blade_work_time) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.avgSpeed') }}</div><div class="value mono">{{ num(summary.avg_speed_mps, 3) }} m/s</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.areaRate') }}</div><div class="value mono">{{ num(summary.area_rate_mps, 4) }} m²/s</div><div class="sub">{{ t('performance.kpi.coveredArea') }} {{ num(summary.covered_area_m2) }} m²</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.counts') }}</div><div class="value mono" style="font-size: 13px">{{ t('performance.kpi.returnCount') }} {{ summary.return_count ?? 0 }} · {{ t('performance.kpi.replan') }} {{ summary.replan_count ?? 0 }}</div><div class="sub">{{ t('performance.kpi.recovery') }} {{ summary.recovery_count ?? 0 }} · {{ t('performance.kpi.obstacleStop') }} {{ summary.obstacle_stop_count ?? 0 }} · {{ t('performance.kpi.skipped') }} {{ summary.skipped_segment_count ?? 0 }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('performance.kpi.blocked') }}</div><div class="value mono">{{ duration(summary.blocked_duration) }}</div></div>
              <div class="mower-stat" style="grid-column: span 2"><div class="label">{{ t('performance.kpi.report') }}</div><div class="sub mono">{{ summary.report_markdown || (summary.metrics_received ? '—' : t('performance.kpi.noMetrics')) }}</div></div>
            </div>
          </template>
          <div v-else class="mower-empty">{{ t('performance.kpi.noData') }}</div>
        </GlassPanel>

        <div class="mower-page">
          <GlassPanel :title="t('stress.resources.title')" :tip="t('stress.resources.hint')">
            <template v-if="resources && Object.keys(resources).length && resources.samples">
              <div class="mower-stat-grid">
                <div class="mower-stat"><div class="label">{{ t('stress.resources.processes') }}</div><div class="value mono">{{ resources.processes_max }}</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.resources.cpuAvg') }}</div><div class="value mono">{{ num(resources.cpu_avg, 1) }}%</div><div class="sub">{{ t('stress.resources.cpuMax') }} {{ num(resources.cpu_max, 1) }}%</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.resources.rssAvg') }}</div><div class="value mono">{{ num(resources.rss_avg_mb, 0) }} MB</div><div class="sub">{{ t('stress.resources.rssMax') }} {{ num(resources.rss_max_mb, 0) }} MB</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.resources.sysCpu') }}</div><div class="value mono">{{ num(resources.system_cpu_avg, 1) }}%</div><div class="sub">{{ t('stress.resources.sysMem') }} {{ num(resources.system_mem_max, 1) }}%</div></div>
              </div>
            </template>
            <div v-else class="mower-empty">{{ t('performance.kpi.noData') }}</div>
          </GlassPanel>

          <GlassPanel v-if="rateRows.length" :title="t('performance.kpi.topicRates')">
            <div class="mower-chips">
              <span v-for="row in rateRows" :key="row.topic" class="chip info mono">{{ row.topic }} {{ row.hz.toFixed(1) }} Hz</span>
            </div>
          </GlassPanel>
        </div>
      </div>

      <GlassPanel :title="t('performance.comparison.title')" :tip="t('performance.comparison.hint')">
        <el-table :data="jobs" size="small" max-height="420" highlight-current-row @row-click="(row: { id: string }) => show(row.id)">
          <el-table-column :label="t('performance.kpi.time')" width="116"><template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template></el-table-column>
          <el-table-column :label="t('performance.kpi.name')" min-width="150"><template #default="{ row }"><span class="mono">{{ row.title }}</span></template></el-table-column>
          <el-table-column :label="t('performance.kpi.status')" width="120">
            <template #default="{ row }">
              <span class="chip" :class="row.summary?.success ? 'success' : row.state === 'running' ? 'primary' : 'danger'">
                {{ row.state === 'running' ? jobStateText(row.state, t) : row.summary?.success ? t('performance.kpi.stateTag') : jobStateText(row.state === 'canceled' ? 'canceled' : 'failed', t) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column :label="t('performance.comparison.duration')" width="112"><template #default="{ row }"><span class="mono">{{ row.summary?.duration_sec != null ? num(row.summary.duration_sec, 1) : '—' }}</span></template></el-table-column>
          <el-table-column :label="t('performance.comparison.coverage')" width="100"><template #default="{ row }"><span class="mono">{{ row.summary?.coverage_ratio != null ? pct(row.summary.coverage_ratio, 1) : '—' }}</span></template></el-table-column>
          <el-table-column :label="t('performance.comparison.speed')" width="108"><template #default="{ row }"><span class="mono">{{ row.summary?.avg_speed_mps != null ? num(row.summary.avg_speed_mps, 3) : '—' }}</span></template></el-table-column>
          <el-table-column :label="t('performance.comparison.energy')" width="88"><template #default="{ row }"><span class="mono">{{ row.summary?.energy_consumed != null ? num(row.summary.energy_consumed, 4) : '—' }}</span></template></el-table-column>
          <el-table-column :label="t('performance.comparison.cpu')" width="90"><template #default="{ row }"><span class="mono">{{ row.summary?.resources?.cpu_avg != null ? num(row.summary.resources.cpu_avg, 1) : '—' }}</span></template></el-table-column>
          <el-table-column :label="t('performance.comparison.rss')" width="104"><template #default="{ row }"><span class="mono">{{ row.summary?.resources?.rss_max_mb != null ? num(row.summary.resources.rss_max_mb, 0) : '—' }}</span></template></el-table-column>
          <el-table-column label="" width="68" align="right">
            <template #default="{ row }">
              <el-button link type="danger" size="small" :disabled="row.state === 'running'" @click.stop="removeJob(row.id)">{{ t('common.job.delete') }}</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div v-if="!jobs.length" class="mower-empty">{{ t('performance.comparison.empty') }}</div>
      </GlassPanel>
    </template>
  </div>
</template>
