<!-- 四足机器狗故障注入页：全 46 类原生故障注入 + 14 套定时自动恢复故障窗口 + 一键典型异常 + 3D 实时响应 -->
<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import QuadrupedScene3D from './QuadrupedScene3D.vue'
import { quadrupedApi } from '@/quadruped/api'
import { fmtNum, healthTagType, safetyTagType } from '@/quadruped/format'
import { quadrupedMessages } from '@/quadruped/messages'
import { useQuadrupedMap, useQuadrupedStatus } from '@/quadruped/useQuadruped'
import { errorText } from '@/messages'
import '@/quadruped/quadruped.css'

const { t, te } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { status, refresh } = useQuadrupedStatus(800)
const running = computed(() => Boolean(status.value?.running))
const { map } = useQuadrupedMap(running, 220)

const busy = ref(false)
const ALL_FAULTS = [
  'estimator_jump', 'estimator_delay', 'estimator_nan',
  'camera_occlusion', 'perception_dropout', 'map_freeze',
  'imu_roll_deg', 'imu_pitch_deg', 'imu_dropout', 'imu_freeze', 'imu_outlier', 'imu_high_noise',
  'all_contact_loss', 'front_left_contact_loss', 'front_right_contact_loss',
  'rear_left_contact_loss', 'rear_right_contact_loss', 'contact_false_positive', 'contact_false_negative',
  'encoder_stuck', 'joint_command_freeze', 'mpc_infeasible', 'control_overrun', 'torque_limit_bypass',
  'actuator_overcurrent', 'actuator_overtemperature', 'feedback_dropout', 'joint_bus_disconnect', 'joint_stall',
  'battery_undervoltage', 'battery_overcurrent', 'battery_overtemperature', 'battery_low_soc',
  'can_bus_off', 'can_error_burst', 'command_link_loss', 'rc_link_loss', 'malformed_command',
  'time_sync_drift', 'control_watchdog_timeout', 'main_process_crash', 'storage_full', 'resource_leak',
  'watchdog_false_trigger', 'api_overload', 'regression_degradation',
]

const WINDOW_PRESETS = [
  'estimator_jump', 'estimator_delay', 'estimator_nan', 'camera_occlusion',
  'perception_dropout', 'map_freeze', 'imu_roll_unstable', 'imu_dropout',
  'all_contact_loss', 'encoder_stuck', 'actuator_overtemp', 'battery_low_soc',
  'can_bus_off', 'control_watchdog',
]

const QUICK_FAULTS = [
  { fault_type: 'estimator_jump', value: 1.5, duration: 5.0 },
  { fault_type: 'camera_occlusion', value: 0.92, duration: 6.0 },
  { fault_type: 'perception_dropout', value: 1.0, duration: 4.0 },
  { fault_type: 'imu_roll_deg', value: 24.0, duration: 4.0 },
  { fault_type: 'all_contact_loss', value: 1.0, duration: 4.0 },
  { fault_type: 'encoder_stuck', value: 1.0, duration: 4.0 },
  { fault_type: 'battery_low_soc', value: 12.0, duration: 8.0 },
  { fault_type: 'can_bus_off', value: 1.0, duration: 4.0 },
]

const directForm = reactive({
  fault_type: 'estimator_jump',
  value: 1.5,
  duration: 5.0,
})

const windowForm = reactive({
  preset: 'camera_occlusion',
  duration: 6.0,
})

const st = computed(() => status.value?.state ?? null)

function faultLabel(ft: string) {
  const key = `common.faultType.${ft}`
  return te(key) ? t(key) : ft
}

async function act(fn: () => Promise<unknown>) {
  busy.value = true
  try {
    await fn()
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = false
  }
}

function injectDirect() {
  void act(() => quadrupedApi.injectFault({ ...directForm }))
}
function injectQuick(item: { fault_type: string; value: number; duration: number }) {
  Object.assign(directForm, item)
  void act(() => quadrupedApi.injectFault(item))
}
function clearFault(autoRecover: boolean) {
  void act(() => quadrupedApi.clearFault(autoRecover))
}
function startWindow() {
  void act(() => quadrupedApi.startWindow(windowForm.preset, windowForm.duration))
}
function cancelWindow() {
  void act(() => quadrupedApi.cancelWindow())
}
</script>

<template>
  <div class="qp-page">
    <div class="qp-cols asymmetric">
      <QuadrupedScene3D :snapshot="map" :model="status?.model" :running="running" :height="460" />

      <div class="qp-stack">
        <GlassPanel :title="t('faults.quickCards')">
          <div class="qp-chips">
            <el-button
              v-for="item in QUICK_FAULTS" :key="item.fault_type" size="small" type="danger" plain
              :disabled="!running" :loading="busy" @click="injectQuick(item)"
            >
              {{ faultLabel(item.fault_type) }}
            </el-button>
          </div>
          <div class="qp-actions">
            <el-button size="small" :disabled="!running" @click="clearFault(false)">{{ t('faults.clear') }}</el-button>
            <el-button size="small" type="success" :disabled="!running" @click="clearFault(true)">{{ t('faults.clearRecover') }}</el-button>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('faults.directPanel')">
          <div class="qp-form">
            <label class="qp-field" style="grid-column: 1 / -1">
              <span>{{ t('faults.faultType') }}</span>
              <el-select v-model="directForm.fault_type" filterable>
                <el-option v-for="ft in ALL_FAULTS" :key="ft" :value="ft" :label="`${faultLabel(ft)} (${ft})`" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('faults.value') }}</span>
              <el-input-number v-model="directForm.value" :step="0.5" :precision="2" controls-position="right" />
            </label>
            <label class="qp-field">
              <span>{{ t('faults.duration') }}</span>
              <el-input-number v-model="directForm.duration" :min="0.1" :max="30" :step="0.5" :precision="1" controls-position="right" />
            </label>
          </div>
          <div class="qp-actions">
            <el-button type="danger" :disabled="!running" :loading="busy" @click="injectDirect">{{ t('faults.inject') }}</el-button>
          </div>
        </GlassPanel>
      </div>
    </div>

    <div class="qp-cols">
      <GlassPanel :title="t('faults.windowPanel')">
        <el-alert
          v-if="status?.window?.active" type="warning" show-icon :closable="false" style="margin-bottom: 10px"
          :title="t('faults.windowActive', { preset: status.window.preset, rem: status.window.remaining })"
        />
        <div class="qp-form">
          <label class="qp-field">
            <span>{{ t('faults.windowPreset') }}</span>
            <el-select v-model="windowForm.preset">
              <el-option v-for="p in WINDOW_PRESETS" :key="p" :value="p" :label="p" />
            </el-select>
          </label>
          <label class="qp-field">
            <span>{{ t('faults.windowDuration') }}</span>
            <el-input-number v-model="windowForm.duration" :min="0.5" :max="30" :step="0.5" controls-position="right" />
          </label>
        </div>
        <div class="qp-actions">
          <el-button type="warning" :disabled="!running" :loading="busy" @click="startWindow">{{ t('faults.startWindow') }}</el-button>
          <el-button v-if="status?.window?.active" plain @click="cancelWindow">{{ t('faults.cancelWindow') }}</el-button>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('faults.statusPanel')">
        <div class="qp-kv">
          <div class="qp-kv-item">
            <span>Safety Gate</span>
            <strong><el-tag size="small" :type="safetyTagType(st?.safety?.mode_name)">{{ st?.safety?.mode_name ?? '—' }}</el-tag></strong>
          </div>
          <div class="qp-kv-item"><span>Reason</span><strong>{{ st?.safety?.reason || '—' }}</strong></div>
          <div class="qp-kv-item">
            <span>Sensor Health</span>
            <strong><el-tag size="small" :type="healthTagType(st?.sensor_health?.state_name)">{{ st?.sensor_health?.state_name ?? '—' }}</el-tag></strong>
          </div>
          <div class="qp-kv-item"><span>Pos Drift</span><strong>{{ fmtNum(st?.sensor_health?.position_drift_m, 3, ' m') }}</strong></div>
          <div class="qp-kv-item">
            <span>Perception</span>
            <strong><el-tag size="small" :type="healthTagType(st?.perception?.state_name)">{{ st?.perception?.state_name ?? '—' }}</el-tag></strong>
          </div>
          <div class="qp-kv-item"><span>Power State</span><strong>{{ st?.power?.state_name ?? '—' }} ({{ fmtNum(st?.power?.soc_percent, 1, '%') }})</strong></div>
        </div>
      </GlassPanel>
    </div>
  </div>
</template>
