<!-- 位姿输入（x / y 米，yaw 度），停车点与导航目标共用 -->
<script setup lang="ts">
import type { ParkingPose } from './types'

const pose = defineModel<ParkingPose>({ required: true })

function update(key: 'x' | 'y' | 'yaw', value: string | number) {
  const numeric = typeof value === 'number' ? value : Number(value)
  if (!Number.isFinite(numeric)) return
  pose.value = { ...pose.value, [key]: key === 'yaw' ? (numeric * Math.PI) / 180 : numeric }
}
const deg = (rad: number) => Number(((rad * 180) / Math.PI).toFixed(2))
</script>

<template>
  <div class="pose-inputs">
    <label>
      <span>X (m)</span>
      <el-input-number :model-value="Number(pose.x.toFixed(4))" :step="0.01" :controls="false"
                       @update:model-value="update('x', $event as number)" />
    </label>
    <label>
      <span>Y (m)</span>
      <el-input-number :model-value="Number(pose.y.toFixed(4))" :step="0.01" :controls="false"
                       @update:model-value="update('y', $event as number)" />
    </label>
    <label>
      <span>YAW (°)</span>
      <el-input-number :model-value="deg(pose.yaw)" :step="1" :controls="false"
                       @update:model-value="update('yaw', $event as number)" />
    </label>
  </div>
</template>

<style scoped>
.pose-inputs { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
label { display: flex; flex-direction: column; gap: 4px; font-size: 11px; color: var(--ink-3); }
label :deep(.el-input-number) { width: 100%; }
</style>
