<!-- 04 故障注入：传感器断流、定时故障窗口、动态障碍、安全联锁、定位漂移/跳变、障碍感知失效/幻影障碍与审计日志 -->
<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { clockTime, num } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerStatus } from '@/mower/useMower'
import type { MowerObstacle } from '@/mower/types'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status, refresh } = useMowerStatus(1000)
const busy = ref('')
const bridge = computed(() => status.value?.bridge ?? null)
const running = computed(() => !!status.value?.running)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}
const safetyReasonText = (key: string | null | undefined) => label('common.safetyReason', key)

// ---------------- 传感器开关状态（节点内部状态不直接发布，按硬件配置初始化并在操作后同步） ----------------
const sensors = reactive<Record<string, boolean>>({ obstacle: false, lidar: true, ultrasonic: true, camera: true, rtk: true })
let sensorInit = false
const SENSOR_LIST = ['obstacle', 'lidar', 'ultrasonic', 'camera', 'rtk'] as const
watch(status, (value) => {
  const hw = value?.bridge?.hardware
  if (hw && !sensorInit) {
    sensorInit = true
    sensors.obstacle = false
    sensors.lidar = hw.lidar_enabled
    sensors.ultrasonic = hw.ultrasonic_enabled
    sensors.camera = true
    sensors.rtk = hw.rtk_enabled
  }
}, { immediate: true })
// 定时故障窗口结束后恢复为正常状态
let lastWindowToken = ''
watch(() => status.value?.window, (win) => {
  if (!win) return
  const token = `${win.last_preset}:${win.last_state}:${win.active}`
  if (token !== lastWindowToken) {
    lastWindowToken = token
    if (!win.active && win.last_state !== 'IDLE' && win.last_state !== 'FAILED') {
      sensors.obstacle = false
      sensors.lidar = true
      sensors.ultrasonic = true
      sensors.camera = true
      if (status.value?.bridge?.hardware?.rtk_enabled) sensors.rtk = true
    }
  }
}, { immediate: true })
const sensorAvailable = computed(() => {
  const hw = bridge.value?.hardware
  return {
    obstacle: true,
    lidar: hw ? hw.lidar_enabled : true,
    ultrasonic: hw ? hw.ultrasonic_enabled : true,
    camera: true,
    rtk: hw ? hw.rtk_enabled : true,
  } as Record<string, boolean>
})

async function run(name: string, work: () => Promise<unknown>, okText?: string) {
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

function toggleSensor(sensor: string) {
  const next = !sensors[sensor]
  return run(`sensor:${sensor}`, async () => {
    const result = await mowerApi.faultSensor(sensor, next)
    sensors[sensor] = next
    return result
  })
}

// ---------------- 定时故障窗口 ----------------
const windowPreset = ref('lidar_dropout')
const windowDuration = ref(5)
const windowActive = computed(() => !!status.value?.window?.active)
const windowPresets = computed(() => status.value?.window_presets || [])
const windowPercent = computed(() => {
  const win = status.value?.window
  if (!win?.active || !win.duration) return 0
  return Math.max(0, Math.min(100, (1 - win.remaining / win.duration) * 100))
})
function startWindow() {
  const seconds = Number(windowDuration.value)
  if (!Number.isFinite(seconds) || seconds < 1 || seconds > 120) {
    ElMessage.warning(t('faults.window.invalidDuration'))
    return
  }
  return run('window', () => mowerApi.faultWindow(windowPreset.value, seconds))
}
function cancelWindow() {
  return run('window-cancel', () => mowerApi.faultWindowCancel())
}

// ---------------- 安全联锁 ----------------
const SAFETY = ['emergency_stop', 'bumper', 'lifted', 'tilted'] as const
const safetyActiveFlags = computed(() => {
  const s = bridge.value?.safety
  return {
    emergency_stop: !!s?.emergency_stop, bumper: !!s?.bumper, lifted: !!s?.lifted, tilted: !!s?.tilted,
  } as Record<string, boolean>
})
async function triggerSafety(name: string) {
  try {
    await ElMessageBox.confirm(
      t('faults.safety.confirmBody', { name: label('common.safetyInput', name) }),
      t('faults.safety.confirmTitle'),
      { type: 'warning', confirmButtonText: t('faults.safety.confirmOk'), cancelButtonText: t('common.none') },
    )
  } catch {
    return
  }
  await run(`safety:${name}`, () => mowerApi.faultSafety(name, true))
}
function releaseSafety(name: string) {
  return run(`safety:${name}`, () => mowerApi.faultSafety(name, false))
}
function resetSafety() {
  return run('reset-safety', () => mowerApi.resetSafety())
}

// ---------------- 动态障碍 ----------------
const obstacleForm = reactive({ obstacle_id: 'rock_1', x: -2, y: -2, radius: 0.2, velocity_x: 0, velocity_y: 0 })
const obstacles = computed<MowerObstacle[]>(() => bridge.value?.obstacles || [])
function manageObstacle(command: 'spawn' | 'move' | 'remove') {
  if (!obstacleForm.obstacle_id.trim()) {
    ElMessage.warning(t('faults.dynamic.needId'))
    return
  }
  return run(`obstacle:${command}`, () => mowerApi.obstacleManage({ command, ...obstacleForm }))
}
function removeObstacle(id: string) {
  return run(`obstacle:remove:${id}`, () => mowerApi.obstacleManage({ command: 'remove', obstacle_id: id }))
}
function resetObstacles() {
  return run('obstacles-reset', () => mowerApi.obstacleReset())
}

// ---------------- 定位故障 ----------------
const locForm = reactive({ mode: 'drift', drift_x: 0, drift_y: 0.1, drift_yaw: 0, jump_x: 1.5, jump_y: 1.2, jump_yaw: 0.6 })
const locFault = computed(() => bridge.value?.localization_fault ?? null)
const liveOffset = computed(() => {
  const odom = bridge.value?.odom
  const truth = bridge.value?.ground_truth
  if (!odom || !truth) return null
  let dyaw = odom.yaw - truth.yaw
  while (dyaw > Math.PI) dyaw -= Math.PI * 2
  while (dyaw < -Math.PI) dyaw += Math.PI * 2
  return { x: odom.x - truth.x, y: odom.y - truth.y, yaw: dyaw }
})
function applyLocalization() {
  const body: Record<string, unknown> = { mode: locForm.mode }
  if (locForm.mode === 'drift') {
    body.drift_x = locForm.drift_x; body.drift_y = locForm.drift_y; body.drift_yaw = locForm.drift_yaw
  } else if (locForm.mode === 'jump') {
    body.jump_x = locForm.jump_x; body.jump_y = locForm.jump_y; body.jump_yaw = locForm.jump_yaw
  }
  return run('localization', () => mowerApi.faultLocalization(body))
}
function clearLocalization() {
  return run('localization', () => mowerApi.faultLocalization({ mode: 'none' }))
}

// ---------------- 感知故障 ----------------
const percForm = reactive({ mode: 'blind_dynamic', phantom_x: 0.5, phantom_y: 0.5, phantom_radius: 0.25 })
const percFault = computed(() => bridge.value?.perception_fault ?? null)
const perceptionHint = computed(() => {
  if (percForm.mode === 'blind_dynamic') return t('faults.perception.blindDynamicHint')
  if (percForm.mode === 'blind_all') return t('faults.perception.blindAllHint')
  if (percForm.mode === 'phantom') return t('faults.perception.phantomHint')
  return ''
})
function applyPerception() {
  const body: Record<string, unknown> = { mode: percForm.mode }
  if (percForm.mode === 'phantom') {
    body.phantom_x = percForm.phantom_x; body.phantom_y = percForm.phantom_y; body.phantom_radius = percForm.phantom_radius
  }
  return run('perception', () => mowerApi.faultPerception(body))
}
function clearPerception() {
  return run('perception', () => mowerApi.faultPerception({ mode: 'none' }))
}

const auditRows = computed(() => (status.value?.audit || []).slice().reverse())
function go(path: string) {
  void router.push(path)
}
</script>

<template>
  <div class="mower-page">
    <div v-if="status && !running" class="mower-banner">
      {{ t('common.needRunning') }}
      <el-button class="push" size="small" type="primary" @click="go('/mower/overview')">{{ t('common.startToUse') }}</el-button>
    </div>

    <div class="mower-cols">
      <GlassPanel :title="t('faults.sensors.title')" :tip="t('faults.sensors.hint')">
        <ul class="mower-list">
          <li v-for="sensor in SENSOR_LIST" :key="sensor">
            <span class="grow">
              <strong>{{ t(`common.sensor.${sensor}`) }}</strong>
              <span v-if="!sensorAvailable[sensor]" class="mower-hint" style="margin: 0 0 0 6px">—</span>
            </span>
            <span v-if="!sensorAvailable[sensor]" class="chip info">—</span>
            <span v-else-if="sensor === 'obstacle'" class="chip" :class="sensors[sensor] ? 'warning' : 'info'">
              {{ sensors[sensor] ? t('faults.sensors.obstacleOn') : t('faults.sensors.obstacleOff') }}
            </span>
            <span v-else class="chip" :class="sensors[sensor] ? 'success' : 'warning'">
              {{ sensors[sensor] ? t('faults.sensors.streamOn') : t('faults.sensors.streamOff') }}
            </span>
            <el-button
              size="small" type="primary" :plain="sensors[sensor]"
              :loading="busy === `sensor:${sensor}`" :disabled="!running || !sensorAvailable[sensor]"
              @click="toggleSensor(sensor)"
            >
              {{ sensors[sensor] ? t('faults.sensors.toggleOff') : t('faults.sensors.toggleOn') }}
            </el-button>
          </li>
        </ul>
        <p class="mower-hint" style="margin: 10px 0 0">{{ t('faults.sensors.obstacleHint') }}</p>
      </GlassPanel>

      <GlassPanel :title="t('faults.window.title')" :tip="t('faults.window.hint')">
        <div class="mower-form">
          <label class="mower-field">
            <span>{{ t('faults.window.preset') }}</span>
            <el-select v-model="windowPreset" size="small" :disabled="windowActive || !running">
              <el-option v-for="preset in windowPresets" :key="preset.id" :value="preset.id" :label="label('common.windowPreset', preset.id)" />
            </el-select>
          </label>
          <label class="mower-field">
            <span>{{ t('faults.window.duration') }}</span>
            <el-input-number v-model="windowDuration" :min="1" :max="120" :step="1" size="small" :disabled="windowActive || !running" controls-position="right" />
          </label>
        </div>
        <div class="mower-actions">
          <el-button v-if="!windowActive" type="primary" size="small" :loading="busy === 'window'" :disabled="!running" @click="startWindow">
            {{ t('faults.window.start') }}
          </el-button>
          <el-button v-else type="danger" size="small" :loading="busy === 'window-cancel'" @click="cancelWindow">
            {{ t('faults.window.cancel') }}
          </el-button>
          <span v-if="windowActive" class="chip warning live">
            {{ label('common.windowPreset', status?.window.preset) }} · {{ t('faults.window.remaining', { sec: Math.ceil(status?.window.remaining || 0) }) }}
          </span>
          <span v-else class="chip info">{{ t('faults.window.idle') }}</span>
        </div>
        <div v-if="windowActive" class="mower-bar"><i :style="{ width: `${windowPercent}%` }" /></div>
        <div v-if="status?.window?.last_state && status.window.last_state !== 'IDLE'" class="mower-hint" style="margin-top: 10px">
          {{ t('faults.window.last') }}：
          <span class="chip" :class="status.window.last_state === 'COMPLETED' ? 'success' : status.window.last_state === 'FAILED' ? 'danger' : 'info'">
            {{ label('common.windowState', status.window.last_state) }}
          </span>
          <span v-if="status.window.recovery_errors?.length" style="color: var(--bad)"> · {{ t('faults.window.recoveryErrors') }}: {{ status.window.recovery_errors.join('; ') }}</span>
        </div>
      </GlassPanel>
    </div>

    <div class="mower-cols">
      <GlassPanel :title="t('faults.safety.title')" :tip="t('faults.safety.hint')">
        <div class="mower-chips" style="margin-bottom: 10px; align-items: center">
          <span class="chip" :class="bridge?.safety?.latched ? 'danger' : 'success'">
            {{ bridge?.safety?.latched ? t('faults.safety.latched', { reason: safetyReasonText(bridge?.safety?.stop_reason) }) : t('faults.safety.clear') }}
          </span>
          <span class="chip info">{{ t('overview.field.safe') }}: {{ bridge?.safety?.safe ? t('common.yes') : t('common.no') }}</span>
        </div>
        <ul class="mower-list">
          <li v-for="name in SAFETY" :key="name">
            <span class="grow">
              <strong>{{ label('common.safetyInput', name) }}</strong>
              <span v-if="safetyActiveFlags[name]" class="chip danger" style="margin-left: 6px">{{ t('faults.safety.activeLabel') }}</span>
            </span>
            <el-button size="small" type="danger" plain :loading="busy === `safety:${name}`" :disabled="!running || safetyActiveFlags[name]" @click="triggerSafety(name)">
              {{ t('faults.safety.trigger') }}
            </el-button>
            <el-button size="small" :loading="busy === `safety:${name}`" :disabled="!running || !safetyActiveFlags[name]" @click="releaseSafety(name)">
              {{ t('faults.safety.release') }}
            </el-button>
          </li>
        </ul>
        <div class="mower-actions">
          <el-button size="small" type="primary" :loading="busy === 'reset-safety'" :disabled="!running" @click="resetSafety">{{ t('faults.safety.reset') }}</el-button>
          <span class="mower-hint" style="margin: 0">{{ t('faults.safety.hint') }}</span>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('faults.dynamic.title')" :tip="t('faults.dynamic.hint')">
        <div class="mower-form">
          <label class="mower-field"><span>{{ t('faults.dynamic.id') }}</span><el-input v-model="obstacleForm.obstacle_id" size="small" :placeholder="t('faults.dynamic.idPlaceholder')" /></label>
          <label class="mower-field"><span>{{ t('faults.dynamic.x') }}</span><el-input-number v-model="obstacleForm.x" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('faults.dynamic.y') }}</span><el-input-number v-model="obstacleForm.y" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('faults.dynamic.radius') }}</span><el-input-number v-model="obstacleForm.radius" :min="0.02" :max="3" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('faults.dynamic.vx') }}</span><el-input-number v-model="obstacleForm.velocity_x" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          <label class="mower-field"><span>{{ t('faults.dynamic.vy') }}</span><el-input-number v-model="obstacleForm.velocity_y" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
        </div>
        <div class="mower-actions">
          <el-button size="small" type="primary" :loading="busy === 'obstacle:spawn'" :disabled="!running" @click="manageObstacle('spawn')">{{ t('faults.dynamic.spawn') }}</el-button>
          <el-button size="small" :loading="busy === 'obstacle:move'" :disabled="!running" @click="manageObstacle('move')">{{ t('faults.dynamic.move') }}</el-button>
          <el-button size="small" type="primary" plain :loading="busy === 'obstacle:remove'" :disabled="!running" @click="manageObstacle('remove')">{{ t('faults.dynamic.remove') }}</el-button>
          <el-button size="small" :loading="busy === 'obstacles-reset'" :disabled="!running" @click="resetObstacles">{{ t('faults.dynamic.reset') }}</el-button>
        </div>
        <div class="mower-section-title">{{ t('faults.dynamic.list') }} ({{ obstacles.length }})</div>
        <ul v-if="obstacles.length" class="mower-list">
          <li v-for="item in obstacles" :key="item.obstacle_id">
            <span class="grow mono">
              {{ item.obstacle_id }} ({{ num(item.x) }}, {{ num(item.y) }}) r={{ num(item.radius) }}
              · {{ t('faults.dynamic.speed') }} ({{ num(item.velocity_x) }}, {{ num(item.velocity_y) }})
            </span>
            <el-button link type="danger" size="small" :disabled="!running" @click="removeObstacle(item.obstacle_id)">{{ t('faults.dynamic.remove') }}</el-button>
          </li>
        </ul>
        <div v-else class="mower-empty">{{ t('faults.dynamic.empty') }}</div>
      </GlassPanel>
    </div>

    <div class="mower-cols">
      <GlassPanel :title="t('faults.localization.title')" :tip="t('faults.localization.hint')">
        <div class="mower-form">
          <label class="mower-field">
            <span>{{ t('faults.localization.mode') }}</span>
            <el-select v-model="locForm.mode" size="small">
              <el-option value="drift" :label="label('common.localizationMode', 'drift')" />
              <el-option value="jump" :label="label('common.localizationMode', 'jump')" />
              <el-option value="none" :label="label('common.localizationMode', 'none')" />
            </el-select>
          </label>
          <template v-if="locForm.mode === 'drift'">
            <label class="mower-field"><span>{{ t('faults.localization.driftX') }}</span><el-input-number v-model="locForm.drift_x" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.localization.driftY') }}</span><el-input-number v-model="locForm.drift_y" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.localization.driftYaw') }}</span><el-input-number v-model="locForm.drift_yaw" :step="0.02" :precision="3" size="small" controls-position="right" /></label>
          </template>
          <template v-else-if="locForm.mode === 'jump'">
            <label class="mower-field"><span>{{ t('faults.localization.jumpX') }}</span><el-input-number v-model="locForm.jump_x" :step="0.1" :precision="3" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.localization.jumpY') }}</span><el-input-number v-model="locForm.jump_y" :step="0.1" :precision="3" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.localization.jumpYaw') }}</span><el-input-number v-model="locForm.jump_yaw" :step="0.1" :precision="3" size="small" controls-position="right" /></label>
          </template>
        </div>
        <p class="mower-hint" style="margin-top: 8px">{{ locForm.mode === 'jump' ? t('faults.localization.jumpHint') : t('faults.localization.driftHint') }}</p>
        <div class="mower-actions">
          <el-button size="small" type="primary" :loading="busy === 'localization'" :disabled="!running" @click="applyLocalization">{{ t('faults.localization.apply') }}</el-button>
          <el-button size="small" :loading="busy === 'localization'" :disabled="!running" @click="clearLocalization">{{ t('faults.localization.clear') }}</el-button>
        </div>
        <div class="mower-section-title">{{ t('faults.localization.current') }}</div>
        <dl class="mower-kv">
          <dt>{{ t('faults.localization.mode') }}</dt>
          <dd>
            <span class="chip" :class="locFault?.mode && locFault.mode !== 'none' ? 'warning' : 'info'">{{ label('common.localizationMode', locFault?.mode) }}</span>
            <span class="mower-hint" style="margin: 0 0 0 8px">{{ locFault?.message || '—' }}</span>
          </dd>
          <dt>{{ t('faults.localization.offset') }}</dt>
          <dd class="mono">Δx={{ num(locFault?.offset_x, 3) }} m · Δy={{ num(locFault?.offset_y, 3) }} m · Δyaw={{ num(locFault?.offset_yaw, 3) }} rad</dd>
          <dt>{{ t('faults.localization.offsetValue') }}</dt>
          <dd v-if="liveOffset" class="mono">Δx={{ num(liveOffset.x, 3) }} m · Δy={{ num(liveOffset.y, 3) }} m · Δyaw={{ num(liveOffset.yaw, 3) }} rad</dd>
          <dd v-else>—</dd>
        </dl>
      </GlassPanel>

      <GlassPanel :title="t('faults.perception.title')" :tip="t('faults.perception.hint')">
        <div class="mower-form">
          <label class="mower-field">
            <span>{{ t('faults.perception.mode') }}</span>
            <el-select v-model="percForm.mode" size="small">
              <el-option value="blind_dynamic" :label="label('common.perceptionMode', 'blind_dynamic')" />
              <el-option value="blind_all" :label="label('common.perceptionMode', 'blind_all')" />
              <el-option value="phantom" :label="label('common.perceptionMode', 'phantom')" />
              <el-option value="none" :label="label('common.perceptionMode', 'none')" />
            </el-select>
          </label>
          <template v-if="percForm.mode === 'phantom'">
            <label class="mower-field"><span>{{ t('faults.perception.phantomX') }}</span><el-input-number v-model="percForm.phantom_x" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.perception.phantomY') }}</span><el-input-number v-model="percForm.phantom_y" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('faults.perception.phantomRadius') }}</span><el-input-number v-model="percForm.phantom_radius" :min="0.02" :max="3" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
          </template>
        </div>
        <p class="mower-hint" style="margin-top: 8px">{{ perceptionHint }}</p>
        <div class="mower-actions">
          <el-button size="small" type="primary" :loading="busy === 'perception'" :disabled="!running" @click="applyPerception">{{ t('faults.perception.apply') }}</el-button>
          <el-button size="small" :loading="busy === 'perception'" :disabled="!running" @click="clearPerception">{{ t('faults.perception.clear') }}</el-button>
        </div>
        <div class="mower-section-title">{{ t('faults.perception.current') }}</div>
        <dl class="mower-kv">
          <dt>{{ t('faults.perception.mode') }}</dt>
          <dd>
            <span class="chip" :class="percFault?.mode && percFault.mode !== 'none' ? 'warning' : 'info'">{{ label('common.perceptionMode', percFault?.mode) }}</span>
            <span class="mower-hint" style="margin: 0 0 0 8px">{{ percFault?.message || '—' }}</span>
          </dd>
          <dt v-if="percFault?.mode === 'phantom'">Phantom</dt>
          <dd v-if="percFault?.mode === 'phantom'" class="mono">
            ({{ num(percFault.phantom_x) }}, {{ num(percFault.phantom_y) }}) r={{ num(percFault.phantom_radius) }} m
          </dd>
        </dl>
      </GlassPanel>
    </div>

    <GlassPanel :title="t('faults.audit.title')">
      <el-table :data="auditRows" size="small" max-height="260">
        <el-table-column :label="t('faults.audit.time')" width="92">
          <template #default="{ row }"><span class="mono">{{ clockTime(row.time) }}</span></template>
        </el-table-column>
        <el-table-column :label="t('faults.audit.action')" min-width="190">
          <template #default="{ row }"><span class="mono">{{ row.action }}</span></template>
        </el-table-column>
        <el-table-column :label="t('faults.audit.target')" min-width="110">
          <template #default="{ row }"><span class="mono">{{ row.target }}</span></template>
        </el-table-column>
        <el-table-column :label="t('faults.audit.ok')" width="80">
          <template #default="{ row }">
            <span class="chip" :class="row.ok ? 'success' : 'danger'">{{ row.ok ? t('faults.audit.success') : t('faults.audit.failure') }}</span>
          </template>
        </el-table-column>
        <el-table-column :label="t('faults.audit.message')" min-width="240">
          <template #default="{ row }"><span style="font-size: 12px">{{ row.message }}</span></template>
        </el-table-column>
      </el-table>
      <div v-if="!auditRows.length" class="mower-empty">{{ t('faults.audit.empty') }}</div>
    </GlassPanel>
  </div>
</template>
