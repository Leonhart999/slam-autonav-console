<!-- 15 搬运任务：内置跨区搬运预设 + 自定义取货/投递/充电坐标、暂停/恢复/取消、实时 3D 态势（跟随/自由/俯视）与任务指标 -->
<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { duration, missionTone, num, pct } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseMap, useWarehouseStatus } from '@/warehouse/useWarehouse'
import WarehouseMapCanvas from './WarehouseMapCanvas.vue'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const router = useRouter()
const { status, error, refresh } = useWarehouseStatus(1000)
const { map } = useWarehouseMap(() => !!status.value?.running, 400)

const mapView = ref<InstanceType<typeof WarehouseMapCanvas> | null>(null)
const selectedPreset = ref('cross_zone')
const busy = ref('')
const custom = reactive({
  pickup_x: -4.7, pickup_y: 0.95, pickup_theta: 0.0,
  dropoff_x: 4.8, dropoff_y: 3.1, dropoff_theta: 0.0,
  charger_x: -5.0, charger_y: -3.1, charger_theta: 0.0,
})

const running = computed(() => !!status.value?.running)
const bridge = computed(() => status.value?.bridge ?? null)
const mission = computed(() => bridge.value?.mission ?? null)
const metrics = computed(() => bridge.value?.metrics ?? null)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

function selectPreset(id: string) {
  selectedPreset.value = id
  const p = status.value?.mission_presets?.[id]
  if (p) {
    custom.pickup_x = p.pickup.x; custom.pickup_y = p.pickup.y; custom.pickup_theta = p.pickup.theta
    custom.dropoff_x = p.dropoff.x; custom.dropoff_y = p.dropoff.y; custom.dropoff_theta = p.dropoff.theta
    custom.charger_x = p.charger.x; custom.charger_y = p.charger.y; custom.charger_theta = p.charger.theta
  }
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

const startPreset = () => runAction('preset', () => warehouseApi.missionStart({ preset: selectedPreset.value }), t('mission.started'))
const startCustom = () => runAction('custom', () => warehouseApi.missionStart({
  pickup: { x: custom.pickup_x, y: custom.pickup_y, theta: custom.pickup_theta },
  dropoff: { x: custom.dropoff_x, y: custom.dropoff_y, theta: custom.dropoff_theta },
  charger: { x: custom.charger_x, y: custom.charger_y, theta: custom.charger_theta },
}), t('mission.started'))

const pauseMission = () => runAction('pause', () => warehouseApi.missionControl('pause'))
const resumeMission = () => runAction('resume', () => warehouseApi.missionControl('resume'))
const cancelMission = () => runAction('cancel', () => warehouseApi.missionCancel())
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

    <div class="wh-cols asymmetric">
      <div class="wh-stack">
        <GlassPanel :title="t('mission.title')">
          <div class="wh-section-title">{{ t('mission.presets') }}</div>
          <div class="wh-preset-cards">
            <button
              v-for="(p, id) in status?.mission_presets ?? {}"
              :key="id"
              type="button"
              class="wh-preset-card"
              :class="{ active: selectedPreset === id }"
              @click="selectPreset(String(id))"
            >
              <strong>{{ label('common.missionPreset', String(id)) }}</strong>
              <small class="mono">P({{ p.pickup.x }}, {{ p.pickup.y }}) → D({{ p.dropoff.x }}, {{ p.dropoff.y }})</small>
            </button>
          </div>
          <div class="wh-actions">
            <el-button type="primary" :disabled="!running" :loading="busy === 'preset'" @click="startPreset">
              {{ t('mission.startPreset') }}
            </el-button>
            <el-button :disabled="!running" :loading="busy === 'pause'" @click="pauseMission">{{ t('mission.pause') }}</el-button>
            <el-button :disabled="!running" :loading="busy === 'resume'" @click="resumeMission">{{ t('mission.resume') }}</el-button>
            <el-button type="danger" :disabled="!running" :loading="busy === 'cancel'" @click="cancelMission">{{ t('mission.cancel') }}</el-button>
          </div>

          <div class="wh-section-title">{{ t('mission.custom') }}</div>
          <div class="wh-form">
            <label class="wh-field">
              <span>{{ t('mission.pickup') }} X / Y</span>
              <div style="display: flex; gap: 6px">
                <el-input-number v-model="custom.pickup_x" :step="0.2" :min="-5.6" :max="5.6" controls-position="right" />
                <el-input-number v-model="custom.pickup_y" :step="0.2" :min="-3.6" :max="3.6" controls-position="right" />
              </div>
            </label>
            <label class="wh-field">
              <span>{{ t('mission.dropoff') }} X / Y</span>
              <div style="display: flex; gap: 6px">
                <el-input-number v-model="custom.dropoff_x" :step="0.2" :min="-5.6" :max="5.6" controls-position="right" />
                <el-input-number v-model="custom.dropoff_y" :step="0.2" :min="-3.6" :max="3.6" controls-position="right" />
              </div>
            </label>
            <label class="wh-field">
              <span>{{ t('mission.charger') }} X / Y</span>
              <div style="display: flex; gap: 6px">
                <el-input-number v-model="custom.charger_x" :step="0.2" :min="-5.6" :max="5.6" controls-position="right" />
                <el-input-number v-model="custom.charger_y" :step="0.2" :min="-3.6" :max="3.6" controls-position="right" />
              </div>
            </label>
          </div>
          <div class="wh-actions">
            <el-button :disabled="!running" :loading="busy === 'custom'" @click="startCustom">
              {{ t('mission.startCustom') }}
            </el-button>
          </div>
        </GlassPanel>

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
          <WarehouseMapCanvas ref="mapView" :layout="status?.map" :snapshot="map" :running="running" :height="380" />
        </GlassPanel>
      </div>

      <div class="wh-stack">
        <GlassPanel :title="t('mission.liveTitle')">
          <template #extra>
            <el-tag size="small" :type="missionTone(mission?.state_label)">
              {{ label('common.missionState', mission?.state_label ?? 'IDLE') }}
            </el-tag>
          </template>
          <dl class="wh-kv">
            <dt>Mission ID</dt>
            <dd class="mono">{{ mission?.mission_id || '—' }}</dd>
            <dt>{{ t('mission.stage') }}</dt>
            <dd class="mono">{{ mission?.stage || '—' }}</dd>
            <dt>{{ t('mission.progress') }}</dt>
            <dd>
              <span class="mono">{{ pct(mission?.progress ?? 0) }}</span>
              <div class="wh-bar"><i :style="{ width: `${Math.round((mission?.progress ?? 0) * 100)}%` }" /></div>
            </dd>
            <dt>{{ t('mission.retries') }}</dt>
            <dd class="mono">{{ mission?.retry_count ?? 0 }}</dd>
            <dt>{{ t('mission.error') }}</dt>
            <dd class="mono">{{ mission?.error_code ? `${mission.error_code} · ${mission.error_message}` : '—' }}</dd>
          </dl>
        </GlassPanel>

        <GlassPanel :title="t('mission.metricsTitle')">
          <div v-if="!metrics" class="wh-empty">—</div>
          <dl v-else class="wh-kv">
            <dt>Mission ID</dt>
            <dd class="mono">{{ metrics.mission_id || '—' }}</dd>
            <dt>Final State</dt>
            <dd><el-tag size="small" :type="missionTone(metrics.final_state)">{{ metrics.final_state }}</el-tag></dd>
            <dt>Duration</dt>
            <dd class="mono">{{ duration(metrics.duration_sec) }}</dd>
            <dt>Distance</dt>
            <dd class="mono">{{ num(metrics.distance_m, 2) }} m</dd>
            <dt>Safety Events</dt>
            <dd class="mono">{{ metrics.safety_event_count }}</dd>
            <dt>Recoveries</dt>
            <dd class="mono">{{ metrics.recovery_count }}</dd>
            <dt>Transport Dropped</dt>
            <dd class="mono">{{ metrics.transport_dropped_count }}</dd>
          </dl>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
