<!-- 18 可靠性测试：对指定场景执行多轮闭环重复验证，统计通过率、连续失败次数、平均耗时与碰撞数 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { dateTime, duration, jobTone, num } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import type { WarehouseScenario } from '@/warehouse/types'
import { useWarehouseJobs, useWarehouseStatus } from '@/warehouse/useWarehouse'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status } = useWarehouseStatus(1500)
const { jobs, detail, activeId, error, refresh, show } = useWarehouseJobs(['reliability'], 1500)

const scenarios = ref<WarehouseScenario[]>([])
const scenarioId = ref('')
const repeats = ref(3)
const stopOnFail = ref(false)
const busy = ref(false)

const running = computed(() => !!status.value?.running)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function loadScenarios() {
  try {
    const res = await warehouseApi.scenarios()
    scenarios.value = res.scenarios
    if (!scenarioId.value && res.scenarios.length) {
      scenarioId.value = res.scenarios[0].id
    }
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

async function startTest() {
  busy.value = true
  try {
    await warehouseApi.runReliability({
      scenario_id: scenarioId.value,
      repeats: repeats.value,
      stop_on_fail: stopOnFail.value,
    })
    ElMessage.success(t('reliability.started'))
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

onMounted(() => void loadScenarios())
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

    <GlassPanel :title="t('reliability.title')">
      <p class="wh-hint">{{ t('reliability.hint') }}</p>
      <div class="wh-form">
        <label class="wh-field">
          <span>{{ t('reliability.scenario') }}</span>
          <el-select v-model="scenarioId" filterable>
            <el-option v-for="s in scenarios" :key="s.id" :value="s.id" :label="`${s.name} (${s.category})`" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('reliability.repeats') }}</span>
          <el-input-number v-model="repeats" :min="1" :max="20" controls-position="right" />
        </label>
        <label class="wh-field check">
          <el-switch v-model="stopOnFail" />
          <span>{{ t('reliability.stopOnFail') }}</span>
        </label>
      </div>
      <div class="wh-actions">
        <el-button type="primary" :disabled="!running || !scenarioId || !!activeId" :loading="busy" @click="startTest">
          {{ t('reliability.start') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="wh-cols">
      <GlassPanel :title="t('reliability.historyTitle')" flush>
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

      <GlassPanel :title="t('reliability.resultTitle')">
        <template v-if="detail" #extra>
          <el-tag size="small" :type="jobTone(detail.status)">{{ label('common.jobStatus', detail.status) }}</el-tag>
        </template>
        <div v-if="!detail" class="wh-empty">—</div>
        <template v-else>
          <div class="wh-stat-grid">
            <div class="wh-stat" :class="(Number(detail.summary.pass_rate) || 0) >= 100 ? 'ok' : 'warn'">
              <div class="label">Pass Rate</div>
              <div class="value mono">{{ num(Number(detail.summary.pass_rate ?? 0), 1) }}%</div>
              <div class="sub mono">{{ detail.summary.passed_count ?? 0 }} / {{ detail.summary.total ?? 0 }}</div>
            </div>
            <div class="wh-stat">
              <div class="label">Avg Duration</div>
              <div class="value mono">{{ duration(Number(detail.summary.avg_duration_sec ?? 0)) }}</div>
            </div>
            <div class="wh-stat">
              <div class="label">Max Consecutive Fail</div>
              <div class="value mono">{{ detail.summary.max_consecutive_failures ?? 0 }}</div>
            </div>
            <div class="wh-stat" :class="(Number(detail.summary.total_collisions) || 0) > 0 ? 'bad' : 'ok'">
              <div class="label">Total Collisions</div>
              <div class="value mono">{{ detail.summary.total_collisions ?? 0 }}</div>
            </div>
          </div>

          <div v-if="detail.iterations.length" class="wh-section-title">{{ t('reliability.iterTitle') }}</div>
          <el-table v-if="detail.iterations.length" :data="detail.iterations" size="small">
            <el-table-column prop="iteration" label="#" width="46" />
            <el-table-column label="Pass" width="70">
              <template #default="{ row }">
                <el-tag size="small" :type="row.passed ? 'success' : 'danger'">{{ row.passed ? 'PASS' : 'FAIL' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="final_state" label="State" width="105" />
            <el-table-column label="Duration" width="85">
              <template #default="{ row }"><span class="mono">{{ num(row.duration_sec, 1) }}s</span></template>
            </el-table-column>
            <el-table-column prop="collisions" label="Col" width="55" />
            <el-table-column label="Notes" min-width="140">
              <template #default="{ row }">{{ row.reasons?.join('; ') || row.message || '—' }}</template>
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
