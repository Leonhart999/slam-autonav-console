<!-- 四足机器狗仿真总览：宇树 Go2 3D 地形实验室实时态势、按需启停与低内存模式、姿态/步态控制、0.8.0 动态续航与四足触地遥测 -->
<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import QuadrupedScene3D from './QuadrupedScene3D.vue'
import { quadrupedApi } from '@/quadruped/api'
import { fmtNum, fmtTime, healthTagType, safetyTagType } from '@/quadruped/format'
import { quadrupedMessages } from '@/quadruped/messages'
import { useQuadrupedMap, useQuadrupedStatus } from '@/quadruped/useQuadruped'
import { errorText } from '@/messages'
import '@/quadruped/quadruped.css'

const { t } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { status, error, refresh } = useQuadrupedStatus(900)
const running = computed(() => Boolean(status.value?.running))
const stopping = computed(() => status.value?.stack?.state === 'stopping')
const { map, refresh: refreshMap } = useQuadrupedMap(running, 220)

const busy = ref('')
const launchForm = reactive({
  backend: 'lite' as 'lite' | 'full',
  model: 'unitree_go2',
  terrain: 'flat',
  time_scale: 20,
})
const motionForm = reactive({
  target_state: 'WALK',
  linear_x: 0.25,
  angular_z: 0.0,
})
const endurancePreset = ref('standard_walk')

let modelInitialized = false
watch(
  () => status.value,
  (s) => {
    if (!s) return
    if (!modelInitialized && s.model) {
      launchForm.model = s.model
      modelInitialized = true
    }
    if (s.running) {
      launchForm.backend = s.backend
      launchForm.terrain = s.terrain
      endurancePreset.value = s.endurance_preset
    }
  },
  { immediate: true },
)

const st = computed(() => status.value?.state ?? null)
const contacts = computed(() => st.value?.contacts ?? null)
const legs = ['front_left', 'front_right', 'rear_left', 'rear_right'] as const

async function runAction(id: string, fn: () => Promise<unknown>, okMsg?: string) {
  busy.value = id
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

function startSim() {
  void runAction('start', () => quadrupedApi.start({
    backend: launchForm.backend,
    model: launchForm.model,
    terrain: launchForm.terrain,
    time_scale: launchForm.time_scale,
    dynamic_power: true,
  }), t('common.start'))
}

function stopSim() {
  void runAction('stop', () => quadrupedApi.stop(), t('common.stop'))
}

// 足式 / 轮式即时切换：先更新本地选中模型让 3D 视图立即重建，再同步到后端；失败时回滚
function selectModel(val: string) {
  if (!val || busy.value === 'model') return
  const prev = launchForm.model
  if (val === prev) return
  launchForm.model = val
  busy.value = 'model'
  quadrupedApi.setModel(val)
    .then(() => refreshMap())
    .catch((e) => {
      launchForm.model = prev
      ElMessage.error(errorText(e))
    })
    .finally(() => {
      busy.value = ''
    })
}

function onTerrainChange(val: string) {
  if (!running.value) return
  void runAction('terrain', () => quadrupedApi.setTerrain({ terrain_profile: val }))
}

function sendState(target: string, vx = 0, wz = 0) {
  motionForm.target_state = target
  motionForm.linear_x = vx
  motionForm.angular_z = wz
  void runAction('motion', () => quadrupedApi.setState({ target_state: target, linear_x: vx, angular_z: wz }))
}

function applyMotion() {
  void runAction('motion', () => quadrupedApi.setState({
    target_state: motionForm.target_state,
    linear_x: motionForm.linear_x,
    angular_z: motionForm.angular_z,
  }))
}

function recoverSafety() {
  void runAction('recover', () => quadrupedApi.recover(), t('common.recover'))
}

function triggerEstop() {
  void runAction('estop', () => quadrupedApi.estop(), t('common.estop'))
}

function applyEndurance() {
  void runAction('endurance', () => quadrupedApi.applyEndurance({
    preset: endurancePreset.value,
    time_scale: launchForm.time_scale,
  }))
}

function resetEndurance() {
  void runAction('reset-endurance', () => quadrupedApi.resetEndurance())
}
</script>

<template>
  <div class="qp-page">
    <el-alert v-if="error" :title="error" type="error" show-icon :closable="false" />

    <!-- 顶部 2×4 对齐核心 KPI 指标条 -->
    <div class="qp-kpis">
      <div class="qp-kpi" :class="running ? 'ok' : ''">
        <span>{{ t('overview.kpiState') }}</span>
        <strong>{{ st?.robot?.state_name ?? (running ? 'INIT' : t('common.stopped')) }}</strong>
        <small class="mono">{{ st?.robot?.gait_name ? `gait: ${st.robot.gait_name}` : `ROS_DOMAIN_ID=${status?.domain_id ?? 95}` }}</small>
      </div>
      <div
        class="qp-kpi"
        :class="st?.safety?.mode_name === 'SAFE_STOP' ? 'bad' : st?.safety?.mode_name === 'WARNING' ? 'warn' : st?.safety?.mode_name === 'READY' ? 'ok' : ''"
      >
        <span>{{ t('overview.kpiSafety') }}</span>
        <strong>
          <el-tag size="small" :type="safetyTagType(st?.safety?.mode_name)">
            {{ st?.safety?.mode_name ?? '—' }}
          </el-tag>
        </strong>
        <small>{{ st?.safety?.reason || t('common.idle') }}</small>
      </div>
      <div class="qp-kpi" :class="(st?.power?.soc_percent ?? 100) < 20 ? 'warn' : ''">
        <span>{{ t('overview.kpiSoc') }}</span>
        <strong class="mono">{{ fmtNum(st?.power?.soc_percent, 1, '%') }}</strong>
        <small class="mono">{{ fmtNum(st?.power?.voltage_v, 1, 'V') }} · {{ fmtNum(st?.power?.temperature_c, 1, '°C') }}</small>
      </div>
      <div class="qp-kpi">
        <span>{{ t('overview.kpiPower') }}</span>
        <strong class="mono">{{ fmtNum(st?.energy?.instantaneous_power_w ?? st?.power?.power_w, 1, 'W') }}</strong>
        <small class="mono">avg {{ fmtNum(st?.energy?.average_power_w, 1, 'W') }} · {{ fmtNum(st?.energy?.energy_per_km_wh, 1, ' Wh/km') }}</small>
      </div>
      <div class="qp-kpi">
        <span>{{ t('overview.kpiRange') }}</span>
        <strong class="mono">{{ fmtNum(st?.energy?.projected_runtime_minutes ?? st?.power?.estimated_runtime_minutes, 1, ' min') }}</strong>
        <small class="mono">{{ fmtNum(st?.energy?.projected_range_km ?? st?.power?.estimated_range_km, 2, ' km') }}</small>
      </div>
      <div class="qp-kpi">
        <span>{{ t('overview.kpiAttitude') }}</span>
        <strong class="mono">{{ fmtNum(st?.estimation?.roll_deg, 1, '°') }} / {{ fmtNum(st?.estimation?.pitch_deg, 1, '°') }}</strong>
        <small>{{ st?.estimation?.state_name ?? '—' }}</small>
      </div>
      <div class="qp-kpi">
        <span>{{ t('overview.kpiPerception') }}</span>
        <strong>
          <el-tag size="small" :type="healthTagType(st?.perception?.state_name)">
            {{ st?.perception?.state_name ?? '—' }}
          </el-tag>
        </strong>
        <small>{{ st?.perception?.terrain_class || launchForm.terrain }}</small>
      </div>
      <div class="qp-kpi">
        <span>{{ t('overview.kpiMemory') }}</span>
        <strong class="mono">{{ fmtNum(status?.console_rss_mb, 1, ' MB') }}</strong>
        <small class="mono">{{ status?.bridge_started ? (st?.lite_mode ? 'Bridge: Lite' : 'Bridge: Full') : 'Bridge: Off' }}</small>
      </div>
    </div>

    <!-- 主体：左 3D 宇树 Go2 实时态势，右 仿真启停与姿态步态控制 -->
    <div class="qp-cols asymmetric">
      <QuadrupedScene3D :snapshot="map" :model="launchForm.model" :running="running" :height="490" />

      <div class="qp-stack">
        <GlassPanel :title="t('overview.launchPanel')">
          <template #extra>
            <el-tag size="small" :type="running ? 'success' : 'info'">
              {{ running ? t('common.running') : t('common.stopped') }}
            </el-tag>
            <el-tag size="small" type="primary" effect="plain" class="mono">
              ROS_DOMAIN_ID={{ status?.domain_id ?? 95 }}
            </el-tag>
          </template>
          <p class="qp-note">{{ t('common.memoryHint') }}</p>
          <div class="qp-form">
            <label class="qp-field">
              <span>{{ t('overview.backend') }}</span>
              <el-select v-model="launchForm.backend" :disabled="running" size="small">
                <el-option value="lite" :label="t('common.backend.lite')" />
                <el-option value="full" :label="t('common.backend.full')" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('overview.model') }}</span>
              <el-select :model-value="launchForm.model" size="small" @update:model-value="selectModel">
                <el-option value="unitree_go2" :label="t('common.model.unitree_go2')" />
                <el-option value="unitree_go2_w" :label="t('common.model.unitree_go2_w')" />
                <el-option value="go2_edu" :label="t('common.model.go2_edu')" />
                <el-option value="generic_quadruped" :label="t('common.model.generic_quadruped')" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('overview.terrain') }}</span>
              <el-select v-model="launchForm.terrain" size="small" @change="onTerrainChange">
                <el-option value="flat" :label="t('common.terrain.flat')" />
                <el-option value="low_friction" :label="t('common.terrain.low_friction')" />
                <el-option value="soft_ground" :label="t('common.terrain.soft_ground')" />
                <el-option value="slope" :label="t('common.terrain.slope')" />
                <el-option value="stairs" :label="t('common.terrain.stairs')" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('overview.timeScale') }}</span>
              <el-input-number v-model="launchForm.time_scale" size="small" :min="1" :max="100" :step="5" controls-position="right" />
            </label>
          </div>
          <div class="qp-chips" style="margin-top: 10px">
            <el-button
              size="small"
              :type="launchForm.model === 'unitree_go2' ? 'primary' : 'default'"
              plain
              :loading="busy === 'model' && launchForm.model === 'unitree_go2'"
              @click="selectModel('unitree_go2')"
            >
              {{ t('common.modelShort.legged') }}
            </el-button>
            <el-button
              size="small"
              :type="launchForm.model === 'unitree_go2_w' ? 'primary' : 'default'"
              plain
              :loading="busy === 'model' && launchForm.model === 'unitree_go2_w'"
              @click="selectModel('unitree_go2_w')"
            >
              {{ t('common.modelShort.wheeled') }}
            </el-button>
          </div>
          <p class="qp-note" style="margin: 8px 0 0">{{ t('overview.modelSwitchHint') }}</p>
          <div class="qp-actions">
            <el-button type="primary" :loading="busy === 'start'" :disabled="running || status?.enabled === false" @click="startSim">
              {{ t('common.start') }}
            </el-button>
            <el-button
              type="danger"
              plain
              :loading="busy === 'stop' || stopping"
              :disabled="!running"
              @click="stopSim"
            >
              {{ stopping ? t('common.stopping') : t('common.stop') }}
            </el-button>
            <el-button type="success" plain :disabled="!running" :loading="busy === 'recover'" @click="recoverSafety">
              {{ t('common.recover') }}
            </el-button>
            <el-button type="danger" :disabled="!running" :loading="busy === 'estop'" @click="triggerEstop">
              {{ t('common.estop') }}
            </el-button>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('overview.quickMotion')">
          <div class="qp-chips" style="margin-bottom: 10px">
            <el-button size="small" :disabled="!running" @click="sendState('IDLE')">{{ t('common.state.IDLE') }}</el-button>
            <el-button size="small" type="primary" plain :disabled="!running" @click="sendState('STAND')">{{ t('common.state.STAND') }}</el-button>
            <el-button size="small" type="success" plain :disabled="!running" @click="sendState('WALK', 0.25, 0)">{{ t('common.state.WALK') }}</el-button>
            <el-button size="small" type="warning" plain :disabled="!running" @click="sendState('TROT', 0.40, 0)">{{ t('common.state.TROT') }}</el-button>
            <el-button size="small" type="info" plain :disabled="!running" @click="sendState('LIE_DOWN')">{{ t('common.state.LIE_DOWN') }}</el-button>
          </div>
          <div class="qp-form">
            <label class="qp-field">
              <span>{{ t('overview.linearX') }}</span>
              <el-input-number v-model="motionForm.linear_x" :min="-0.5" :max="0.5" :step="0.05" :precision="2" controls-position="right" />
            </label>
            <label class="qp-field">
              <span>{{ t('overview.angularZ') }}</span>
              <el-input-number v-model="motionForm.angular_z" :min="-1.0" :max="1.0" :step="0.1" :precision="2" controls-position="right" />
            </label>
          </div>
          <div class="qp-actions">
            <el-button type="primary" size="small" :disabled="!running" :loading="busy === 'motion'" @click="applyMotion">
              {{ t('overview.applyMotion') }}
            </el-button>
          </div>
        </GlassPanel>
      </div>
    </div>

    <!-- 底部：动态续航 + 四足触地力遥测 + 操作记录 -->
    <div class="qp-cols-3">
      <GlassPanel :title="t('overview.endurancePanel')">
        <div class="qp-form">
          <label class="qp-field" style="grid-column: 1 / -1">
            <span>{{ t('overview.endurancePreset') }}</span>
            <el-select v-model="endurancePreset">
              <el-option value="standard_walk" :label="t('common.endurance.standard_walk')" />
              <el-option value="flat_trot" :label="t('common.endurance.flat_trot')" />
              <el-option value="standby" :label="t('common.endurance.standby')" />
              <el-option value="high_load_trot" :label="t('common.endurance.high_load_trot')" />
              <el-option value="slope_walk" :label="t('common.endurance.slope_walk')" />
              <el-option value="cold_battery" :label="t('common.endurance.cold_battery')" />
              <el-option value="aged_battery" :label="t('common.endurance.aged_battery')" />
            </el-select>
          </label>
        </div>
        <div class="qp-actions">
          <el-button size="small" type="primary" :disabled="!running" :loading="busy === 'endurance'" @click="applyEndurance">
            {{ t('overview.applyEndurance') }}
          </el-button>
          <el-button size="small" :disabled="!running" :loading="busy === 'reset-endurance'" @click="resetEndurance">
            {{ t('overview.resetEndurance') }}
          </el-button>
        </div>
        <div class="qp-kv" style="margin-top: 10px">
          <div class="qp-kv-item"><span>Consumed</span><strong>{{ fmtNum(st?.energy?.consumed_energy_wh, 3, ' Wh') }}</strong></div>
          <div class="qp-kv-item"><span>Eq. Distance</span><strong>{{ fmtNum(st?.energy?.equivalent_distance_m, 1, ' m') }}</strong></div>
          <div class="qp-kv-item"><span>Peak Power</span><strong>{{ fmtNum(st?.energy?.peak_power_w, 1, ' W') }}</strong></div>
          <div class="qp-kv-item"><span>Time Scale</span><strong>{{ fmtNum(st?.energy?.time_scale, 0, 'x') }}</strong></div>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('overview.telemetryPanel')">
        <div class="qp-foot-grid">
          <div
            v-for="leg in legs" :key="leg" class="qp-foot-card"
            :class="contacts ? (contacts[leg] ? 'contact' : 'air') : ''"
          >
            <span>{{ t(`common.leg.${leg}`) }}</span>
            <strong>{{ contacts ? `${contacts.forces[leg].toFixed(0)} N` : '—' }}</strong>
          </div>
        </div>
        <div class="qp-kv" style="margin-top: 10px">
          <div class="qp-kv-item"><span>Sensor Health</span><strong>{{ st?.sensor_health?.state_name ?? '—' }}</strong></div>
          <div class="qp-kv-item"><span>Pos Drift</span><strong>{{ fmtNum(st?.sensor_health?.position_drift_m, 3, ' m') }}</strong></div>
          <div class="qp-kv-item"><span>/joint_states</span><strong>{{ fmtNum(st?.rates?.['/joint_states'], 1, ' Hz') }}</strong></div>
          <div class="qp-kv-item"><span>/quadruped/odom</span><strong>{{ fmtNum(st?.rates?.['/quadruped/odom'], 1, ' Hz') }}</strong></div>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('overview.auditPanel')">
        <el-table :data="(status?.audit ?? []).slice(0, 8)" size="small" max-height="210">
          <el-table-column label="Time" width="76">
            <template #default="{ row }">{{ fmtTime(row.time) }}</template>
          </el-table-column>
          <el-table-column prop="action" label="Action" width="110" show-overflow-tooltip />
          <el-table-column prop="detail" label="Detail" show-overflow-tooltip />
        </el-table>
      </GlassPanel>
    </div>
  </div>
</template>
