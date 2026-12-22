<!-- 四足机器狗步态巡检与续航任务页：任务预设、步态/速度/地形/续航联动编排 + 宇树 Go2 3D 态势 -->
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

const { t } = useI18n({ useScope: 'local', messages: quadrupedMessages })
const { status, refresh } = useQuadrupedStatus(900)
const running = computed(() => Boolean(status.value?.running))
const { map } = useQuadrupedMap(running, 220)

const busy = ref(false)
const PRESET_MAP: Record<string, { gait: string; linear_x: number; angular_z: number; duration: number; terrain: string; endurance_preset: string }> = {
  patrol_walk: { gait: 'WALK', linear_x: 0.25, angular_z: 0.15, duration: 18, terrain: 'flat', endurance_preset: 'standard_walk' },
  fast_trot: { gait: 'TROT', linear_x: 0.42, angular_z: 0.22, duration: 20, terrain: 'flat', endurance_preset: 'flat_trot' },
  slope_climb: { gait: 'WALK', linear_x: 0.18, angular_z: 0.0, duration: 16, terrain: 'slope', endurance_preset: 'slope_walk' },
  stairs_ascend: { gait: 'WALK', linear_x: 0.15, angular_z: 0.0, duration: 16, terrain: 'stairs', endurance_preset: 'slope_walk' },
  cold_endurance: { gait: 'TROT', linear_x: 0.30, angular_z: 0.10, duration: 24, terrain: 'low_friction', endurance_preset: 'cold_battery' },
}

const form = reactive({
  preset: 'patrol_walk',
  gait: 'WALK',
  linear_x: 0.25,
  angular_z: 0.15,
  duration: 18,
  terrain: 'flat',
  endurance_preset: 'standard_walk',
})

function onPresetChange(key: string) {
  const p = PRESET_MAP[key]
  if (!p) return
  Object.assign(form, p)
}

const mission = computed(() => status.value?.mission ?? null)
const st = computed(() => status.value?.state ?? null)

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

function startMission() {
  void act(() => quadrupedApi.missionStart({ ...form }))
}
function pauseMission() {
  void act(() => quadrupedApi.missionControl('pause'))
}
function resumeMission() {
  void act(() => quadrupedApi.missionControl('resume'))
}
function cancelMission() {
  void act(() => quadrupedApi.missionCancel())
}
</script>

<template>
  <div class="qp-page">
    <div class="qp-cols asymmetric">
      <QuadrupedScene3D :snapshot="map" :model="status?.model" :running="running" :height="480" />

      <div class="qp-stack">
        <GlassPanel :title="t('mission.panel')">
          <div class="qp-form">
            <label class="qp-field">
              <span>{{ t('mission.preset') }}</span>
              <el-select v-model="form.preset" @change="onPresetChange">
                <el-option v-for="key in Object.keys(PRESET_MAP)" :key="key" :value="key" :label="t(`mission.presets.${key}`)" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('mission.gait') }}</span>
              <el-select v-model="form.gait">
                <el-option value="WALK" :label="t('common.state.WALK')" />
                <el-option value="TROT" :label="t('common.state.TROT')" />
              </el-select>
            </label>
            <label class="qp-field">
              <span>{{ t('mission.linearX') }}</span>
              <el-input-number v-model="form.linear_x" :min="-0.5" :max="0.5" :step="0.05" :precision="2" controls-position="right" />
            </label>
            <label class="qp-field">
              <span>{{ t('mission.angularZ') }}</span>
              <el-input-number v-model="form.angular_z" :min="-1.0" :max="1.0" :step="0.1" :precision="2" controls-position="right" />
            </label>
            <label class="qp-field">
              <span>{{ t('mission.duration') }}</span>
              <el-input-number v-model="form.duration" :min="4" :max="180" :step="2" controls-position="right" />
            </label>
            <label class="qp-field">
              <span>{{ t('mission.terrain') }}</span>
              <el-select v-model="form.terrain">
                <el-option value="flat" :label="t('common.terrain.flat')" />
                <el-option value="low_friction" :label="t('common.terrain.low_friction')" />
                <el-option value="soft_ground" :label="t('common.terrain.soft_ground')" />
                <el-option value="slope" :label="t('common.terrain.slope')" />
                <el-option value="stairs" :label="t('common.terrain.stairs')" />
              </el-select>
            </label>
            <label class="qp-field" style="grid-column: 1 / -1">
              <span>{{ t('mission.endurance') }}</span>
              <el-select v-model="form.endurance_preset">
                <el-option value="standard_walk" :label="t('common.endurance.standard_walk')" />
                <el-option value="flat_trot" :label="t('common.endurance.flat_trot')" />
                <el-option value="high_load_trot" :label="t('common.endurance.high_load_trot')" />
                <el-option value="slope_walk" :label="t('common.endurance.slope_walk')" />
                <el-option value="cold_battery" :label="t('common.endurance.cold_battery')" />
                <el-option value="aged_battery" :label="t('common.endurance.aged_battery')" />
              </el-select>
            </label>
          </div>

          <div class="qp-actions">
            <el-button type="primary" :disabled="!running" :loading="busy" @click="startMission">{{ t('mission.start') }}</el-button>
            <el-button v-if="mission?.status === 'running'" type="warning" plain @click="pauseMission">{{ t('mission.pause') }}</el-button>
            <el-button v-if="mission?.status === 'paused'" type="success" plain @click="resumeMission">{{ t('mission.resume') }}</el-button>
            <el-button type="danger" plain :disabled="!running" @click="cancelMission">{{ t('mission.cancel') }}</el-button>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('mission.statusPanel')">
          <template #extra>
            <el-tag size="small" :type="healthTagType(mission?.status)">{{ mission?.status ?? 'idle' }}</el-tag>
          </template>
          <el-progress :percentage="Math.round(mission?.progress ?? 0)" :stroke-width="14" style="margin-bottom: 12px" />
          <div class="qp-kv">
            <div class="qp-kv-item"><span>Message</span><strong>{{ mission?.message || '—' }}</strong></div>
            <div class="qp-kv-item"><span>Safety</span><strong><el-tag size="small" :type="safetyTagType(st?.safety?.mode_name)">{{ st?.safety?.mode_name ?? '—' }}</el-tag></strong></div>
            <div class="qp-kv-item"><span>SOC</span><strong>{{ fmtNum(st?.power?.soc_percent, 1, '%') }}</strong></div>
            <div class="qp-kv-item"><span>Power</span><strong>{{ fmtNum(st?.energy?.instantaneous_power_w, 1, ' W') }}</strong></div>
            <div class="qp-kv-item"><span>Eq. Distance</span><strong>{{ fmtNum(st?.energy?.equivalent_distance_m, 1, ' m') }}</strong></div>
            <div class="qp-kv-item"><span>Range Est</span><strong>{{ fmtNum(st?.energy?.projected_range_km, 2, ' km') }}</strong></div>
          </div>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
