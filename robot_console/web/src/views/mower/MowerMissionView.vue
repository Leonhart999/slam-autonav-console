<!-- 02 割草任务：覆盖路径规划预览、下发自主割草任务（暂停/恢复/重规划/跳段/取消）与草坪/覆盖实时预览 -->
<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { mowerApi } from '@/mower/api'
import { duration, missionTone, num, pct } from '@/mower/format'
import { mowerMessages } from '@/mower/messages'
import { useMowerMap, useMowerStatus } from '@/mower/useMower'
import MowerMapCanvas from './MowerMapCanvas.vue'

const { t, te } = useI18n({ useScope: 'local', messages: mowerMessages })
const router = useRouter()
const { status, error, refresh } = useMowerStatus(1000)
const { map } = useMowerMap(() => !!status.value?.running, 500)

const planForm = ref({
  min_x: -4, min_y: -3, max_x: 4, max_y: 3,
  cutting_width: 0.42, overlap_ratio: 0.1, safety_margin: 0.25, sweep_angle: 0,
})
const planResult = ref<{ success: boolean; message: string; lane_count: number; estimated_distance: number } | null>(null)
const goalForm = ref({
  lawn_id: 'simple_lawn_v1', target_coverage_ratio: 0.5, cutting_width: 0.42,
  overlap_ratio: 0.1, sweep_angle: 0, include_edge_pass: false, enable_recharge: true,
})
const busy = ref('')
const mapView = ref<InstanceType<typeof MowerMapCanvas> | null>(null)

const running = computed(() => !!status.value?.running)
const bridge = computed(() => status.value?.bridge ?? null)
const mission = computed(() => bridge.value?.mission ?? null)
const consoleMission = computed(() => bridge.value?.console_mission ?? null)
const feedback = computed(() => consoleMission.value?.feedback ?? null)
const result = computed(() => consoleMission.value?.result ?? null)
const ACTIVE = ['PLANNING', 'MOWING', 'PAUSED', 'BLOCKED', 'RECOVERING', 'REPLANNING', 'RESUMING',
  'RETURNING_TO_DOCK', 'CHARGING', 'FINAL_RETURN', 'NAVIGATING', 'AVOIDING']
const active = computed(() => {
  const cm = consoleMission.value
  if (cm && !cm.result && cm.state !== 'finished') return true
  return !!mission.value && ACTIVE.includes(mission.value.state)
})
const paused = computed(() => mission.value?.state === 'PAUSED' || feedback.value?.state === 'PAUSED')

function stateText(state: string | null | undefined): string {
  if (!state) return '—'
  const key = `common.missionState.${state}`
  return te(key) ? t(key) : state
}

const planTouched = ref(false)
const goalTouched = ref(false)
// 割幅随硬件配置变化：首次拿到硬件信息时同步默认割幅（用户改过则不再覆盖）
let hwSynced = false
watch(status, (value) => {
  const hw = value?.bridge?.hardware
  if (hw?.cutting_width && !hwSynced) {
    hwSynced = true
    if (!planTouched.value) planForm.value.cutting_width = Number(hw.cutting_width.toFixed(2))
    if (!goalTouched.value) goalForm.value.cutting_width = Number(hw.cutting_width.toFixed(2))
  }
}, { immediate: true })

async function action(name: string, work: () => Promise<unknown>, okText?: string) {
  busy.value = name
  try {
    const response = await work()
    if (okText) ElMessage.success(okText)
    await refresh()
    return response
  } catch (e) {
    ElMessage.error(errorText(e))
    return null
  } finally {
    busy.value = ''
  }
}

async function runPlan() {
  planTouched.value = true
  const response = await action('plan', () => mowerApi.plan(planForm.value))
  if (response) {
    planResult.value = response as typeof planResult.value
    await new Promise((resolve) => setTimeout(resolve, 600))
  }
}
async function startMission() {
  goalTouched.value = true
  await action('start', () => mowerApi.missionStart(goalForm.value), t('mission.goal.start'))
}
async function control(command: string) {
  await action(command, () => mowerApi.missionControl(command))
}
async function cancelMission() {
  await action('cancel', () => mowerApi.missionCancel())
}
function go(path: string) {
  void router.push(path)
}
</script>

<template>
  <div class="mower-page">
    <div v-if="error" class="mower-banner danger">{{ error }}</div>
    <div v-if="status && !running" class="mower-banner">
      {{ t('common.needRunning') }}
      <el-button class="push" size="small" type="primary" @click="go('/mower/overview')">{{ t('common.startToUse') }}</el-button>
    </div>

    <div class="mower-cols">
      <div class="mower-page">
        <GlassPanel :title="t('mission.goal.title')">
          <p class="mower-hint">{{ t('mission.goal.hint') }}</p>
          <div class="mower-form">
            <label class="mower-field">
              <span>{{ t('mission.goal.lawnId') }}</span>
              <el-input v-model="goalForm.lawn_id" size="small" />
            </label>
            <label class="mower-field">
              <span>{{ t('mission.goal.target') }} (0–1)</span>
              <el-input-number v-model="goalForm.target_coverage_ratio" :min="0.01" :max="1" :step="0.05" :precision="2" size="small" controls-position="right" />
            </label>
            <label class="mower-field">
              <span>{{ t('mission.goal.cuttingWidth') }}</span>
              <el-input-number v-model="goalForm.cutting_width" :min="0.1" :max="2" :step="0.01" :precision="2" size="small" controls-position="right" @change="goalTouched = true" />
            </label>
            <label class="mower-field">
              <span>{{ t('mission.goal.overlap') }}</span>
              <el-input-number v-model="goalForm.overlap_ratio" :min="0" :max="0.9" :step="0.05" :precision="2" size="small" controls-position="right" />
            </label>
            <label class="mower-field">
              <span>{{ t('mission.goal.sweep') }}</span>
              <el-input-number v-model="goalForm.sweep_angle" :min="-3.14" :max="3.14" :step="0.1" :precision="2" size="small" controls-position="right" />
            </label>
            <label class="mower-field check">
              <el-switch v-model="goalForm.include_edge_pass" size="small" />
              <span>{{ t('mission.goal.edgePass') }}</span>
            </label>
            <label class="mower-field check">
              <el-switch v-model="goalForm.enable_recharge" size="small" />
              <span>{{ t('mission.goal.recharge') }}</span>
            </label>
          </div>
          <div class="mower-actions">
            <el-button type="primary" :loading="busy === 'start'" :disabled="!running || active" @click="startMission">
              {{ t('mission.goal.start') }}
            </el-button>
            <el-button :loading="busy === 'pause'" :disabled="!active || paused" @click="control('pause')">{{ t('mission.goal.pause') }}</el-button>
            <el-button :loading="busy === 'resume'" :disabled="!active || !paused" @click="control('resume')">{{ t('mission.goal.resume') }}</el-button>
            <el-button :loading="busy === 'replan'" :disabled="!active" @click="control('replan')">{{ t('mission.goal.replan') }}</el-button>
            <el-button :loading="busy === 'skip'" :disabled="!active" @click="control('skip')">{{ t('mission.goal.skip') }}</el-button>
            <el-button type="danger" plain :loading="busy === 'cancel'" :disabled="!active" @click="cancelMission">{{ t('mission.goal.cancel') }}</el-button>
          </div>
          <p class="mower-hint" style="margin-top: 8px">{{ active ? t('mission.goal.busyHint') : t('mission.goal.idleHint') }}</p>
        </GlassPanel>

        <GlassPanel :title="t('mission.plan.title')">
          <p class="mower-hint">{{ t('mission.plan.hint') }}</p>
          <div class="mower-form">
            <label class="mower-field"><span>{{ t('mission.plan.minX') }}</span><el-input-number v-model="planForm.min_x" :step="0.5" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.minY') }}</span><el-input-number v-model="planForm.min_y" :step="0.5" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.maxX') }}</span><el-input-number v-model="planForm.max_x" :step="0.5" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.maxY') }}</span><el-input-number v-model="planForm.max_y" :step="0.5" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.cuttingWidth') }}</span><el-input-number v-model="planForm.cutting_width" :min="0.05" :max="2" :step="0.01" :precision="2" size="small" controls-position="right" @change="planTouched = true" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.overlap') }}</span><el-input-number v-model="planForm.overlap_ratio" :min="0" :max="0.9" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.safetyMargin') }}</span><el-input-number v-model="planForm.safety_margin" :min="0" :max="2" :step="0.05" :precision="2" size="small" controls-position="right" /></label>
            <label class="mower-field"><span>{{ t('mission.plan.sweep') }}</span><el-input-number v-model="planForm.sweep_angle" :min="-3.14" :max="3.14" :step="0.1" :precision="2" size="small" controls-position="right" /></label>
          </div>
          <div class="mower-actions">
            <el-button :loading="busy === 'plan'" :disabled="!running" @click="runPlan">{{ t('mission.plan.plan') }}</el-button>
            <template v-if="planResult">
              <span class="chip" :class="planResult.success ? 'success' : 'danger'">{{ planResult.message }}</span>
              <span class="chip info">{{ t('mission.plan.lanes') }}: {{ planResult.lane_count }}</span>
              <span class="chip info">{{ t('mission.plan.distance') }}: {{ num(planResult.estimated_distance, 1) }} m</span>
            </template>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('mission.live.title')">
          <div class="mower-stat-grid">
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.state') }}</div>
              <div class="value"><span class="chip" :class="missionTone(feedback?.state || mission?.state)">{{ stateText(feedback?.state || mission?.state) }}</span></div>
              <div class="sub">{{ mission?.message || '—' }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.segment') }}</div>
              <div class="value mono">{{ feedback?.current_segment ?? mission?.current_segment ?? 0 }} / {{ feedback?.total_segments ?? mission?.total_segments ?? 0 }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.coverage') }}</div>
              <div class="value mono">{{ pct(feedback?.coverage_ratio ?? mission?.coverage_ratio) }}</div>
              <div class="mower-bar"><i :style="{ width: `${Math.min(100, (feedback?.coverage_ratio ?? mission?.coverage_ratio ?? 0) * 100)}%` }" /></div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.battery') }}</div>
              <div class="value mono">{{ pct(feedback?.battery_percentage ?? mission?.battery_percentage) }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.pauseCount') }} / {{ t('mission.live.returnCount') }}</div>
              <div class="value mono">{{ feedback?.pause_count ?? mission?.pause_count ?? 0 }} / {{ feedback?.return_count ?? mission?.return_count ?? 0 }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.replan') }} / {{ t('mission.live.recovery') }}</div>
              <div class="value mono">{{ feedback?.replan_count ?? mission?.replan_count ?? 0 }} / {{ feedback?.recovery_count ?? mission?.recovery_count ?? 0 }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.obstacleStop') }} / {{ t('mission.live.skipped') }}</div>
              <div class="value mono">{{ feedback?.obstacle_stop_count ?? mission?.obstacle_stop_count ?? 0 }} / {{ mission?.skipped_segment_count ?? 0 }}</div>
            </div>
            <div class="mower-stat">
              <div class="label">{{ t('mission.live.blocked') }}</div>
              <div class="value mono">{{ duration(feedback?.blocked_duration ?? mission?.blocked_duration) }}</div>
            </div>
          </div>

          <div class="mower-section-title">{{ t('mission.live.result') }}</div>
          <div v-if="result" class="mower-stat-grid">
            <div class="mower-stat" :class="result.success ? 'ok' : 'bad'">
              <div class="label">{{ t('mission.live.finalState') }}</div>
              <div class="value"><span class="chip" :class="missionTone(result.final_state)">{{ stateText(result.final_state) }}</span></div>
              <div class="sub">{{ result.message }}</div>
            </div>
            <div class="mower-stat"><div class="label">{{ t('mission.live.duration') }}</div><div class="value mono">{{ duration(result.duration_sec) }}</div></div>
            <div class="mower-stat"><div class="label">{{ t('mission.live.distance') }}</div><div class="value mono">{{ num(result.traveled_distance) }} m</div></div>
            <div class="mower-stat"><div class="label">{{ t('mission.live.coverage') }}</div><div class="value mono">{{ pct(result.final_coverage_ratio) }}</div></div>
            <div class="mower-stat"><div class="label">{{ t('mission.live.contact') }}</div><div class="value mono">{{ mission?.obstacle_stop_count ?? 0 }}</div></div>
            <div class="mower-stat"><div class="label">{{ t('mission.live.report') }}</div><div class="sub mono">{{ result.markdown_report_path || '—' }}</div></div>
          </div>
          <div v-else class="mower-empty">{{ t('mission.live.noResult') }}</div>
        </GlassPanel>
      </div>

      <div class="mower-page">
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
          <dl v-if="bridge?.odom && bridge?.ground_truth" class="mower-kv" style="margin-top: 10px">
            <dt>{{ t('mission.map.estimateLabel') }}</dt>
            <dd class="mono">({{ num(bridge.odom.x) }}, {{ num(bridge.odom.y) }}, {{ num(bridge.odom.yaw) }})</dd>
            <dt>{{ t('mission.map.truthLabel') }}</dt>
            <dd class="mono">({{ num(bridge.ground_truth.x) }}, {{ num(bridge.ground_truth.y) }}, {{ num(bridge.ground_truth.yaw) }})</dd>
            <dt>{{ t('mission.map.offsetLabel') }}</dt>
            <dd class="mono">{{ num(Math.hypot(bridge.odom.x - bridge.ground_truth.x, bridge.odom.y - bridge.ground_truth.y), 3) }} m</dd>
          </dl>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
