<!-- 17 故障注入：业务/感知/定位故障（9 种）、通信故障代理（10 种）、物理安全输入（急停/碰撞条）、定时故障窗口（11 种）、实时 3D 地图与审计日志 -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { clockTime, num } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseMap, useWarehouseStatus } from '@/warehouse/useWarehouse'
import WarehouseMapCanvas from './WarehouseMapCanvas.vue'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status, error, refresh } = useWarehouseStatus(1000)
const { map } = useWarehouseMap(() => !!status.value?.running, 400)

const mapView = ref<InstanceType<typeof WarehouseMapCanvas> | null>(null)
const faultType = ref('localization_drift')
const faultValue = ref(0.45)
const faultDuration = ref(0)

const tTarget = ref('scan')
const tFault = ref('delay')
const tValue = ref(0.5)
const tDuration = ref(0)
const tSeed = ref(42)

const winPreset = ref('localization_drift')
const winDuration = ref(8)
const busy = ref('')

const running = computed(() => !!status.value?.running)
const bridge = computed(() => status.value?.bridge ?? null)
const fault = computed(() => bridge.value?.fault ?? null)
const tfault = computed(() => bridge.value?.transport_fault ?? null)
const safety = computed(() => bridge.value?.safety ?? null)
const win = computed(() => status.value?.window ?? { active: false })

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function runAction(tag: string, fn: () => Promise<unknown>, okMsg?: string) {
  busy.value = tag
  try {
    await fn()
    if (okMsg) ElMessage.success(okMsg)
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = ''
  }
}

const applyFault = () => runAction('bfApply', () => warehouseApi.applyFault({
  fault_type: faultType.value,
  value: faultValue.value,
  duration_sec: faultDuration.value,
  active: true,
}), t('faults.apply'))

const clearFault = () => runAction('bfClear', () => warehouseApi.clearFault(), t('faults.clear'))

const applyTransport = () => runAction('tfApply', () => warehouseApi.applyTransportFault({
  target: tTarget.value,
  fault_type: tFault.value,
  value: tValue.value,
  duration_sec: tDuration.value,
  seed: tSeed.value,
  active: true,
}), t('faults.tApply'))

const clearTransport = () => runAction('tfClear', () => warehouseApi.clearTransportFault(), t('faults.tClear'))

const setSafety = (input: 'emergency_stop' | 'bumper', active: boolean) =>
  runAction(`safety:${input}:${active}`, () => warehouseApi.setSafety(input, active))

const resetSafety = () => runAction('resetSafety', () => warehouseApi.resetSafety(), t('faults.resetSafety'))
const startWindow = () => runAction('winStart', () => warehouseApi.startWindow(winPreset.value, winDuration.value))
const cancelWindow = () => runAction('winCancel', () => warehouseApi.cancelWindow())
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
    <div v-if="win.active" class="wh-banner danger">
      <span>{{ t('faults.windowActive', { preset: label('common.windowPreset', win.preset), rem: num(win.remaining, 1) }) }}</span>
      <el-button size="small" type="danger" class="push" :loading="busy === 'winCancel'" @click="cancelWindow">
        {{ t('faults.windowCancel') }}
      </el-button>
    </div>

    <div class="wh-cols">
      <GlassPanel :title="t('faults.businessTitle')">
        <template #extra>
          <el-tag v-if="fault?.active" size="small" type="danger">
            {{ label('common.faultType', fault.fault_type) }} ({{ num(fault.value, 2) }})
          </el-tag>
          <el-tag v-else size="small" type="info">{{ t('common.inactive') }}</el-tag>
        </template>
        <p class="wh-hint">{{ t('faults.businessHint') }}</p>
        <div class="wh-form">
          <label class="wh-field">
            <span>{{ t('faults.faultType') }}</span>
            <el-select v-model="faultType">
              <el-option
                v-for="f in (status?.business_faults ?? []).filter((x) => x !== 'none')"
                :key="f"
                :value="f"
                :label="label('common.faultType', f)"
              />
            </el-select>
          </label>
          <label class="wh-field">
            <span>{{ t('faults.value') }}</span>
            <el-input-number v-model="faultValue" :step="0.1" :min="0" :max="10" controls-position="right" />
          </label>
          <label class="wh-field">
            <span>{{ t('faults.duration') }}</span>
            <el-input-number v-model="faultDuration" :step="1" :min="0" :max="300" controls-position="right" />
          </label>
        </div>
        <div class="wh-actions">
          <el-button type="danger" :disabled="!running" :loading="busy === 'bfApply'" @click="applyFault">{{ t('faults.apply') }}</el-button>
          <el-button :disabled="!running" :loading="busy === 'bfClear'" @click="clearFault">{{ t('faults.clear') }}</el-button>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('faults.transportTitle')">
        <template #extra>
          <el-tag v-if="tfault?.active" size="small" type="warning">
            {{ tfault.target }} · {{ label('common.transportFault', tfault.fault_type) }}
          </el-tag>
          <el-tag v-else size="small" type="info">{{ t('common.inactive') }}</el-tag>
        </template>
        <p class="wh-hint">{{ t('faults.transportHint') }}</p>
        <div class="wh-form">
          <label class="wh-field">
            <span>{{ t('faults.target') }}</span>
            <el-select v-model="tTarget">
              <el-option v-for="tg in status?.transport_targets ?? ['scan', 'odom', 'battery', 'imu']" :key="tg" :value="tg" :label="label('common.transportTarget', tg)" />
            </el-select>
          </label>
          <label class="wh-field">
            <span>{{ t('faults.tType') }}</span>
            <el-select v-model="tFault">
              <el-option
                v-for="tf in (status?.transport_faults ?? []).filter((x) => x !== 'none')"
                :key="tf"
                :value="tf"
                :label="label('common.transportFault', tf)"
              />
            </el-select>
          </label>
          <label class="wh-field">
            <span>{{ t('faults.tValue') }}</span>
            <el-input-number v-model="tValue" :step="0.1" :min="0" :max="20" controls-position="right" />
          </label>
          <label class="wh-field">
            <span>{{ t('faults.tDuration') }}</span>
            <el-input-number v-model="tDuration" :step="1" :min="0" :max="300" controls-position="right" />
          </label>
          <label class="wh-field">
            <span>{{ t('faults.tSeed') }}</span>
            <el-input-number v-model="tSeed" :step="1" :min="0" :max="999999" controls-position="right" />
          </label>
        </div>
        <div class="wh-actions">
          <el-button type="warning" :disabled="!running" :loading="busy === 'tfApply'" @click="applyTransport">{{ t('faults.tApply') }}</el-button>
          <el-button :disabled="!running" :loading="busy === 'tfClear'" @click="clearTransport">{{ t('faults.tClear') }}</el-button>
          <span v-if="tfault" class="mono" style="font-size: 11.5px; color: var(--ink-3)">
            rx {{ tfault.received_count }} / drop {{ tfault.dropped_count }} / dup {{ tfault.duplicated_count }}
          </span>
        </div>
      </GlassPanel>
    </div>

    <div class="wh-cols asymmetric">
      <GlassPanel :title="t('map.title')">
        <template #extra>
          <div class="wh-map-tools">
            <button type="button" class="wh-tool-btn" :title="t('map.zoomIn')" @click="mapView?.zoomIn()">
              <el-icon :size="15"><ZoomIn /></el-icon>
            </button>
            <button type="button" class="wh-tool-btn" :title="t('map.zoomOut')" @click="mapView?.zoomOut()">
              <el-icon :size="15"><ZoomOut /></el-icon>
            </button>
            <button type="button" class="wh-tool-btn" :title="t('map.resetView')" @click="mapView?.resetView()">
              <el-icon :size="15"><Aim /></el-icon>
            </button>
            <button
              type="button" class="wh-tool-btn"
              :title="mapView?.expanded ? t('map.restore') : t('map.expand')"
              @click="mapView?.toggleExpand()"
            >
              <el-icon :size="15">
                <ScaleToOriginal v-if="mapView?.expanded" />
                <FullScreen v-else />
              </el-icon>
            </button>
          </div>
        </template>
        <WarehouseMapCanvas ref="mapView" :layout="status?.map" :snapshot="map" :running="running" :height="370" />
      </GlassPanel>

      <div class="wh-stack">
        <GlassPanel :title="t('faults.safetyTitle')">
          <div class="wh-chips">
            <el-button type="danger" size="small" :disabled="!running" @click="setSafety('emergency_stop', true)">{{ t('faults.estopOn') }}</el-button>
            <el-button size="small" :disabled="!running" @click="setSafety('emergency_stop', false)">{{ t('faults.estopOff') }}</el-button>
            <el-button type="warning" size="small" :disabled="!running" @click="setSafety('bumper', true)">{{ t('faults.bumperOn') }}</el-button>
            <el-button size="small" :disabled="!running" @click="setSafety('bumper', false)">{{ t('faults.bumperOff') }}</el-button>
            <el-button type="success" size="small" :disabled="!running" @click="resetSafety">{{ t('faults.resetSafety') }}</el-button>
          </div>
          <div v-if="safety" class="wh-hint" style="margin-top: 8px">
            E-Stop: <strong>{{ safety.emergency_stop ? t('common.yes') : t('common.no') }}</strong> ·
            Bumper: <strong>{{ safety.bumper_pressed ? t('common.yes') : t('common.no') }}</strong> ·
            Latched: <strong>{{ safety.latched ? t('common.yes') : t('common.no') }}</strong>
          </div>

          <div class="wh-section-title">{{ t('faults.windowPreset') }}</div>
          <div class="wh-form">
            <label class="wh-field">
              <span>{{ t('faults.windowPreset') }}</span>
              <el-select v-model="winPreset">
                <el-option v-for="p in status?.window_presets ?? []" :key="p.id" :value="p.id" :label="label('common.windowPreset', p.id)" />
              </el-select>
            </label>
            <label class="wh-field">
              <span>{{ t('faults.windowDuration') }}</span>
              <el-input-number v-model="winDuration" :step="1" :min="1" :max="120" controls-position="right" />
            </label>
          </div>
          <div class="wh-actions">
            <el-button type="primary" :disabled="!running || win.active" :loading="busy === 'winStart'" @click="startWindow">
              {{ t('faults.windowStart') }}
            </el-button>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('faults.auditTitle')">
          <ul v-if="status?.audit.length" class="wh-list" style="max-height: 200px; overflow: auto">
            <li v-for="(item, idx) in status.audit.slice(0, 20)" :key="idx">
              <span class="mono" style="color: var(--ink-3)">{{ clockTime(item.time) }}</span>
              <span class="grow">
                <strong>{{ item.action }}</strong> · {{ item.target }}
                <span v-if="item.message" style="color: var(--ink-3)"> ({{ item.message }})</span>
              </span>
              <el-tag size="small" :type="item.ok ? 'success' : 'danger'">{{ item.ok ? 'OK' : 'ERR' }}</el-tag>
            </li>
          </ul>
          <div v-else class="wh-empty">—</div>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
