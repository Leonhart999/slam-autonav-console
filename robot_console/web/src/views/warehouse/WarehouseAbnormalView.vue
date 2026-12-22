<!-- 21 异常场景模拟：16 类异常自由组合（定位漂移/障碍物致盲/幻影障碍/通信丢包冻结/急停碰撞/巷道封锁等），自动生成 YAML 并执行闭环验证 -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { dateTime, duration, jobTone } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseJobs, useWarehouseStatus } from '@/warehouse/useWarehouse'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status } = useWarehouseStatus(1500)
const { jobs, detail, activeId, error, refresh, show } = useWarehouseJobs(['abnormal'], 1500)

const abnormalType = ref('localization_drift')
const shift = ref('normal_operation')
const preset = ref('cross_zone')
const target = ref('scan')
const value = ref(0.5)
const durationSec = ref(12)
const customName = ref('')
const busy = ref(false)

const running = computed(() => !!status.value?.running)
const isTransport = computed(() => abnormalType.value.startsWith('transport_'))

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function runAbnormal() {
  busy.value = true
  try {
    await warehouseApi.runAbnormal({
      abnormal_type: abnormalType.value,
      warehouse_scenario: shift.value,
      mission_preset: preset.value,
      transport_target: target.value,
      value: value.value,
      duration_sec: durationSec.value,
      name: customName.value.trim(),
    })
    ElMessage.success(t('abnormal.started'))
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

    <GlassPanel :title="t('abnormal.title')">
      <p class="wh-hint">{{ t('abnormal.hint') }}</p>
      <div class="wh-form">
        <label class="wh-field">
          <span>{{ t('abnormal.type') }}</span>
          <el-select v-model="abnormalType" filterable>
            <el-option v-for="a in status?.abnormal_types ?? []" :key="a" :value="a" :label="label('common.abnormalType', a)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('abnormal.shift') }}</span>
          <el-select v-model="shift">
            <el-option v-for="s in status?.shift_scenarios ?? []" :key="s" :value="s" :label="label('common.shift', s)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('abnormal.preset') }}</span>
          <el-select v-model="preset">
            <el-option v-for="id in Object.keys(status?.mission_presets ?? {})" :key="id" :value="id" :label="label('common.missionPreset', id)" />
          </el-select>
        </label>
        <label v-if="isTransport" class="wh-field">
          <span>{{ t('abnormal.target') }}</span>
          <el-select v-model="target">
            <el-option v-for="tg in status?.transport_targets ?? ['scan', 'odom', 'battery', 'imu']" :key="tg" :value="tg" :label="label('common.transportTarget', tg)" />
          </el-select>
        </label>
        <label class="wh-field">
          <span>{{ t('abnormal.value') }}</span>
          <el-input-number v-model="value" :step="0.1" :min="0" :max="10" controls-position="right" />
        </label>
        <label class="wh-field">
          <span>{{ t('abnormal.duration') }}</span>
          <el-input-number v-model="durationSec" :step="1" :min="0" :max="120" controls-position="right" />
        </label>
        <label class="wh-field">
          <span>{{ t('abnormal.name') }}</span>
          <el-input v-model="customName" placeholder="e.g. drift_mixed_case" />
        </label>
      </div>
      <div class="wh-actions">
        <el-button type="primary" :disabled="!running || !!activeId" :loading="busy" @click="runAbnormal">
          {{ t('abnormal.start') }}
        </el-button>
      </div>
    </GlassPanel>

    <div class="wh-cols">
      <GlassPanel :title="t('abnormal.historyTitle')" flush>
        <el-table :data="jobs" size="small" highlight-current-row @row-click="(r) => show(r.id)">
          <el-table-column prop="title" label="Scenario" min-width="160" />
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

      <GlassPanel :title="t('abnormal.resultTitle')">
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
            <dt>Final State</dt>
            <dd class="mono">{{ detail.summary.final_state || '—' }}</dd>
            <dt>Collisions</dt>
            <dd class="mono">{{ detail.summary.collisions ?? 0 }}</dd>
            <dt>Safety Latched</dt>
            <dd class="mono">{{ detail.summary.safety_latched ? t('common.yes') : t('common.no') }}</dd>
          </dl>
          <div v-if="detail.evidence.length" class="wh-section-title">Evidence (YAML / JSON / MD / JUnit)</div>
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
