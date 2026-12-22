<!-- 四足机器狗高并发与高频指令压力测试：步态风暴 / 故障风暴 / 地形切换风暴 / HMI 指令风暴 -->
<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { quadrupedApi } from '@/quadruped/api'
import { fmtDuration, fmtNum, fmtTime, healthTagType } from '@/quadruped/format'
import { quadrupedMessages } from '@/quadruped/messages'
import { useQuadrupedJobs, useQuadrupedStatus } from '@/quadruped/useQuadruped'
import { errorText } from '@/messages'
import '@/quadruped/quadruped.css'

const { t } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { status } = useQuadrupedStatus(1200)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useQuadrupedJobs(['stress'], 1000)

const running = computed(() => Boolean(status.value?.running))
const busy = ref(false)
const stressKinds = ['mixed', 'gait_storm', 'fault_storm', 'terrain_storm', 'hmi_storm'] as const
const form = reactive({
  stress_kind: 'mixed' as (typeof stressKinds)[number],
  iterations: 20,
  interval_ms: 150,
})

async function startStress() {
  busy.value = true
  try {
    const job = await quadrupedApi.runStress({ ...form })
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
  try {
    await quadrupedApi.cancelJob(activeId.value)
    await refreshJobs()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}

async function deleteJob(id: string) {
  try {
    await quadrupedApi.deleteJob(id)
    await refreshJobs()
  } catch (e) {
    ElMessage.error(errorText(e))
  }
}
</script>

<template>
  <div class="qp-page">
    <GlassPanel :title="t('stress.panel')">
      <template #extra>
        <el-tag size="small" :type="running ? 'success' : 'info'">
          {{ running ? t('common.running') : t('common.stopped') }}
        </el-tag>
      </template>
      <p class="qp-note" style="margin: 0 0 12px">{{ t('stress.desc') }}</p>
      <div class="qp-form">
        <label class="qp-field" style="grid-column: span 2">
          <span>{{ t('stress.kind') }}</span>
          <el-select v-model="form.stress_kind">
            <el-option v-for="k in stressKinds" :key="k" :value="k" :label="t(`stress.kinds.${k}`)" />
          </el-select>
        </label>
        <label class="qp-field">
          <span>{{ t('stress.iterations') }}</span>
          <el-input-number v-model="form.iterations" :min="5" :max="120" :step="5" controls-position="right" />
        </label>
        <label class="qp-field">
          <span>{{ t('stress.intervalMs') }}</span>
          <el-input-number v-model="form.interval_ms" :min="40" :max="2000" :step="20" controls-position="right" />
        </label>
      </div>
      <div class="qp-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="startStress">
          {{ t('stress.start') }}
        </el-button>
        <el-button v-if="activeId" type="danger" plain @click="cancelActive">
          {{ t('common.cancel') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="qp-cols">
      <GlassPanel :title="t('stress.historyPanel')">
        <el-table :data="jobs" size="small" max-height="320" @row-click="(r) => show(r.id)">
          <el-table-column prop="title" label="Title" min-width="170" show-overflow-tooltip />
          <el-table-column label="Status" width="90">
            <template #default="{ row }">
              <el-tag size="small" :type="healthTagType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Time" width="80">
            <template #default="{ row }">{{ fmtTime(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="Dur" width="68">
            <template #default="{ row }">{{ fmtDuration(row.duration_s) }}</template>
          </el-table-column>
          <el-table-column width="60" fixed="right">
            <template #default="{ row }">
              <el-button
                v-if="row.id !== activeId"
                size="small"
                type="danger"
                link
                @click.stop="deleteJob(row.id)"
              >
                {{ t('common.delete') }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </GlassPanel>

      <GlassPanel :title="detail ? detail.title : t('stress.historyPanel')">
        <template v-if="detail">
          <el-progress :percentage="Math.round(detail.progress)" style="margin-bottom: 10px" />
          <div class="qp-kv" style="margin-bottom: 10px">
            <div class="qp-kv-item">
              <span>Errors / Rate</span>
              <strong>
                {{ detail.summary?.errors ?? '—' }} / {{ detail.summary?.iterations ?? '—' }}
                ({{ detail.summary?.error_rate != null ? `${detail.summary.error_rate}%` : '—' }})
              </strong>
            </div>
            <div class="qp-kv-item">
              <span>Recovered READY</span>
              <strong>{{ detail.summary?.recovered_ready ? t('common.pass') : t('common.fail') }}</strong>
            </div>
            <div class="qp-kv-item">
              <span>Peak CPU / RSS</span>
              <strong>{{ fmtNum(detail.summary?.cpu_peak_pct, 1) }}% · {{ fmtNum(detail.summary?.rss_peak_mb, 1) }} MB</strong>
            </div>
            <div class="qp-kv-item">
              <span>Latency avg / p95 / max</span>
              <strong>
                {{ fmtNum(detail.summary?.latency?.avg_ms, 1) }} / {{ fmtNum(detail.summary?.latency?.p95_ms, 1) }} / {{ fmtNum(detail.summary?.latency?.max_ms, 1) }} ms
              </strong>
            </div>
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
