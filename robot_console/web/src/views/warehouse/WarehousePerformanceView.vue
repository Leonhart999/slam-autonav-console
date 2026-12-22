<!-- 20 性能测试：多轮标准搬运任务 KPI 基准，统计平均/最大耗时、仓储进程 CPU/RSS 峰值与核心话题频率 -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { dateTime, duration, jobTone, num } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseJobs, useWarehouseStatus } from '@/warehouse/useWarehouse'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status } = useWarehouseStatus(1500)
const { jobs, detail, activeId, error, refresh, show } = useWarehouseJobs(['performance'], 1500)

const scenario = ref('normal_operation')
const preset = ref('cross_zone')
const runs = ref(3)
const busy = ref(false)

const running = computed(() => !!status.value?.running)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function startPerf() {
  busy.value = true
  try {
    await warehouseApi.runPerformance({
      warehouse_scenario: scenario.value,
      mission_preset: preset.value,
      runs: runs.value,
    })
    ElMessage.success(t('performance.started'))
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}

async function cancelJob(id: string) {
  try { await warehouseApi.cancelJob(id); await refresh() } catch (e) { ElMessage.error(errorText(e)) }
}

async function deleteJob(id: string) {
  try { await warehouseApi.deleteJob(id); await refresh() } catch (e) { ElMessage.error(errorText(e)) }
}
</script>

<template>
  <div class="wh-page">
    <div v-if="error" class="wh-banner danger">{{ error }}</div>
    <div v-if="status && !running" class="wh-banner">
      <span>{{ t('common.notRunningTip') }}</span>
      <el-button size="small" type="primary" class="push" @click="router.push('/warehouse/overview')">
        {{ t('common.goOverview') }}
      </el-button>
    </div>

    <GlassPanel :title="t('performance.title')">
      <p class="wh-hint">{{ t('performance.hint') }}</p>
      <div class="wh-form">
        <label class="wh-field">
          <span>{{ t('performance.scenario') }}</span>
          <el-select v-model="scenario">
            <el-option v-for="s in status?.shift_scenarios ?? []" :key="s" :value="s" :label="label('common.shift', s)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('performance.preset') }}</span>
          <el-select v-model="preset">
            <el-option v-for="id in Object.keys(status?.mission_presets ?? {})" :key="id" :value="id" :label="label('common.missionPreset', id)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('performance.runs') }}</span>
          <el-input-number v-model="runs" :min="1" :max="10" controls-position="right" />
        </label>
      </div>
      <div class="wh-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="startPerf">
          {{ t('performance.start') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="wh-cols">
      <GlassPanel :title="t('performance.historyTitle')" flush>
        <el-table :data="jobs" size="small" highlight-current-row @row-click="(r) => show(r.id)">
          <el-table-column prop="title" label="Task" min-width="150" />
          <el-table-column label="Status" width="90">
            <template #default="{ row }">
              <el-tag size="small" :type="jobTone(row.status)">{{ label('common.jobStatus', row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Time" width="120">
            <template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template>
          </el-table-column>
          <el-table-column width="85">
            <template #default="{ row }">
              <el-button v-if="row.status === 'running'" link type="warning" size="small" @click.stop="cancelJob(row.id)">{{ t('common.cancel') }}</el-button>
              <el-button v-else link type="danger" size="small" @click.stop="deleteJob(row.id)">{{ t('common.delete') }}</el-button>
            </template>
          </el-table-column>
        </el-table>
      </GlassPanel>

      <GlassPanel :title="t('performance.resultTitle')">
        <template v-if="detail" #extra>
          <el-tag size="small" :type="jobTone(detail.status)">{{ label('common.jobStatus', detail.status) }}</el-tag>
        </template>
        <div v-if="!detail" class="wh-empty">—</div>
        <template v-else>
          <div class="wh-stat-grid">
            <div class="wh-stat">
              <div class="label">Avg / Max Duration</div>
              <div class="value mono">{{ duration(Number(detail.summary.avg_duration_sec ?? 0)) }}</div>
              <div class="sub mono">Max {{ duration(Number(detail.summary.max_duration_sec ?? 0)) }}</div>
            </div>
            <div class="wh-stat">
              <div class="label">Peak RSS / Avg CPU</div>
              <div class="value mono">{{ num(Number(detail.summary.peak_rss_mib), 0) }} MiB</div>
              <div class="sub mono">CPU {{ num(Number(detail.summary.avg_cpu_pct), 1) }}%</div>
            </div>
            <div class="wh-stat">
              <div class="label">Odom / Scan Hz</div>
              <div class="value mono">{{ num(Number(detail.summary.avg_odom_hz), 1) }} / {{ num(Number(detail.summary.avg_scan_hz), 1) }}</div>
              <div class="sub mono">Hz avg</div>
            </div>
            <div class="wh-stat" :class="detail.summary.passed ? 'ok' : 'bad'">
              <div class="label">Result</div>
              <div class="value mono">{{ detail.summary.passed ? 'PASS' : 'FAIL' }}</div>
              <div class="sub mono">{{ detail.summary.runs ?? 0 }} runs · {{ detail.summary.total_collisions ?? 0 }} col</div>
            </div>
          </div>

          <el-table v-if="detail.iterations.length" :data="detail.iterations" size="small" style="margin-top: 10px">
            <el-table-column prop="iteration" label="#" width="46" />
            <el-table-column prop="final_state" label="State" width="105" />
            <el-table-column label="Duration" width="85">
              <template #default="{ row }"><span class="mono">{{ num(row.duration_sec, 1) }}s</span></template>
            </el-table-column>
            <el-table-column label="RSS" width="90">
              <template #default="{ row }"><span class="mono">{{ num(row.resources?.warehouse_rss_mib, 0) }} MiB</span></template>
            </el-table-column>
            <el-table-column label="Odom Hz" width="85">
              <template #default="{ row }"><span class="mono">{{ num(row.rates?.['/odom'], 1) }}</span></template>
            </el-table-column>
          </el-table>

          <div v-if="detail.evidence.length" class="wh-section-title">Evidence</div>
          <div v-if="detail.evidence.length" class="wh-chips">
            <a v-for="ev in detail.evidence" :key="ev.path" :href="warehouseApi.evidenceUrl(ev.path)" target="_blank" class="wh-link">{{ ev.name }}</a>
          </div>
        </template>
      </GlassPanel>
    </div>
  </div>
</template>
