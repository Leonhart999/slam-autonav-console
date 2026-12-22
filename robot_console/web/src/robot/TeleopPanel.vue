<!-- 手动遥控面板（设备页与建图页共用）：按住方向移动，松开停车；空格 / Esc 锁定。
     排版对齐 fishos 原界面「按住移动 · 松开停车」：方向键盘 | 启用遥控 | 速度调节 | 速度与实时反馈 四栏。 -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ArrowDown, ArrowUp, CircleClose, RefreshLeft, RefreshRight } from '@element-plus/icons-vue'
import { robotMessages } from './messages'
import { fishosError } from './api'
import { useRobotStore } from './store'
import { useTeleop, type Direction } from './useTeleop'

const props = withDefaults(defineProps<{ mapping?: boolean }>(), { mapping: false })
const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const error = ref('')
const busy = ref(false)
const teleop = useTeleop(robot, (text) => (error.value = text))

const canEnable = computed(() =>
  robot.value.bridge === 'ready' && robot.value.canArm && !robot.value.armed && !busy.value &&
  (!props.mapping || robot.value.mapping.status === 'running'))

const feedback = computed(() => {
  const pose = robot.value.pose
  return {
    linear: pose ? `${pose.linear.toFixed(3)} m/s` : '—',
    angular: pose ? `${pose.angular.toFixed(3)} rad/s` : '—',
    odomXY: pose ? `${pose.x.toFixed(2)} / ${pose.y.toFixed(2)} m` : '—',
    odomYaw: pose ? `${((pose.yaw * 180) / Math.PI).toFixed(1)}°` : '—',
  }
})

async function enable() {
  busy.value = true
  error.value = ''
  try {
    await teleop.arm()
  } catch (e) {
    error.value = fishosError(e) ?? (e instanceof Error ? e.message : String(e))
  } finally {
    busy.value = false
  }
}

function press(direction: Direction, event: PointerEvent) {
  if (event.button !== 0 || !event.isPrimary) return
  event.preventDefault()
  ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
  teleop.hold(direction, 'pointer')
}

defineExpose({ stop: () => teleop.stop() })
</script>

<template>
  <div class="teleop" :class="{ compact: props.mapping }">
    <div class="teleop-grid">
      <div class="pad-col">
        <div class="direction-pad">
          <button type="button" class="dir up" :disabled="!robot.armed || !robot.canArm"
                  :class="{ active: teleop.active.value === 'forward' }" :aria-label="t('teleop.forward')"
                  :title="t('teleop.holdHint')" @pointerdown="press('forward', $event)"
                  @pointerup="teleop.release('pointer')" @pointercancel="teleop.release('pointer')"
                  @lostpointercapture="teleop.release('pointer')" @contextmenu.prevent>
            <el-icon :size="18"><ArrowUp /></el-icon><span>{{ t('teleop.forward') }}</span>
          </button>
          <button type="button" class="dir left" :disabled="!robot.armed || !robot.canArm"
                  :class="{ active: teleop.active.value === 'left' }" :aria-label="t('teleop.left')"
                  :title="t('teleop.holdHint')" @pointerdown="press('left', $event)"
                  @pointerup="teleop.release('pointer')" @pointercancel="teleop.release('pointer')"
                  @lostpointercapture="teleop.release('pointer')" @contextmenu.prevent>
            <el-icon :size="18"><RefreshLeft /></el-icon><span>{{ t('teleop.left') }}</span>
          </button>
          <button type="button" class="dir stop" :aria-label="t('teleop.stop')" :title="t('teleop.stop')"
                  @click="teleop.stop()">
            <el-icon :size="20"><CircleClose /></el-icon><span>{{ t('teleop.stop') }}</span>
          </button>
          <button type="button" class="dir right" :disabled="!robot.armed || !robot.canArm"
                  :class="{ active: teleop.active.value === 'right' }" :aria-label="t('teleop.right')"
                  :title="t('teleop.holdHint')" @pointerdown="press('right', $event)"
                  @pointerup="teleop.release('pointer')" @pointercancel="teleop.release('pointer')"
                  @lostpointercapture="teleop.release('pointer')" @contextmenu.prevent>
            <el-icon :size="18"><RefreshRight /></el-icon><span>{{ t('teleop.right') }}</span>
          </button>
          <button type="button" class="dir down" :disabled="!robot.armed || !robot.canArm"
                  :class="{ active: teleop.active.value === 'backward' }" :aria-label="t('teleop.backward')"
                  :title="t('teleop.holdHint')" @pointerdown="press('backward', $event)"
                  @pointerup="teleop.release('pointer')" @pointercancel="teleop.release('pointer')"
                  @lostpointercapture="teleop.release('pointer')" @contextmenu.prevent>
            <el-icon :size="18"><ArrowDown /></el-icon><span>{{ t('teleop.backward') }}</span>
          </button>
        </div>
      </div>

      <div class="arm-col">
        <el-button type="primary" class="arm-btn" :loading="busy" :disabled="!canEnable" @click="enable">
          {{ robot.armed ? t('teleop.armedButton') : props.mapping ? t('teleop.enableMapping') : t('teleop.enable') }}
        </el-button>
        <el-checkbox :model-value="teleop.keyboard.value" @change="teleop.setKeyboard(!!$event)">
          {{ t('teleop.keyboard') }}
        </el-checkbox>
        <p class="hint">{{ props.mapping ? t('teleop.mappingHint') : t('teleop.lockHint') }}</p>
      </div>

      <div class="speed-col">
        <h3>{{ t('teleop.speedTitle') }}</h3>
        <div class="speed-row">
          <span>{{ t('teleop.linear') }}</span>
          <b class="mono">{{ teleop.linear.value.toFixed(2) }} m/s</b>
        </div>
        <el-slider v-model="teleop.linear.value" :min="0.02" :max="robot.limits.linear" :step="0.01"
                   :show-tooltip="false" :disabled="teleop.active.value !== null" />
        <div class="speed-row">
          <span>{{ t('teleop.angular') }}</span>
          <b class="mono">{{ teleop.angular.value.toFixed(2) }} rad/s</b>
        </div>
        <el-slider v-model="teleop.angular.value" :min="0.1" :max="robot.limits.angular" :step="0.05"
                   :show-tooltip="false" :disabled="teleop.active.value !== null" />
      </div>

      <div class="feedback-col">
        <dl class="feedback-grid">
          <div><dt>{{ t('teleop.fb.linear') }}</dt><dd class="mono">{{ feedback.linear }}</dd></div>
          <div><dt>{{ t('teleop.fb.angular') }}</dt><dd class="mono">{{ feedback.angular }}</dd></div>
          <div><dt>{{ t('teleop.fb.odomXY') }}</dt><dd class="mono">{{ feedback.odomXY }}</dd></div>
          <div><dt>{{ t('teleop.fb.odomYaw') }}</dt><dd class="mono">{{ feedback.odomYaw }}</dd></div>
        </dl>
        <p class="note">{{ t('teleop.feedbackNote') }}</p>
        <p v-if="!robot.armed && robot.stopReason" class="stop-reason">{{ robot.stopReason }}</p>
      </div>
    </div>
    <el-alert v-if="error || robot.blockReason" :title="error || robot.blockReason" type="warning"
              :closable="false" show-icon class="teleop-alert" />
  </div>
</template>

<style scoped>
.teleop { display: flex; flex-direction: column; gap: 10px; }
.teleop-grid {
  display: grid; gap: 16px; align-items: start;
  grid-template-columns: minmax(168px, 0.85fr) minmax(186px, 1fr) minmax(186px, 1fr) minmax(190px, 1.1fr);
}
@media (max-width: 1120px) {
  .teleop-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .speed-col, .feedback-col { border-left: none !important; padding-left: 0 !important; }
}
@media (max-width: 680px) { .teleop-grid { grid-template-columns: 1fr; } }
.arm-col, .speed-col, .feedback-col { border-left: 1px solid var(--hairline); padding-left: 16px; min-width: 0; }
/* 建图页右侧窄栏：沿用原建图遥控的纵向紧凑布局 */
.teleop.compact .teleop-grid { grid-template-columns: minmax(0, 1fr); gap: 12px; }
.teleop.compact .arm-col, .teleop.compact .speed-col, .teleop.compact .feedback-col {
  border-left: none; padding-left: 0;
}
.teleop.compact .feedback-col { display: none; }
.teleop.compact .direction-pad { max-width: 232px; }
.teleop.compact .arm-col { order: 2; }
.teleop.compact .speed-col { order: 3; }
.teleop.compact .pad-col { order: 1; }

.direction-pad {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px;
  max-width: 210px; margin: 0 auto;
}
.dir {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px;
  height: 46px; padding: 0; border-radius: 10px; border: 1px solid var(--hairline);
  background: rgba(var(--paper-rgb), 0.6); color: var(--ink-2); font: inherit; font-size: 11px;
  cursor: pointer; touch-action: none; user-select: none; transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.dir:hover:not(:disabled) { border-color: var(--accent); color: var(--ink); }
.dir:disabled { opacity: 0.35; cursor: not-allowed; }
.dir.active { background: var(--accent); border-color: var(--accent); color: #fff; }
.dir.stop { background: color-mix(in srgb, var(--bad) 10%, var(--paper)); color: var(--bad); border-color: color-mix(in srgb, var(--bad) 30%, transparent); }
.dir.stop:hover { border-color: var(--bad); color: var(--bad); }
.dir.up { grid-column: 2; grid-row: 1; }
.dir.left { grid-column: 1; grid-row: 2; }
.dir.stop { grid-column: 2; grid-row: 2; }
.dir.right { grid-column: 3; grid-row: 2; }
.dir.down { grid-column: 2; grid-row: 3; }

.arm-btn { width: 100%; height: 42px; font-size: 13.5px; }
.arm-col :deep(.el-checkbox) { height: auto; align-items: flex-start; margin-top: 12px; white-space: normal; }
.arm-col :deep(.el-checkbox__label) { white-space: normal; line-height: 1.5; font-size: 12px; }
.hint { margin: 8px 0 0; font-size: 11.5px; line-height: 1.65; color: var(--ink-3); }

.speed-col h3 { margin: 0 0 8px; font-size: 13px; font-weight: 600; color: var(--ink); }
.speed-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 12px; color: var(--ink-2); }
.speed-row b { font-weight: 500; color: var(--ink-2); font-size: 12px; }
.speed-col :deep(.el-slider) { margin: 2px 0 4px; }
.speed-col :deep(.el-slider__runway) { height: 4px; }
.speed-col :deep(.el-slider__bar) { height: 4px; }
.speed-col :deep(.el-slider__button) { width: 12px; height: 12px; }

.feedback-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 14px; margin: 0; }
.feedback-grid dt { font-size: 11px; color: var(--ink-3); }
.feedback-grid dd { margin: 3px 0 0; font-size: 13px; color: var(--ink); }
.note { margin: 10px 0 0; font-size: 11.5px; line-height: 1.6; color: var(--ink-3); }
.stop-reason { margin: 5px 0 0; font-size: 11.5px; color: var(--ink-3); }
.teleop-alert { margin-top: 2px; }
</style>
