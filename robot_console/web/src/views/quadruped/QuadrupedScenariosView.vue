<!-- 四足机器狗 127 个原生确定性自动化场景库：按测试维度筛选、一键单跑/批量回归与同源证据下载 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { quadrupedApi } from '@/quadruped/api'
import { fmtDuration, fmtTime, healthTagType } from '@/quadruped/format'
import { quadrupedMessages } from '@/quadruped/messages'
import type { QuadrupedScenario } from '@/quadruped/types'
import { useQuadrupedJobs } from '@/quadruped/useQuadruped'
import { errorText } from '@/messages'
import '@/quadruped/quadruped.css'

const { t } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { jobs, detail, activeId, refresh: refreshJobs, show } = useQuadrupedJobs(['scenario'], 1500)

const scenarios = ref<QuadrupedScenario[]>([])
const kindFilter = ref('')
const keyword = ref('')
const busy = ref(false)

async function loadScenarios() {
  try {
    const res = await quadrupedApi.scenarios()
    scenarios.value = res.scenarios
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

const kinds = computed(() => Array.from(new Set(scenarios.value.map((s) => s.kind))).sort())

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return scenarios.value.filter((s) => {
    if (kindFilter.value && s.kind !== kindFilter.value) return false
    if (!kw) return true
    return (
      s.id.toLowerCase().includes(kw)
      || s.source_case_id.toLowerCase().includes(kw)
      || s.fault_type.toLowerCase().includes(kw)
      || s.kind.toLowerCase().includes(kw)
    )
  })
})

async function runOne(id: string) {
  busy.value = true
  try {
    const job = await quadrupedApi.runScenario({ scenario_id: id })
    await refreshJobs()
    await show(job.id)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}

async function runFiltered() {
  if (!filtered.value.length) return
  busy.value = true
  try {
    const job = await quadrupedApi.runScenario({
      scenario_ids: filtered.value.map((s) => s.id),
      kind_filter: kindFilter.value || undefined,
    })
    await refreshJobs()
    await show(job.id)
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}

async function cancelActive() {
  if (!activeId.value) return
  await quadrupedApi.cancelJob(activeId.value)
  await refreshJobs()
}

onMounted(() => void loadScenarios())
</script>

<template>
  <div class="qp-page">
    <GlassPanel :title="t('scenarios.panel')">
      <template #extra>
        <el-tag size="small" type="info">{{ filtered.length }} / {{ scenarios.length }}</el-tag>
      </template>
      <div class="qp-form" style="margin-bottom: 12px">
        <label class="qp-field">
          <span>{{ t('scenarios.filterKind') }}</span>
          <el-select v-model="kindFilter" clearable :placeholder="t('scenarios.allKinds')">
            <el-option value="" :label="t('scenarios.allKinds')" />
            <el-option v-for="k in kinds" :key="k" :value="k" :label="k" />
          </el-select>
        </label>
        <label class="qp-field" style="grid-column: span 2">
          <span>Search</span>
          <el-input v-model="keyword" clearable :placeholder="t('scenarios.searchPlaceholder')" />
        </label>
        <div class="qp-actions" style="margin-top: 0">
          <el-button type="primary" :disabled="!filtered.length || !!activeId" :loading="busy" @click="runFiltered">
            {{ t('scenarios.runSelected') }} ({{ filtered.length }})
          </el-button>
          <el-button v-if="activeId" type="danger" plain @click="cancelActive">{{ t('common.cancel') }}</el-button>
        </div>
      </div>

      <el-table :data="filtered" size="small" max-height="320" stripe>
        <el-table-column prop="id" :label="t('scenarios.colId')" min-width="220" show-overflow-tooltip />
        <el-table-column prop="kind" :label="t('scenarios.colKind')" width="150" />
        <el-table-column prop="source_case_id" :label="t('scenarios.colCase')" width="130" />
        <el-table-column prop="fault_type" :label="t('scenarios.colFault')" min-width="150" show-overflow-tooltip />
        <el-table-column :label="t('scenarios.colAction')" width="90" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :disabled="!!activeId" @click="runOne(row.id)">
              {{ t('scenarios.runOne') }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </GlassPanel>

    <div class="qp-cols">
      <GlassPanel :title="t('scenarios.historyPanel')">
        <el-table :data="jobs" size="small" max-height="280" @row-click="(r) => show(r.id)">
          <el-table-column prop="title" label="Title" min-width="180" show-overflow-tooltip />
          <el-table-column label="Status" width="95">
            <template #default="{ row }">
              <el-tag size="small" :type="healthTagType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Time" width="80">
            <template #default="{ row }">{{ fmtTime(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="Dur" width="70">
            <template #default="{ row }">{{ fmtDuration(row.duration_s) }}</template>
          </el-table-column>
        </el-table>
      </GlassPanel>

      <GlassPanel :title="detail ? detail.title : t('scenarios.historyPanel')">
        <template v-if="detail">
          <el-progress :percentage="Math.round(detail.progress)" style="margin-bottom: 10px" />
          <div class="qp-kv" style="margin-bottom: 10px">
            <div class="qp-kv-item"><span>Total</span><strong>{{ detail.summary?.total ?? '—' }}</strong></div>
            <div class="qp-kv-item"><span>Passed</span><strong>{{ detail.summary?.passed ?? '—' }}</strong></div>
            <div class="qp-kv-item"><span>Failed</span><strong>{{ detail.summary?.failed ?? '—' }}</strong></div>
            <div class="qp-kv-item"><span>Pass Rate</span><strong>{{ detail.summary?.pass_rate != null ? `${detail.summary.pass_rate}%` : '—' }}</strong></div>
          </div>
          <div v-if="detail.evidence && Object.keys(detail.evidence).length" class="qp-evidence" style="margin-bottom: 10px">
            <a v-for="(p, k) in detail.evidence" :key="k" :href="quadrupedApi.evidenceUrl(p)" target="_blank">
              {{ t(`common.evidence.${k}`) }}
            </a>
          </div>
          <pre class="qp-log">{{ (detail.logs ?? []).slice(-40).join('\n') || '—' }}</pre>
        </template>
        <el-empty v-else description="—" :image-size="60" />
      </GlassPanel>
    </div>
  </div>
</template>
