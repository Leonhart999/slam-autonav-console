<!-- 19 压力测试：5 种高频操作风暴、服务延迟分位 (P50/P95/Max) 与仓储进程 RSS 内存增长监测 -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { dateTime, jobTone, num } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseJobs, useWarehouseStatus } from '@/warehouse/useWarehouse'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status } = useWarehouseStatus(1500)
const { jobs, detail, activeId, error, refresh, show } = useWarehouseJobs(['stress'], 1500)

const kind = ref('mixed')
const durationSec = ref(20)
const rateHz = ref(2.0)
const busy = ref(false)

const running = computed(() => !!status.value?.running)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function startStress() {
  busy.value = true
  try {
    await warehouseApi.runStress({
      kind: kind.value,
      duration_sec: durationSec.value,
      rate_hz: rateHz.value,
    })
    ElMessage.success(t('stress.started'))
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

    <GlassPanel :title="t('stress.title')">
      <p class="wh-hint">{{ t('stress.hint') }}</p>
      <div class="wh-form">
        <label class="wh-field">
          <span>{{ t('stress.kind') }}</span>
          <el-select v-model="kind">
            <el-option v-for="k in status?.stress_kinds ?? ['mixed', 'scenario_storm', 'fault_storm', 'transport_storm', 'mission_cycle']" :key="k" :value="k" :label="label('common.stressKind', k)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('stress.duration') }}</span>
          <el-input-number v-model="durationSec" :min="5" :max="180" :step="5" controls-position="right" />
        </label>
        <label class="wh-field">
          <span>{{ t('stress.rate') }}</span>
          <el-input-number v-model="rateHz" :min="0.5" :max="10" :step="0.5" controls-position="right" />
        </label>
      </div>
      <div class="wh-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="startStress">
          {{ t('stress.start') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="wh-cols">
      <GlassPanel :title="t('stress.historyTitle')" flush>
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

      <GlassPanel :title="t('stress.resultTitle')">
        <template v-if="detail" #extra>
          <el-tag size="small" :type="jobTone(detail.status)">{{ label('common.jobStatus', detail.status) }}</el-tag>
        </template>
        <div v-if="!detail" class="wh-empty">—</div>
        <template v-else>
          <div class="wh-stat-grid">
            <div class="wh-stat">
              <div class="label">Total Ops</div>
              <div class="value mono">{{ detail.summary.operations ?? 0 }}</div>
              <div class="sub mono">Fail {{ num(Number(detail.summary.failure_rate_pct ?? 0), 1) }}%</div>
            </div>
            <div class="wh-stat">
              <div class="label">Latency P50 / P95</div>
              <div class="value mono">
                {{ num((detail.summary.latency as Record<string, number> | undefined)?.p50_ms, 1) }} /
                {{ num((detail.summary.latency as Record<string, number> | undefined)?.p95_ms, 1) }} ms
              </div>
              <div class="sub mono">Max {{ num((detail.summary.latency as Record<string, number> | undefined)?.max_ms, 1) }} ms</div>
            </div>
            <div class="wh-stat" :class="(Number(detail.summary.rss_growth_mib) || 0) > 200 ? 'warn' : 'ok'">
              <div class="label">RSS Growth</div>
              <div class="value mono">{{ num(Number(detail.summary.rss_growth_mib), 1) }} MiB</div>
              <div class="sub mono">Peak {{ num(Number(detail.summary.rss_peak_mib), 1) }} MiB</div>
            </div>
            <div class="wh-stat">
              <div class="label">Progress</div>
              <div class="value mono">{{ Math.round(detail.progress * 100) }}%</div>
              <div class="sub mono">{{ detail.stage }}</div>
            </div>
          </div>
          <div v-if="detail.evidence.length" class="wh-section-title">Evidence</div>
          <div v-if="detail.evidence.length" class="wh-chips">
            <a v-for="ev in detail.evidence" :key="ev.path" :href="warehouseApi.evidenceUrl(ev.path)" target="_blank" class="wh-link">{{ ev.name }}</a>
          </div>
          <div v-if="detail.logs.length" class="wh-section-title">{{ t('common.viewLog') }}</div>
          <pre v-if="detail.logs.length" class="wh-pre">{{ detail.logs.join('\n') }}</pre>
        </template>
      </GlassPanel>
    </div>
  </div>
</template>
