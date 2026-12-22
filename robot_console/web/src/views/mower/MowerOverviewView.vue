<!-- 01 割草仿真：启动/停止割草 SIL（模型、导航后端、传感器与语音），并展示实时任务、安全、近障、覆盖、电池、硬件与语音状态 -->
<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { clockTime, distance, duration, missionTone, num, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerMap, useMowerStatus } from '@/mower/useMower'
import MowerMapCanvas from './MowerMapCanvas.vue'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status, error, refresh } = useMowerStatus(1000)
const { map } = useMowerMap(() => !!status.value?.running, 500)

const model = ref('')
const backend = ref('')
const sensors = ref(true)
const camera = ref(true)
const voice = ref(true)
const voiceBackend = ref('log')
const rviz = ref(false)
const batteryPct = ref(50)
const initialized = ref(false)
const busy = ref('')
const mapView = ref<InstanceType<typeof MowerMapCanvas> | null>(null)

watch(status, (value) => {
  if (value && !initialized.value) {
    model.value = value.default_model
    backend.value = value.default_backend
    initialized.value = true
  }
}, { immediate: true })

const bridge = computed(() => status.value?.bridge ?? null)
const mission = computed(() => bridge.value?.mission ?? null)
const safety = computed(() => bridge.value?.safety ?? null)
const proximity = computed(() => bridge.value?.proximity ?? null)
const coverage = computed(() => bridge.value?.coverage ?? null)
const battery = computed(() => bridge.value?.battery ?? null)
const hardware = computed(() => bridge.value?.hardware ?? null)
const metrics = computed(() => bridge.value?.metrics ?? null)
const consoleMission = computed(() => bridge.value?.console_mission ?? null)
const running = computed(() => !!status.value?.running)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}
const missionStateText = (key: string | null | undefined) => label('common.missionState', key)
const proximityText = (key: string | null | undefined) => label('common.proximityState', key)
const safetyReasonText = (key: string | null | undefined) => label('common.safetyReason', key)
const localizationText = (key: string | null | undefined) => label('common.localizationMode', key)
const perceptionText = (key: string | null | undefined) => label('common.perceptionMode', key)

const safetyTone = computed(() => {
  const s = safety.value
  if (!s) return 'info'
  if (s.latched) return 'danger'
  return s.safe ? 'success' : 'warning'
})
const safetyActive = computed(() => {
  const s = safety.value
  if (!s) return [] as string[]
  const names: string[] = []
  if (s.emergency_stop) names.push('emergency_stop')
  if (s.bumper) names.push('bumper')
  if (s.lifted) names.push('lifted')
  if (s.tilted) names.push('tilted')
  if (s.out_of_bounds) names.push('out_of_bounds')
  return names
})
const poseOffset = computed(() => {
  const odom = bridge.value?.odom
  const truth = bridge.value?.ground_truth
  if (!odom || !truth) return null
  const dx = odom.x - truth.x
  const dy = odom.y - truth.y
  let dyaw = odom.yaw - truth.yaw
  while (dyaw > Math.PI) dyaw -= Math.PI * 2
  while (dyaw < -Math.PI) dyaw += Math.PI * 2
  return { dx, dy, distance: Math.hypot(dx, dy), dyaw }
})
const rateRows = computed(() => {
  const rates = bridge.value?.rates || {}
  return Object.entries(rates).map(([topic, hz]) => ({ topic, hz }))
})
const voiceEvents = computed(() => (bridge.value?.voice_events || []).slice(-8).reverse())
const nodes = computed(() => bridge.value?.nodes || [])

async function action(name: string, work: () => Promise<unknown>, okText?: string) {
  busy.value = name
  try {
    await work()
    if (okText) ElMessage.success(okText)
    await refresh()
  } catch (e) {
    ElMessage.error(errorText(e))
  } finally {
    busy.value = ''
  }
}

function startSimulation() {
  return action('start', () => mowerApi.start({
    model: model.value, backend: backend.value, sensors: sensors.value, camera: camera.value,
    voice: voice.value, voice_backend: voiceBackend.value, rviz: rviz.value,
  }), t('overview.start.running'))
}
function stopSimulation() {
  return action('stop', () => mowerApi.stop())
}
function resetSimulation() {
  return action('reset', () => mowerApi.resetSimulation())
}
function resetSafety() {
  return action('safety', () => mowerApi.resetSafety())
}
function setBattery() {
  return action('battery', () => mowerApi.setBattery(Math.max(0, Math.min(100, batteryPct.value)) / 100))
}
function voiceAction(act: string) {
  return action(`voice:${act}`, () => mowerApi.voice(act))
}
function go(path: string) {
  void router.push(path)
}
</script>

<template>
  <div class="mower-page">
    <div v-if="error" class="mower-banner danger">{{ error }}</div>
    <div v-if="!status?.enabled" class="mower-banner danger">{{ t('error.mower_disabled') }}</div>
    <div v-else-if="status && !status.install_ready" class="mower-banner">{{ t('common.installMissing') }}</div>
    <div v-if="status?.bridge_error && status.enabled" class="mower-banner danger">
      {{ t('common.bridgeError', { reason: status.bridge_error.params.reason ?? status.bridge_error.code }) }}
    </div>

    <GlassPanel :title="t('overview.start.title')">
      <template #extra>
        <span class="chip" :class="running ? 'success live' : 'info'">
          {{ running ? t('overview.start.running') : t('overview.start.stopped') }}
        </span>
        <span class="chip primary mono">ROS_DOMAIN_ID={{ status?.ros_domain_id ?? '—' }}</span>
      </template>
      <div class="mower-form">
        <label class="mower-field">
          <span>{{ t('overview.start.model') }}</span>
          <el-select v-model="model" :disabled="running" size="small">
            <el-option v-for="m in status?.models || []" :key="m" :value="m" :label="`${label('common.model', m)} (${m})`" />
          </el-select>
        </label>
        <label class="mower-field">
          <span>{{ t('overview.start.backend') }}</span>
          <el-select v-model="backend" :disabled="running" size="small">
            <el-option v-for="b in status?.backends || []" :key="b" :value="b" :label="label('common.backend', b)" />
          </el-select>
        </label>
        <label class="mower-field">
          <span>{{ t('overview.start.voiceBackend') }}</span>
          <el-select v-model="voiceBackend" :disabled="running" size="small">
            <el-option value="log" :label="t('overview.start.voiceLog')" />
            <el-option value="wav" :label="t('overview.start.voiceWav')" />
          </el-select>
        </label>
        <label class="mower-field check">
          <el-switch v-model="sensors" :disabled="running" size="small" />
          <span>{{ t('overview.start.sensors') }}</span>
        </label>
        <label class="mower-field check">
          <el-switch v-model="camera" :disabled="running" size="small" />
          <span>{{ t('overview.start.camera') }}</span>
        </label>
        <label class="mower-field check">
          <el-switch v-model="voice" :disabled="running" size="small" />
          <span>{{ t('overview.start.voice') }}</span>
        </label>
        <label class="mower-field check">
          <el-switch v-model="rviz" :disabled="running" size="small" />
          <span>{{ t('overview.start.rviz') }}</span>
        </label>
      </div>
      <p class="mower-hint" style="margin-top: 10px">{{ t('overview.start.modelHint') }} {{ t('overview.start.rvizHint') }}</p>
      <div class="mower-actions">
        <el-button type="primary" :loading="busy === 'start'" :disabled="running || !status?.enabled" @click="startSimulation">
          {{ t('overview.start.start') }}
        </el-button>
        <el-button type="danger" plain :loading="busy === 'stop' || (status?.stack?.state === 'stopping')" :disabled="!running" @click="stopSimulation">
          {{ status?.stack?.state === 'stopping' ? t('overview.start.stopping') : t('overview.start.stop') }}
        </el-button>
      </div>
      <div v-if="status" class="mower-grid-2" style="margin-top: 12px">
        <dl class="mower-kv">
          <dt>{{ t('overview.start.domain') }}</dt><dd class="mono">{{ status.ros_domain_id }}</dd>
          <dt>{{ t('overview.start.workspace') }}</dt><dd class="mono">{{ status.workspace || '—' }}</dd>
          <dt>{{ t('overview.start.uptime') }}</dt>
          <dd class="mono">{{ status.stack?.uptime != null ? duration(status.stack.uptime) : '—' }}</dd>
        </dl>
        <div v-if="status.stack?.cmd">
          <div class="mower-field"><span>{{ t('overview.start.command') }}</span></div>
          <pre class="mower-pre" style="margin-top: 4px">{{ status.stack.cmd }}</pre>
        </div>
      </div>
    </GlassPanel>

    <div class="mower-cols stretch">
      <GlassPanel :title="t('overview.status.title')">
        <div class="mower-section-title">{{ t('overview.status.mission') }}</div>
        <div class="mower-stat-grid">
          <div class="mower-stat" :class="{ ok: mission?.state === 'COMPLETED' }">
            <div class="label">{{ t('overview.field.state') }}</div>
            <div class="value">
              <span class="chip" :class="missionTone(mission?.state)">{{ missionStateText(mission?.state) }}</span>
            </div>
            <div class="sub">{{ consoleMission?.state && consoleMission.state !== 'finished' ? consoleMission.state : (mission?.message || '—') }}</div>
          </div>
          <div class="mower-stat">
            <div class="label">{{ t('overview.field.segment') }}</div>
            <div class="value mono">{{ mission?.current_segment ?? 0 }} / {{ mission?.total_segments ?? 0 }}</div>
            <div class="sub">{{ mission?.navigation_backend || '—' }} · {{ mission?.navigation_state || '—' }}</div>
          </div>
          <div class="mower-stat">
            <div class="label">{{ t('overview.field.coverage') }}</div>
            <div class="value mono">{{ pct(coverage?.coverage_ratio ?? mission?.coverage_ratio) }}</div>
            <div class="mower-bar"><i :style="{ width: `${Math.min(100, (coverage?.coverage_ratio ?? 0) * 100)}%` }" /></div>
          </div>
          <div class="mower-stat">
            <div class="label">{{ t('overview.field.missed') }} / {{ t('overview.field.repeated') }}</div>
            <div class="value mono">{{ pct(coverage?.missed_ratio) }} / {{ pct(coverage?.repeated_coverage_ratio) }}</div>
            <div class="sub">{{ num(coverage?.covered_area) }} / {{ num(coverage?.total_mowable_area) }} m²</div>
          </div>
          <div class="mower-stat">
            <div class="label">{{ t('overview.field.battery') }}</div>
            <div class="value mono">{{ pct(battery?.percentage ?? mission?.battery_percentage) }}</div>
            <div class="mower-bar"><i :style="{ width: `${Math.min(100, (battery?.percentage ?? 0) * 100)}%` }" /></div>
            <div class="sub">
              {{ num(battery?.voltage, 1) }} V
              <span v-if="battery?.charging" class="chip success" style="margin-left: 6px">⚡</span>
            </div>
          </div>
          <div class="mower-stat">
            <div class="label">{{ t('overview.field.blade') }}</div>
            <div class="value">{{ (safety?.blade_enabled ?? mission?.blade_requested) ? t('common.yes') : t('common.no') }}</div>
            <div class="sub">{{ t('overview.field.returnCount') }} {{ mission?.return_count ?? 0 }} · {{ t('overview.field.replan') }} {{ mission?.replan_count ?? 0 }}</div>
          </div>
        </div>

        <div class="mower-section-title">{{ t('overview.status.safety') }}</div>
        <div class="mower-chips" style="align-items: center">
          <span class="chip" :class="safetyTone">
            {{ safety?.latched ? t('overview.field.latchedYes') : (safety?.safe ? 'OK' : (safety?.stop_reason ? safetyReasonText(safety.stop_reason) : '—')) }}
          </span>
          <span v-if="safety?.latched" class="chip danger">{{ t('overview.field.stopReason') }}: {{ safetyReasonText(safety?.stop_reason) }}</span>
          <span v-for="name in safetyActive" :key="name" class="chip danger">{{ label('common.safetyInput', name) }}</span>
          <span v-if="bridge?.contact" class="chip danger">{{ t('overview.field.contactYes') }}</span>
        </div>

        <div class="mower-section-title">{{ t('overview.status.proximity') }}</div>
        <div class="mower-chips" style="align-items: center; margin-bottom: 8px">
          <span class="chip" :class="proximity?.state === 'CLEAR' ? 'success' : proximity?.state === 'SLOW' ? 'warning' : 'danger'">
            {{ proximityText(proximity?.state) }}
          </span>
          <span v-if="proximity?.source" class="chip info mono">{{ proximity.source }}</span>
          <span v-if="proximity?.lidar_fresh" class="chip success">{{ t('common.sensor.lidar') }}</span>
          <span v-else-if="proximity" class="chip danger">{{ t('common.sensor.lidar') }}</span>
        </div>
        <div class="mower-stat-grid">
          <div class="mower-stat"><div class="label">{{ t('overview.field.front') }}</div><div class="value mono">{{ distance(proximity?.front_distance) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.rear') }}</div><div class="value mono">{{ distance(proximity?.rear_distance) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.left') }}</div><div class="value mono">{{ distance(proximity?.left_distance) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.right') }}</div><div class="value mono">{{ distance(proximity?.right_distance) }}</div></div>
        </div>

        <div class="mower-section-title">{{ t('overview.status.faults') }}</div>
        <dl class="mower-kv">
          <dt>{{ t('overview.field.faultMode') }}</dt>
          <dd>
            <span class="chip" :class="bridge?.localization_fault?.mode && bridge.localization_fault.mode !== 'none' ? 'warning' : 'info'">
              {{ localizationText(bridge?.localization_fault?.mode) }}
            </span>
            <span v-if="bridge?.localization_fault?.mode && bridge.localization_fault.mode !== 'none'" class="mono" style="margin-left: 8px">
              Δx={{ num(bridge.localization_fault.offset_x, 2) }} Δy={{ num(bridge.localization_fault.offset_y, 2) }} Δyaw={{ num(bridge.localization_fault.offset_yaw, 3) }}
            </span>
          </dd>
          <dt>{{ t('overview.field.perception') }}</dt>
          <dd>
            <span class="chip" :class="bridge?.perception_fault?.mode && bridge.perception_fault.mode !== 'none' ? 'warning' : 'info'">
              {{ perceptionText(bridge?.perception_fault?.mode) }}
            </span>
            <span v-if="bridge?.perception_fault?.message" class="mower-hint" style="margin: 0 0 0 8px">{{ bridge.perception_fault.message }}</span>
          </dd>
          <dt>{{ t('overview.status.contact') }}</dt>
          <dd>
            <span class="chip" :class="bridge?.contact ? 'danger' : 'success'">
              {{ bridge?.contact ? t('overview.field.contactYes') : t('overview.field.contactNo') }}
            </span>
          </dd>
          <dt>{{ t('overview.status.pose') }}</dt>
          <dd v-if="bridge?.odom && bridge?.ground_truth" class="mono">
            ({{ num(bridge.odom.x) }}, {{ num(bridge.odom.y) }}, {{ num(bridge.odom.yaw) }}) /
            ({{ num(bridge.ground_truth.x) }}, {{ num(bridge.ground_truth.y) }}, {{ num(bridge.ground_truth.yaw) }})
            <span v-if="poseOffset" class="chip" :class="poseOffset.distance > 0.05 ? 'warning' : 'success'" style="margin-left: 6px">
              {{ t('overview.field.offset') }} {{ num(poseOffset.distance, 2) }} m
            </span>
          </dd>
          <dd v-else>—</dd>
        </dl>
      </GlassPanel>

      <div class="mower-stack">
        <GlassPanel :title="t('mission.map.title')">
          <template #extra>
            <div class="mower-map-tools">
              <button type="button" class="mower-tool-btn" :title="t('mission.map.zoomIn')" @click="mapView?.zoomIn()">
                <el-icon :size="15"><ZoomIn /></el-icon>
              </button>
              <button type="button" class="mower-tool-btn" :title="t('mission.map.zoomOut')" @click="mapView?.zoomOut()">
                <el-icon :size="15"><ZoomOut /></el-icon>
              </button>
              <button type="button" class="mower-tool-btn" :title="t('mission.map.resetView')" @click="mapView?.resetView()">
                <el-icon :size="15"><Aim /></el-icon>
              </button>
              <button
                type="button" class="mower-tool-btn"
                :title="mapView?.expanded ? t('mission.map.restore') : t('mission.map.expand')"
                @click="mapView?.toggleExpand()"
              >
                <el-icon :size="15">
                  <ScaleToOriginal v-if="mapView?.expanded" />
                  <FullScreen v-else />
                </el-icon>
              </button>
            </div>
          </template>
          <MowerMapCanvas ref="mapView" v-if="status" :map="map" :config="status.map" />
        </GlassPanel>

        <GlassPanel :title="t('overview.actions.title')">
          <div class="mower-actions" style="margin-top: 0">
            <el-button size="small" :loading="busy === 'reset'" :disabled="!running" @click="resetSimulation">
              {{ t('overview.actions.resetSimulation') }}
            </el-button>
            <el-button size="small" :loading="busy === 'safety'" :disabled="!running" @click="resetSafety">
              {{ t('overview.actions.resetSafety') }}
            </el-button>
            <el-button size="small" :loading="busy === 'voice:test'" :disabled="!running" @click="voiceAction('test')">
              {{ t('overview.actions.voiceTest') }}
            </el-button>
            <el-button size="small" :loading="busy === 'voice:stop'" :disabled="!running" @click="voiceAction('stop')">
              {{ t('overview.actions.voiceStop') }}
            </el-button>
            <el-button v-if="bridge?.voice_status?.enabled" size="small" :loading="busy === 'voice:disable'" :disabled="!running" @click="voiceAction('disable')">
              {{ t('overview.actions.voiceDisable') }}
            </el-button>
            <el-button v-else size="small" :loading="busy === 'voice:enable'" :disabled="!running" @click="voiceAction('enable')">
              {{ t('overview.actions.voiceEnable') }}
            </el-button>
          </div>
          <div class="mower-actions">
            <span class="mower-hint" style="margin: 0">{{ t('overview.actions.battery') }}</span>
            <el-input-number v-model="batteryPct" :min="0" :max="100" :step="5" size="small" controls-position="right" style="width: 110px" />
            <span class="mower-hint" style="margin: 0">%</span>
            <el-button size="small" :loading="busy === 'battery'" :disabled="!running" @click="setBattery">
              {{ t('overview.actions.batterySet') }}
            </el-button>
          </div>
          <p class="mower-hint" style="margin-top: 8px">
            {{ t('overview.actions.resetSimulationHint') }} {{ t('overview.actions.resetSafetyHint') }}
            <a class="mower-link" @click="go('/mower/mission')">{{ t('nav.mowerMission') }} →</a>
            <a class="mower-link" style="margin-left: 10px" @click="go('/mower/faults')">{{ t('nav.mowerFaults') }} →</a>
          </p>
        </GlassPanel>
      </div>
    </div>

    <div class="mower-cols stretch">
      <GlassPanel :title="t('overview.status.hardware')">
        <dl v-if="hardware" class="mower-kv">
          <dt>{{ t('overview.field.model') }}</dt><dd>{{ hardware.model_name }} <span class="mono">({{ hardware.product_profile }})</span></dd>
          <dt>{{ t('overview.field.drive') }}</dt><dd>{{ hardware.drive_type }}</dd>
          <dt>{{ t('overview.field.localization') }}</dt><dd>{{ hardware.localization_mode }}</dd>
          <dt>{{ t('overview.field.maxSpeed') }}</dt><dd class="mono">{{ num(hardware.maximum_speed, 2) }} m/s</dd>
          <dt>{{ t('overview.field.cuttingWidth') }}</dt><dd class="mono">{{ num(hardware.cutting_width, 2) }} m</dd>
          <dt>{{ t('overview.field.mass') }}</dt><dd class="mono">{{ num(hardware.mass_kg, 1) }} kg</dd>
          <dt>{{ t('overview.field.energyWh') }}</dt><dd class="mono">{{ num(hardware.battery_energy_wh, 0) }} Wh ({{ num(hardware.battery_voltage, 0) }} V / {{ num(hardware.battery_capacity_ah, 1) }} Ah)</dd>
          <dt>{{ t('overview.field.rtk') }}</dt><dd>{{ hardware.rtk_enabled ? hardware.rtk_fix : '—' }}</dd>
          <dt>{{ t('common.sensor.lidar') }} / {{ t('common.sensor.ultrasonic') }} / {{ t('common.sensor.camera') }}</dt>
          <dd>
            {{ hardware.lidar_enabled ? 'LiDAR' : '—' }} / {{ hardware.ultrasonic_enabled ? 'Ultrasonic' : '—' }} /
            {{ hardware.stereo_camera ? 'Stereo' : t('overview.start.camera') }}
          </dd>
        </dl>
        <div v-else class="mower-empty">{{ t('overview.field.noNodes') }}</div>
      </GlassPanel>

      <GlassPanel :title="t('overview.status.events')">
        <ul v-if="voiceEvents.length" class="mower-list">
          <li v-for="(event, index) in voiceEvents" :key="`${event.time}-${index}`">
            <span class="grow">{{ event.text || event.event_id }}</span>
            <span class="mono" style="color: var(--ink-3)">{{ clockTime(event.time) }}</span>
          </li>
        </ul>
        <div v-else class="mower-empty">{{ t('overview.field.eventsEmpty') }}</div>
      </GlassPanel>
    </div>

    <div class="mower-cols stretch">
      <GlassPanel :title="t('overview.status.nodes')">
        <div v-if="nodes.length" class="mower-chips wrap">
          <span v-for="node in nodes" :key="node" class="chip info mono" :title="node">{{ node }}</span>
        </div>
        <div v-else class="mower-empty">{{ t('overview.field.noNodes') }}</div>
        <div v-if="rateRows.length" style="margin-top: 10px">
          <table class="mower-rate-table">
            <thead><tr><th>{{ t('overview.field.topic') }}</th><th>{{ t('overview.field.hz') }}</th></tr></thead>
            <tbody>
              <tr v-for="row in rateRows" :key="row.topic">
                <td class="mono">{{ row.topic }}</td>
                <td class="mono">{{ row.hz.toFixed(1) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('overview.actions.metrics')" :tip="t('overview.actions.report')">
        <div v-if="metrics" class="mower-stat-grid">
          <div class="mower-stat"><div class="label">{{ t('mission.live.finalState') }}</div><div class="value">{{ missionStateText(metrics.final_state) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('mission.live.duration') }}</div><div class="value mono">{{ duration(metrics.duration_sec) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('mission.live.distance') }}</div><div class="value mono">{{ num(metrics.traveled_distance) }} m</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.coverage') }}</div><div class="value mono">{{ pct(metrics.coverage_ratio) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.energy') }}</div><div class="value mono">{{ num(metrics.energy_consumed, 4) }}</div></div>
          <div class="mower-stat"><div class="label">{{ t('overview.field.bladeTime') }}</div><div class="value mono">{{ duration(metrics.blade_work_time) }}</div></div>
        </div>
        <div v-else class="mower-empty">{{ t('overview.actions.noMetrics') }}</div>
        <div v-if="metrics?.markdown_report_path" class="mower-hint mono" style="margin-top: 8px">
          {{ metrics.markdown_report_path }}
        </div>
      </GlassPanel>
    </div>
  </div>
</template>

<style scoped>
.mower-rate-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.mower-rate-table th {
  text-align: left;
  color: var(--ink-3);
  font-weight: 500;
  padding: 3px 4px;
}
.mower-rate-table td {
  padding: 3px 4px;
  color: var(--ink-2);
  border-top: 1px solid var(--hairline);
}
</style>
