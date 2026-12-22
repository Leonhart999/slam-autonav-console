<!-- 四足机器狗性能、话题频率与 0.8.0 动态续航基准测试 -->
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
const { jobs, detail, activeId, refresh: refreshJobs, show } = useQuadrupedJobs(['performance'], 1000)

const running = computed(() => Boolean(status.value?.running))
const busy = ref(false)
const endurancePresets = [
  'standard_walk',
  'flat_trot',
  'standby',
  'high_load_trot',
  'slope_walk',
  'cold_battery',
  'aged_battery',
] as const

const form = reactive({
  gait: 'TROT' as 'WALK' | 'TROT',
  endurance_preset: 'flat_trot' as (typeof endurancePresets)[number],
  duration: 12,
})

async function startPerf() {
  busy.value = true
  try {
    const job = await quadrupedApi.runPerformance({ ...form })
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
    <GlassPanel :title="t('performance.panel')">
      <template #extra>
        <el-tag size="small" :type="running ? 'success' : 'info'">
          {{ running ? t('common.running') : t('common.stopped') }}
        </el-tag>
      </template>
      <p class="qp-note" style="margin: 0 0 12px">{{ t('performance.desc') }}</p>
      <div class="qp-form">
        <label class="qp-field">
          <span>{{ t('performance.gait') }}</span>
          <el-select v-model="form.gait">
            <el-option value="WALK" :label="t('common.state.WALK')" />
            <el-option value="TROT" :label="t('common.state.TROT')" />
          </el-select>
        </label>
        <label class="qp-field" style="grid-column: span 2">
          <span>{{ t('performance.endurancePreset') }}</span>
          <el-select v-model="form.endurance_preset">
            <el-option v-for="p in endurancePresets" :key="p" :value="p" :label="t(`common.endurance.${p}`)" />
          </el-select>
        </label>
        <label class="qp-field">
          <span>{{ t('performance.duration') }}</span>
          <el-input-number v-model="form.duration" :min="3" :max="120" :step="3" controls-position="right" />
        </label>
      </div>
      <div class="qp-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="startPerf">
          {{ t('performance.start') }}
        </el-button>
        <el-button v-if="activeId" type="danger" plain @click="cancelActive">
          {{ t('common.cancel') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="qp-cols">
      <GlassPanel :title="t('performance.historyPanel')">
        <el-table :data="jobs" size="small" max-height="340" @row-click="(r) => show(r.id)">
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

      <GlassPanel :title="detail ? detail.title : t('performance.historyPanel')">
        <template v-if="detail">
          <el-progress :percentage="Math.round(detail.progress)" style="margin-bottom: 10px" />
          <div class="qp-kv" style="margin-bottom: 10px">
            <div class="qp-kv-item">
              <span>Joint / Odom Hz</span>
              <strong>{{ fmtNum(detail.summary?.avg_joint_hz, 1) }} / {{ fmtNum(detail.summary?.avg_odom_hz, 1) }} Hz</strong>
            </div>
            <div class="qp-kv-item">
              <span>Avg / Peak Power</span>
              <strong>{{ fmtNum(detail.summary?.avg_power_w, 1) }} / {{ fmtNum(detail.summary?.peak_power_w, 1) }} W</strong>
            </div>
            <div class="qp-kv-item">
              <span>Energy / Efficiency</span>
              <strong>{{ fmtNum(detail.summary?.consumed_energy_wh, 2) }} Wh · {{ fmtNum(detail.summary?.energy_per_km_wh, 1) }} Wh/km</strong>
            </div>
            <div class="qp-kv-item">
              <span>Projected Runtime / Range</span>
              <strong>{{ fmtNum(detail.summary?.projected_runtime_minutes, 1) }} min · {{ fmtNum(detail.summary?.projected_range_km, 2) }} km</strong>
            </div>
            <div class="qp-kv-item">
              <span>Avg CPU / Peak RSS</span>
              <strong>{{ fmtNum(detail.summary?.avg_cpu_pct, 1) }}% · {{ fmtNum(detail.summary?.peak_rss_mb, 1) }} MB</strong>
            </div>
            <div class="qp-kv-item">
              <span>Final SOC / Loop p99</span>
              <strong>{{ fmtNum(detail.summary?.final_soc_percent, 1) }}% · {{ fmtNum(detail.summary?.loop_p99_ms, 2) }} ms</strong>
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
