<!-- 06 压力测试：动态障碍风暴、传感器断流风暴、任务启停循环与混合压力，统计成功率、时延与资源占用 -->
<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { dateTime, duration, jobStateText, jobTone, num, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerJobs, useMowerStatus } from '@/mower/useMower'

const { t } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status } = useMowerStatus(2000)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useMowerJobs(['stress'], 1500)

const kind = ref('obstacle_storm')
const form = ref({
  count: 12, move_rounds: 2, interval_sec: 0.05,
  cycles: 5, hold_sec: 1.5, cancel_wait_sec: 5,
  rounds: 3, obstacles: 8, sensor_cycles: 2,
})
const busy = ref(false)
const now = ref(Date.now() / 1000)
const tick = window.setInterval(() => (now.value = Date.now() / 1000), 1000)
onUnmounted(() => window.clearInterval(tick))

const running = computed(() => !!status.value?.running)
const KINDS = ['obstacle_storm', 'sensor_storm', 'mission_cycle', 'mixed']
const kindTitle = (value: string) => {
  const key = `stress.form.${value === 'obstacle_storm' ? 'obstacleStorm' : value === 'sensor_storm' ? 'sensorStorm' : value === 'mission_cycle' ? 'missionCycle' : 'mixed'}`
  return t(key)
}
const kindDesc = computed(() => {
  const key = `stress.form.${kind.value === 'obstacle_storm' ? 'obstacleStorm' : kind.value === 'sensor_storm' ? 'sensorStorm' : kind.value === 'mission_cycle' ? 'missionCycle' : 'mixed'}Desc`
  return t(key)
})
const isActive = computed(() => !!detail.value && detail.value.kind === 'stress' && detail.value.state === 'running')
const summary = computed<Record<string, any> | null>(() => (detail.value?.state !== 'running' ? detail.value?.summary || null : null))
const latency = computed(() => summary.value?.latency_ms || {})
const resources = computed(() => summary.value?.resources || {})
const errors = computed<string[]>(() => summary.value?.errors || [])
const elapsed = computed(() => {
  if (!detail.value) return 0
  return Math.max(0, (detail.value.finished_at || now.value) - detail.value.started_at)
})
const progressPercent = computed(() => {
  const progress = detail.value?.progress
  if (!progress?.total) return 0
  return Math.min(100, (progress.done / progress.total) * 100)
})

async function startTest() {
  busy.value = true
  try {
    const body: Record<string, unknown> = { kind: kind.value }
    if (kind.value === 'obstacle_storm') {
      body.count = form.value.count; body.move_rounds = form.value.move_rounds; body.interval_sec = form.value.interval_sec
    } else if (kind.value === 'sensor_storm') {
      body.cycles = form.value.cycles; body.interval_sec = form.value.interval_sec
    } else if (kind.value === 'mission_cycle') {
      body.cycles = form.value.cycles; body.hold_sec = form.value.hold_sec; body.cancel_wait_sec = form.value.cancel_wait_sec
    } else {
      body.rounds = form.value.rounds; body.obstacles = form.value.obstacles
      body.sensor_cycles = form.value.sensor_cycles; body.interval_sec = form.value.interval_sec
    }
    const job = await mowerApi.runStress(body)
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

    <GlassPanel :title="t('stress.form.title')" :tip="t('stress.form.hint')">
      <p class="mower-hint">{{ kindDesc }}</p>
      <div class="mower-form">
        <label class="mower-field">
          <span>{{ t('stress.form.kind') }}</span>
          <el-select v-model="kind" size="small" :disabled="isActive">
            <el-option v-for="item in KINDS" :key="item" :value="item" :label="kindTitle(item)" />
          </el-select>
        </label>
        <template v-if="kind === 'obstacle_storm'">
          <label class="mower-field"><span>{{ t('stress.form.count') }}</span><el-input-number v-model="form.count" :min="1" :max="32" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.moveRounds') }}</span><el-input-number v-model="form.move_rounds" :min="0" :max="10" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.interval') }}</span><el-input-number v-model="form.interval_sec" :min="0" :max="2" :step="0.05" :precision="2" size="small" :disabled="isActive" controls-position="right" /></label>
        </template>
        <template v-else-if="kind === 'sensor_storm'">
          <label class="mower-field"><span>{{ t('stress.form.cycles') }}</span><el-input-number v-model="form.cycles" :min="1" :max="100" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.interval') }}</span><el-input-number v-model="form.interval_sec" :min="0" :max="2" :step="0.05" :precision="2" size="small" :disabled="isActive" controls-position="right" /></label>
        </template>
        <template v-else-if="kind === 'mission_cycle'">
          <label class="mower-field"><span>{{ t('stress.form.cycles') }}</span><el-input-number v-model="form.cycles" :min="1" :max="20" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.holdSec') }}</span><el-input-number v-model="form.hold_sec" :min="0" :max="10" :step="0.5" :precision="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.cancelWait') }}</span><el-input-number v-model="form.cancel_wait_sec" :min="0" :max="15" :step="0.5" :precision="1" size="small" :disabled="isActive" controls-position="right" /></label>
        </template>
        <template v-else>
          <label class="mower-field"><span>{{ t('stress.form.rounds') }}</span><el-input-number v-model="form.rounds" :min="1" :max="10" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.obstacles') }}</span><el-input-number v-model="form.obstacles" :min="1" :max="24" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.sensorCycles') }}</span><el-input-number v-model="form.sensor_cycles" :min="1" :max="10" :step="1" size="small" :disabled="isActive" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('stress.form.interval') }}</span><el-input-number v-model="form.interval_sec" :min="0" :max="2" :step="0.05" :precision="2" size="small" :disabled="isActive" controls-position="right" /></label>
        </template>
      </div>
      <div class="mower-actions">
        <el-button v-if="!isActive" type="primary" :loading="busy" :disabled="!running" @click="startTest">{{ t('stress.form.start') }}</el-button>
        <el-button v-else type="danger" plain @click="cancelTest">{{ t('stress.form.cancel') }}</el-button>
        <span v-if="isActive && detail" class="chip primary live">{{ detail.progress.phase }} · {{ detail.progress.done }} / {{ detail.progress.total }}</span>
      </div>
    </GlassPanel>

    <div v-if="detail" class="mower-cols">
      <div class="mower-page">
        <GlassPanel :title="t('stress.summary.title')">
          <div class="mower-chips" style="margin-bottom: 10px; align-items: center">
            <span class="chip" :class="jobTone(detail.state)">{{ jobStateText(detail.state, t) }}</span>
            <span class="chip info">{{ detail.title }}</span>
            <span class="chip info mono">{{ dateTime(detail.started_at) }}</span>
            <span class="chip info mono">{{ duration(elapsed) }}</span>
            <span v-if="detail.error" class="chip danger">{{ detail.error }}</span>
          </div>
          <div class="mower-bar" style="margin-bottom: 12px"><i :style="{ width: `${progressPercent}%` }" /></div>
          <template v-if="summary && Object.keys(summary).length">
            <div class="mower-stat-grid">
              <div class="mower-stat" :class="summary.failed ? 'warn' : 'ok'">
                <div class="label">{{ t('stress.summary.successRate') }}</div>
                <div class="value mono">{{ pct(summary.success_rate, 1) }}</div>
                <div class="sub">{{ t('stress.summary.succeeded') }} {{ summary.succeeded }} / {{ summary.steps }} · {{ t('stress.summary.failed') }} {{ summary.failed }}</div>
              </div>
              <div class="mower-stat"><div class="label">{{ t('stress.summary.steps') }}</div><div class="value mono">{{ summary.steps ?? '—' }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('stress.summary.latency') }}</div><div class="value mono">{{ num(latency.mean, 2) }}</div><div class="sub">{{ t('stress.summary.p95') }} {{ num(latency.p95, 2) }} · {{ t('stress.summary.max') }} {{ num(latency.max, 2) }}</div></div>
              <div class="mower-stat"><div class="label">{{ t('stress.summary.min') }} / {{ t('stress.summary.p50') }}</div><div class="value mono" style="font-size: 13px">{{ num(latency.min, 2) }} / {{ num(latency.p50, 2) }} ms</div></div>
              <template v-if="summary.kind === 'obstacle_storm' || summary.obstacles_spawned != null">
                <div class="mower-stat"><div class="label">{{ t('stress.summary.spawned') }}</div><div class="value mono">{{ summary.obstacles_spawned }}</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.summary.reportedActive') }}</div><div class="value mono">{{ summary.obstacles_reported_active }}</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.summary.overflowRejected') }}</div><div class="value">{{ summary.overflow_rejected == null ? '—' : summary.overflow_rejected ? t('common.yes') : t('common.no') }}</div></div>
              </template>
              <template v-if="summary.kind === 'sensor_storm'">
                <div class="mower-stat"><div class="label">{{ t('stress.summary.skipped') }}</div><div class="value mono">{{ (summary.skipped || []).join(', ') || t('common.none') }}</div></div>
                <div class="mower-stat"><div class="label">{{ t('stress.summary.restoreFailed') }}</div><div class="value mono">{{ (summary.restore_failed || []).join(', ') || t('common.none') }}</div></div>
              </template>
            </div>
            <template v-if="errors.length">
              <div class="mower-section-title">{{ t('stress.summary.errors') }}</div>
              <ul class="mower-list">
                <li v-for="(item, index) in errors" :key="index"><span class="grow mono">{{ item }}</span></li>
              </ul>
            </template>
            <template v-if="summary.runs?.length">
              <div class="mower-section-title">{{ t('stress.cycle.title') }}</div>
              <el-table :data="summary.runs" size="small">
                <el-table-column :label="t('stress.cycle.cycle')" width="48"><template #default="{ row }"><span class="mono">{{ row.cycle }}</span></template></el-table-column>
                <el-table-column :label="t('stress.cycle.passed')" width="100">
                  <template #default="{ row }"><span class="chip" :class="row.passed ? 'success' : 'danger'">{{ row.passed ? t('stress.cycle.ok') : t('stress.cycle.fail') }}</span></template>
                </el-table-column>
                <el-table-column :label="t('stress.cycle.startMs')" width="92"><template #default="{ row }"><span class="mono">{{ num(row.start_ms, 2) }}</span></template></el-table-column>
                <el-table-column :label="t('stress.cycle.cancelMs')" width="92"><template #default="{ row }"><span class="mono">{{ num(row.cancel_ms, 2) }}</span></template></el-table-column>
                <el-table-column :label="t('stress.cycle.finalState')" width="104"><template #default="{ row }"><span class="mono" style="font-size: 12px">{{ row.final_state || '—' }}</span></template></el-table-column>
                <el-table-column :label="t('stress.cycle.message')" min-width="100"><template #default="{ row }"><span style="font-size: 12px">{{ row.message }}</span></template></el-table-column>
              </el-table>
            </template>
            <template v-if="summary.rounds?.length">
              <div class="mower-section-title">{{ t('stress.summary.roundsTitle') }}</div>
              <el-table :data="summary.rounds" size="small">
                <el-table-column :label="t('stress.summary.round')" width="54"><template #default="{ row }"><span class="mono">{{ row.round }}</span></template></el-table-column>
                <el-table-column :label="t('stress.summary.nodes')" width="72"><template #default="{ row }"><span class="mono">{{ row.nodes }}</span></template></el-table-column>
                <el-table-column :label="t('stress.summary.obstacleCount')" width="84"><template #default="{ row }"><span class="mono">{{ row.obstacles_active }}</span></template></el-table-column>
                <el-table-column :label="t('stress.summary.ages')" min-width="200">
                  <template #default="{ row }">
                    <span class="mono" style="font-size: 11.5px">
                      odom {{ num(row.ages?.odom, 2) }}s · mission {{ num(row.ages?.mission, 2) }}s · prox {{ num(row.ages?.proximity, 2) }}s
                    </span>
                  </template>
                </el-table-column>
              </el-table>
            </template>
          </template>
          <div v-else class="mower-empty">{{ t('stress.summary.noData') }}</div>
        </GlassPanel>

        <GlassPanel :title="t('stress.history')">
          <el-table :data="jobs" size="small" max-height="240" highlight-current-row @row-click="(row: { id: string }) => show(row.id)">
            <el-table-column :label="t('common.job.start')" width="112"><template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template></el-table-column>
            <el-table-column label="" min-width="90"><template #default="{ row }"><span>{{ row.title }}</span></template></el-table-column>
            <el-table-column :label="t('common.job.progress')" width="108"><template #default="{ row }"><span class="chip" :class="jobTone(row.state)">{{ jobStateText(row.state, t) }}</span></template></el-table-column>
            <el-table-column :label="t('stress.summary.successRate')" width="118"><template #default="{ row }"><span class="mono">{{ row.summary?.success_rate != null ? pct(row.summary.success_rate, 0) : '—' }}</span></template></el-table-column>
            <el-table-column label="" width="60" align="right">
              <template #default="{ row }">
                <el-button link type="danger" size="small" :disabled="row.state === 'running'" @click.stop="removeJob(row.id)">{{ t('common.job.delete') }}</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!jobs.length" class="mower-empty">{{ t('common.job.noJobs') }}</div>
        </GlassPanel>
      </div>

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
          <div v-else class="mower-empty">{{ t('stress.summary.noData') }}</div>
        </GlassPanel>

        <GlassPanel v-if="detail.log?.length" :title="t('common.job.log')">
          <pre class="mower-monitor">{{ detail.log.join('\n') }}</pre>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
