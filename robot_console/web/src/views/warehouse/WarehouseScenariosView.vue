<!-- 16 场景库：标准场景与异常场景 YAML 列表、一键运行、测试历史与 JSON/MD/JUnit 证据下载 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { dateTime, duration, jobTone } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import type { WarehouseScenario } from '@/warehouse/types'
import { useWarehouseJobs, useWarehouseStatus } from '@/warehouse/useWarehouse'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status } = useWarehouseStatus(1500)
const { jobs, detail, activeId, error, refresh, show } = useWarehouseJobs(['scenario'], 1500)

const scenarios = ref<WarehouseScenario[]>([])
const filter = ref<'all' | 'standard' | 'abnormal'>('all')
const busy = ref('')

const running = computed(() => !!status.value?.running)
const filtered = computed(() => {
  if (filter.value === 'all') return scenarios.value
  return scenarios.value.filter((s) => s.category === filter.value)
})

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function loadScenarios() {
  try {
    const res = await warehouseApi.scenarios()
    scenarios.value = res.scenarios
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

async function runScenario(id: string) {
  busy.value = id
  try {
    await warehouseApi.runScenario(id)
    ElMessage.success(t('scenarios.running'))
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = ''
  }
}

async function cancelJob(id: string) {
  try {
    await warehouseApi.cancelJob(id)
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

async function deleteJob(id: string) {
  try {
    await warehouseApi.deleteJob(id)
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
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

    <GlassPanel :title="t('scenarios.title')">
      <template #extra>
        <el-radio-group v-model="filter" size="small">
          <el-radio-button value="all">{{ t('scenarios.filterAll') }} ({{ scenarios.length }})</el-radio-button>
          <el-radio-button value="standard">{{ t('scenarios.filterStd') }}</el-radio-button>
          <el-radio-button value="abnormal">{{ t('scenarios.filterAbn') }}</el-radio-button>
        </el-radio-group>
        <el-button size="small" @click="loadScenarios">{{ t('common.refresh') }}</el-button>
      </template>
      <p class="wh-hint">{{ t('scenarios.hint') }}</p>

      <el-table :data="filtered" size="small" stripe>
        <el-table-column :label="t('scenarios.colName')" min-width="200">
          <template #default="{ row }">
            <div><strong>{{ row.name }}</strong></div>
            <div style="font-size: 11.5px; color: var(--ink-3)">{{ row.description || row.id }}</div>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.colCat')" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="row.category === 'abnormal' ? 'warning' : 'info'">
              {{ row.category === 'abnormal' ? t('scenarios.catAbn') : t('scenarios.catStd') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.colShift')" width="120">
          <template #default="{ row }">{{ label('common.shift', row.warehouse_scenario) }}</template>
        </el-table-column>
        <el-table-column :label="t('scenarios.colFault')" min-width="150">
          <template #default="{ row }">
            <span v-if="row.fault" class="mono">{{ label('common.faultType', row.fault.fault_type) }}</span>
            <span v-else-if="row.transport_fault" class="mono">{{ row.transport_fault.target }}:{{ row.transport_fault.fault_type }}</span>
            <span v-else style="color: var(--ink-3)">—</span>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.colExpected')" min-width="140">
          <template #default="{ row }">
            <span class="mono" style="font-size: 11.5px">
              {{ row.expected?.result || (row.expected?.final_states || []).join('/') || '—' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column :label="t('scenarios.colAction')" width="110" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              :disabled="!running || !!activeId"
              :loading="busy === row.id"
              @click="runScenario(row.id)"
            >
              {{ t('scenarios.run') }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </GlassPanel>

    <div class="wh-cols">
      <GlassPanel :title="t('scenarios.historyTitle')" flush>
        <el-table :data="jobs" size="small" highlight-current-row @row-click="(r) => show(r.id)">
          <el-table-column prop="title" :label="t('scenarios.colName')" min-width="160" />
          <el-table-column label="Status" width="90">
            <template #default="{ row }">
              <el-tag size="small" :type="jobTone(row.status)">{{ label('common.jobStatus', row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Time" width="125">
            <template #default="{ row }"><span class="mono">{{ dateTime(row.started_at) }}</span></template>
          </el-table-column>
          <el-table-column width="90">
            <template #default="{ row }">
              <el-button v-if="row.status === 'running'" link type="warning" size="small" @click.stop="cancelJob(row.id)">
                {{ t('common.cancel') }}
              </el-button>
              <el-button v-else link type="danger" size="small" @click.stop="deleteJob(row.id)">
                {{ t('common.delete') }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </GlassPanel>

      <GlassPanel :title="detail ? detail.title : t('scenarios.historyTitle')">
        <template v-if="detail" #extra>
          <el-tag size="small" :type="jobTone(detail.status)">{{ label('common.jobStatus', detail.status) }}</el-tag>
        </template>
        <div v-if="!detail" class="wh-empty">—</div>
        <template v-else>
          <dl class="wh-kv">
            <dt>Stage</dt>
            <dd class="mono">{{ detail.stage }} ({{ Math.round(detail.progress * 100) }}%)</dd>
            <dt>Duration</dt>
            <dd class="mono">{{ duration(detail.duration_sec) }}</dd>
            <dt>Summary</dt>
            <dd class="mono">{{ JSON.stringify(detail.summary) }}</dd>
          </dl>
          <div v-if="detail.evidence.length" class="wh-section-title">Evidence</div>
          <div v-if="detail.evidence.length" class="wh-chips">
            <a v-for="ev in detail.evidence" :key="ev.path" :href="warehouseApi.evidenceUrl(ev.path)" target="_blank" class="wh-link">
              {{ ev.name }}
            </a>
          </div>
          <div v-if="detail.logs.length" class="wh-section-title">{{ t('common.viewLog') }}</div>
          <pre v-if="detail.logs.length" class="wh-pre">{{ detail.logs.join('\n') }}</pre>
        </template>
      </GlassPanel>
    </div>
  </div>
</template>
