<!-- 四足机器狗异常场景闭环仿真：定位漂移/跳变、相机遮挡致盲、IMU 失稳、四足触地丢失、编码器卡死、CAN Bus-Off 等 16 类异常 + 3D 实时观测 -->
<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import QuadrupedScene3D from './QuadrupedScene3D.vue'
import { quadrupedApi } from '@/quadruped/api'
import { fmtDuration, fmtNum, fmtTime, healthTagType } from '@/quadruped/format'
import { quadrupedMessages } from '@/quadruped/messages'
import { useQuadrupedJobs, useQuadrupedMap, useQuadrupedStatus } from '@/quadruped/useQuadruped'
import { errorText } from '@/messages'
import '@/quadruped/quadruped.css'

const { t } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { status } = useQuadrupedStatus(900)
const running = computed(() => Boolean(status.value?.running))
const { map } = useQuadrupedMap(running, 240)
const { jobs, detail, activeId, refresh: refreshJobs, show } = useQuadrupedJobs(['abnormal'], 1000)

const abnormalTypes = [
  'localization_drift',
  'estimator_delay',
  'estimator_nan',
  'obstacle_blind',
  'perception_dropout',
  'map_freeze',
  'imu_roll_unstable',
  'imu_dropout',
  'all_contact_loss',
  'encoder_stuck',
  'actuator_overtemp',
  'battery_low_soc',
  'can_bus_off',
  'command_link_loss',
  'control_watchdog',
  'emergency_stop',
] as const

const quickTypes = [
  'localization_drift',
  'obstacle_blind',
  'imu_roll_unstable',
  'all_contact_loss',
  'encoder_stuck',
  'can_bus_off',
] as const

const busy = ref(false)
const form = reactive({
  abnormal_type: 'localization_drift' as (typeof abnormalTypes)[number],
  gait: 'WALK' as 'WALK' | 'TROT',
  duration: 5.0,
  magnitude: 1.0,
})

async function runAbnormal(overrideType?: (typeof abnormalTypes)[number]) {
  if (overrideType) form.abnormal_type = overrideType
  busy.value = true
  try {
    const job = await quadrupedApi.runAbnormal({ ...form })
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
    <div class="qp-cols asymmetric stretch">
      <QuadrupedScene3D
        :snapshot="map"
        :model="status?.model ?? 'unitree_go2'"
        :height="360"
        :running="running"
      />

      <GlassPanel :title="t('abnormal.panel')">
        <template #extra>
          <el-tag size="small" :type="running ? 'success' : 'info'">
            {{ running ? t('common.running') : t('common.stopped') }}
          </el-tag>
        </template>
        <p class="qp-note" style="margin: 0 0 10px">{{ t('abnormal.desc') }}</p>
        <div class="qp-form">
          <label class="qp-field" style="grid-column: span 2">
            <span>{{ t('abnormal.abnormalType') }}</span>
            <el-select v-model="form.abnormal_type" filterable>
              <el-option
                v-for="k in abnormalTypes"
                :key="k"
                :value="k"
                :label="t(`abnormal.types.${k}`)"
              />
            </el-select>
          </label>
          <label class="qp-field">
            <span>{{ t('abnormal.gait') }}</span>
            <el-select v-model="form.gait">
              <el-option value="WALK" :label="t('common.state.WALK')" />
              <el-option value="TROT" :label="t('common.state.TROT')" />
            </el-select>
          </label>
          <label class="qp-field">
            <span>{{ t('abnormal.duration') }}</span>
            <el-input-number v-model="form.duration" :min="1" :max="25" :step="1" :precision="1" controls-position="right" />
          </label>
          <label class="qp-field">
            <span>{{ t('abnormal.magnitude') }}</span>
            <el-input-number v-model="form.magnitude" :min="0" :max="500" :step="0.5" :precision="2" controls-position="right" />
          </label>
        </div>
        <div class="qp-actions">
          <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="runAbnormal()">
            {{ t('abnormal.start') }}
          </el-button>
          <el-button v-if="activeId" type="danger" plain @click="cancelActive">
            {{ t('common.cancel') }}
          </el-button>
        </div>
        <div class="qp-chips" style="margin-top: 10px">
          <el-button
            v-for="q in quickTypes"
            :key="q"
            size="small"
            plain
            :disabled="!running || !!activeId"
            @click="runAbnormal(q)"
          >
            {{ t(`abnormal.types.${q}`).split('（')[0].split(' (')[0] }}
          </el-button>
        </div>
      </GlassPanel>
    </div>

    <div class="qp-cols">
      <GlassPanel :title="t('abnormal.historyPanel')">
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

      <GlassPanel :title="detail ? detail.title : t('abnormal.historyPanel')">
        <template v-if="detail">
          <el-progress :percentage="Math.round(detail.progress)" style="margin-bottom: 10px" />
          <div class="qp-kv" style="margin-bottom: 10px">
            <div class="qp-kv-item">
              <span>Detected / Latched</span>
              <strong>
                {{ detail.summary?.detected ? 'YES' : 'NO' }} / {{ detail.summary?.safety_stop_latched ? 'LATCHED' : 'CLEAR' }}
              </strong>
            </div>
            <div class="qp-kv-item">
              <span>Detection Latency</span>
              <strong>{{ detail.summary?.detection_latency_s != null ? `${fmtNum(detail.summary.detection_latency_s, 3)} s` : '—' }}</strong>
            </div>
            <div class="qp-kv-item">
              <span>Max Roll / Drift</span>
              <strong>{{ fmtNum(detail.summary?.max_roll_deg, 2) }}° · {{ fmtNum(detail.summary?.max_position_drift_m, 3) }} m</strong>
            </div>
            <div class="qp-kv-item">
              <span>Recovered READY</span>
              <strong>{{ detail.summary?.recovered_ready ? t('common.pass') : t('common.fail') }}</strong>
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
