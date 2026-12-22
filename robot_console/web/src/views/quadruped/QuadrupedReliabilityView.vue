<!-- 四足机器狗长稳与故障自愈可靠性测试：多轮步态切换 + 可选故障注入自愈验证 + 内存增长与时延监控 -->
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
const { jobs, detail, activeId, refresh: refreshJobs, show } = useQuadrupedJobs(['reliability'], 1200)

const running = computed(() => Boolean(status.value?.running))
const busy = ref(false)
const form = reactive({
  rounds: 4,
  gait: 'WALK' as 'WALK' | 'TROT',
  round_duration: 3.0,
  inject_recovery: true,
})

async function startTest() {
  busy.value = true
  try {
    const job = await quadrupedApi.runReliability({ ...form })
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
    <GlassPanel :title="t('reliability.panel')">
      <template #extra>
        <el-tag size="small" :type="running ? 'success' : 'info'">
          {{ running ? t('common.running') : t('common.stopped') }}
        </el-tag>
      </template>
      <p class="qp-note" style="margin: 0 0 12px">{{ t('reliability.desc') }}</p>
      <div class="qp-form">
        <label class="qp-field">
          <span>{{ t('reliability.rounds') }}</span>
          <el-input-number v-model="form.rounds" :min="1" :max="30" :step="1" controls-position="right" />
        </label>
        <label class="qp-field">
          <span>{{ t('reliability.gait') }}</span>
          <el-select v-model="form.gait">
            <el-option value="WALK" :label="t('common.state.WALK')" />
            <el-option value="TROT" :label="t('common.state.TROT')" />
          </el-select>
        </label>
        <label class="qp-field">
          <span>{{ t('reliability.roundDuration') }}</span>
          <el-input-number v-model="form.round_duration" :min="1" :max="20" :step="0.5" :precision="1" controls-position="right" />
        </label>
        <label class="qp-field">
          <span>{{ t('reliability.injectRecovery') }}</span>
          <el-switch v-model="form.inject_recovery" />
        </label>
      </div>
      <div class="qp-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="startTest">
          {{ t('reliability.start') }}
        </el-button>
        <el-button v-if="activeId" type="danger" plain @click="cancelActive">
          {{ t('common.cancel') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="qp-cols">
      <GlassPanel :title="t('reliability.historyPanel')">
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

      <GlassPanel :title="detail ? detail.title : t('reliability.historyPanel')">
        <template v-if="detail">
          <el-progress :percentage="Math.round(detail.progress)" style="margin-bottom: 10px" />
          <div class="qp-kv" style="margin-bottom: 10px">
            <div class="qp-kv-item">
              <span>Pass Rate</span>
              <strong>
                {{ detail.summary?.passed_rounds ?? '—' }} / {{ detail.summary?.rounds ?? '—' }}
                ({{ detail.summary?.pass_rate != null ? `${detail.summary.pass_rate}%` : '—' }})
              </strong>
            </div>
            <div class="qp-kv-item">
              <span>RSS Start / End</span>
              <strong>{{ fmtNum(detail.summary?.rss_start_mb, 1) }} → {{ fmtNum(detail.summary?.rss_end_mb, 1) }} MB</strong>
            </div>
            <div class="qp-kv-item">
              <span>RSS Growth</span>
              <strong>{{ fmtNum(detail.summary?.rss_growth_mb, 2) }} MB</strong>
            </div>
            <div class="qp-kv-item">
              <span>Latency avg / p95</span>
              <strong>
                {{ fmtNum(detail.summary?.latency?.avg_ms, 1) }} / {{ fmtNum(detail.summary?.latency?.p95_ms, 1) }} ms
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
