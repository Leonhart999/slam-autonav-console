<!-- 实车设备与遥控（移植自 desktop_app DeviceControl.tsx）：
     设备连接 → 实时状态 → 环境观察（前视摄像头 + 实时雷达，等高对齐）→ 手动遥控（原界面四栏排版）→ 运行日志。 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import { useRobotStore } from '@/robot/store'
import CameraPreview from '@/robot/CameraPreview.vue'
import LidarPreview from '@/robot/LidarPreview.vue'
import TeleopPanel from '@/robot/TeleopPanel.vue'

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const config = computed(() => robot.value.config)
const busy = ref('')
const error = ref('')
const detailsOpen = ref(true)
const observationView = ref<'split' | 'camera' | 'lidar'>('split')
const observationExpanded = ref(false)
const teleopRef = ref<InstanceType<typeof TeleopPanel> | null>(null)

const errText = (e: unknown) => fishosError(e) ?? errorText(e)
const fresh = computed(() => robot.value.bridge === 'ready' && robot.value.connected &&
  robot.value.odom.fresh && robot.value.scan.fresh)
const processText = computed(() => ({
  stopped: t('control.bridgeStatusStopped'), starting: t('control.bridgeStatusStarting'),
  ready: t('control.bridgeStatusReady'), error: t('control.bridgeStatusError'),
})[store.process])
const serviceLabel = (value: string) => t(`control.service.${value}`)
const batteryText = computed(() => {
  const b = robot.value.battery
  if (!b || b.status === 'waiting') return t('control.battery.waiting')
  if (b.status === 'absent') return t('control.battery.absent')
  if (b.status === 'ambiguous') return t('control.battery.ambiguous')
  if (b.status === 'invalid') return t('control.battery.invalid')
  const voltage = b.voltage != null ? `${b.voltage.toFixed(2)} V` : '—'
  const percent = b.percentage != null ? `${Math.round(b.percentage)}%` : ''
  return `${percent} ${voltage}`.trim() + (b.status === 'stale' ? ` (${t('control.stale')})` : '')
})

async function run(key: string, operation: () => Promise<unknown>) {
  busy.value = key
  error.value = ''
  try {
    await operation()
  } catch (e) {
    error.value = errText(e)
  } finally {
    busy.value = ''
  }
}

function toggleExpand() {
  // 与桌面端一致：放大/还原观察区时先停止并锁定遥控
  teleopRef.value?.stop()
  observationExpanded.value = !observationExpanded.value
}

const startService = () => run('start', () => store.startBridge())
const stopService = () => run('stop', () => store.stopBridge())
const discover = () => run('discover', () => robotApi.discover())
const connect = () => run('connect', () => robotApi.connect())
const disconnect = () => run('disconnect', () => robotApi.disconnect())

onMounted(() => { void store.ensure() })
</script>

<template>
  <div class="robot-page control-page" :class="{ 'observe-expanded': observationExpanded }">
    <el-alert v-if="store.available && !store.available.ok" type="warning" :closable="false" show-icon
              :title="t('control.notConfiguredTitle')" class="gap">
      <p class="muted">{{ t('control.notConfiguredHint', { root: store.available.root }) }}</p>
      <ul class="missing"><li v-for="item in store.available.missing" :key="item">{{ item }}</li></ul>
      <p class="muted mono">{{ t('control.configPath') }}</p>
    </el-alert>
    <el-alert v-if="error || store.error" type="error" :closable="false" show-icon :title="error || store.error" class="gap" />

    <div class="top-grid">
      <GlassPanel :title="t('control.connectTitle')">
        <template #extra>
          <el-tag size="small" :type="robot.connected ? 'success' : 'info'">{{ processText }}</el-tag>
          <el-tag size="small" :type="robot.connected ? 'success' : 'info'">
            {{ robot.connected ? t('control.connected') : t('control.disconnected') }}
          </el-tag>
        </template>
        <p class="desc">
          {{ fresh ? t('control.connectDescFresh') : robot.connected ? t('control.connectDescWaiting')
            : t('control.connectDescIdle') }}
        </p>
        <div class="actions">
          <el-button v-if="store.process !== 'starting' && robot.bridge !== 'ready'"
                     :loading="busy === 'start'" :disabled="!!busy || !store.available?.ok" @click="startService">
            {{ t('control.startService') }}
          </el-button>
          <el-button v-if="store.process === 'ready' || robot.connected" :loading="busy === 'stop'"
                     :disabled="!!busy" @click="stopService">{{ t('control.stopService') }}</el-button>
          <el-button :loading="busy === 'discover'" :disabled="!!busy || robot.bridge !== 'ready' || !!config?.discovering"
                     @click="discover">
            {{ config?.discovering ? t('control.discovering') : t('control.discover') }}
          </el-button>
          <el-button type="primary" :loading="busy === 'connect'"
                     :disabled="!!busy || robot.bridge !== 'ready' || robot.connected" @click="connect">
            {{ busy === 'connect' ? t('control.connecting') : t('control.connect') }}
          </el-button>
          <el-button :loading="busy === 'disconnect'" :disabled="!!busy || !robot.connected" @click="disconnect">
            {{ t('control.disconnect') }}
          </el-button>
        </div>
        <p v-if="config?.discoveryMessage" class="muted">{{ config.discoveryMessage }}</p>
        <p v-if="config?.robotDiscoveryMessage" class="muted">{{ config.robotDiscoveryMessage }}</p>
        <el-alert v-if="robot.connected && !robot.odom.fresh" type="warning" :closable="false" show-icon
                  :title="t('control.odomMissingHint')" class="gap" />
        <el-button text type="primary" @click="detailsOpen = !detailsOpen">
          {{ detailsOpen ? '▾' : '▸' }} {{ t('control.details') }}
        </el-button>
        <dl v-if="detailsOpen" class="details">
          <div><dt>{{ t('control.robotIp') }} · {{ t(`control.source.${config?.robotIpSource ?? 'unknown'}`) }}</dt><dd>{{ config?.robotIp || t('control.notFound') }}</dd></div>
          <div><dt>{{ t('control.localIp') }}</dt><dd>{{ config?.localIp || '—' }}</dd></div>
          <div><dt>{{ t('control.lidarIp') }} · {{ t(`control.source.${config?.lidarIpSource ?? 'unknown'}`) }}</dt><dd>{{ config?.lidarIp || t('control.notFound') }}</dd></div>
          <div><dt>{{ t('control.cameraIp') }} · {{ t(`control.source.${config?.cameraIpSource ?? 'unknown'}`) }}</dt><dd>{{ config ? (config.cameraIp || (config.discovering ? t('control.cameraDiscovering') : t('control.notFound'))) : '—' }}</dd></div>
          <div><dt>{{ t('control.agentPort') }}</dt><dd>{{ config ? `${config.agentPort} / UDP` : '—' }}</dd></div>
          <div><dt>{{ t('control.domain') }}</dt><dd>{{ config?.domainId ?? '—' }}</dd></div>
        </dl>
        <div v-if="detailsOpen && config" class="services">
          <span>{{ t('control.serviceAgent') }}：{{ serviceLabel(robot.services.agent) }}</span>
          <span>{{ t('control.serviceLidar') }}：{{ serviceLabel(robot.services.lidar) }}</span>
          <span class="mono">{{ config.workspace }}/bin/config.sh</span>
        </div>
      </GlassPanel>

      <GlassPanel :title="t('control.telemetry')">
        <div class="stats">
          <div class="stat"><span>{{ t('control.odom') }}</span>
            <b :class="robot.odom.fresh ? 'ok' : 'bad'">{{ robot.odom.fresh ? t('control.fresh') : t('control.stale') }}</b>
            <small>{{ robot.odom.hz.toFixed(1) }} Hz · {{ robot.odom.ageMs != null ? `${(robot.odom.ageMs / 1000).toFixed(1)} s` : '—' }}</small></div>
          <div class="stat"><span>{{ t('control.scan') }}</span>
            <b :class="robot.scan.fresh ? 'ok' : 'bad'">{{ robot.scan.fresh ? t('control.fresh') : t('control.stale') }}</b>
            <small>{{ robot.scan.hz.toFixed(1) }} Hz · {{ robot.scan.ageMs != null ? `${(robot.scan.ageMs / 1000).toFixed(1)} s` : '—' }}</small></div>
          <div class="stat"><span>{{ t('control.nearest') }}</span>
            <b>{{ robot.scan.fresh && robot.nearest != null ? `${robot.nearest.toFixed(2)} m` : '—' }}</b>
            <small>{{ t('control.clearance', { d: robot.limits.clearance.toFixed(2) }) }}</small></div>
          <div class="stat"><span>{{ t('control.battery.label') }}</span><b>{{ batteryText }}</b>
            <small v-if="robot.battery?.low" class="bad">{{ t('control.batteryLow') }}</small></div>
          <div class="stat"><span>{{ t('control.pose') }}</span>
            <b class="mono">{{ robot.pose ? `x ${robot.pose.x.toFixed(2)}  y ${robot.pose.y.toFixed(2)}  ${(robot.pose.yaw * 180 / Math.PI).toFixed(0)}°` : '—' }}</b>
            <small>{{ t('control.speed') }} {{ robot.pose ? `${robot.pose.linear.toFixed(2)} m/s · ${robot.pose.angular.toFixed(2)} rad/s` : '—' }}</small></div>
          <div class="stat"><span>{{ t('control.command') }}</span>
            <b>{{ robot.armed ? t('control.armed') : t('control.disarmed') }}</b>
            <small class="mono">v {{ robot.command.linear.toFixed(2) }} · w {{ robot.command.angular.toFixed(2) }}</small></div>
        </div>
        <el-alert v-if="robot.blockReason || robot.stopReason" type="info" :closable="false"
                  :title="robot.blockReason || robot.stopReason" class="gap" />
      </GlassPanel>
    </div>

    <GlassPanel :title="t('control.observeTitle')" class="observe-panel">
      <template #extra>
        <el-radio-group v-model="observationView" size="small">
          <el-radio-button value="split">{{ t('control.viewSplit') }}</el-radio-button>
          <el-radio-button value="camera">{{ t('control.viewCamera') }}</el-radio-button>
          <el-radio-button value="lidar">{{ t('control.viewLidar') }}</el-radio-button>
        </el-radio-group>
        <button type="button" class="obs-expand-btn"
                :title="observationExpanded ? t('camera.collapse') : t('camera.expand')"
                :aria-label="observationExpanded ? t('camera.collapse') : t('camera.expand')"
                :aria-pressed="observationExpanded" @click="toggleExpand">
          <svg v-if="observationExpanded" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor"
               stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M8 3v3a2 2 0 0 1-2 2H3" /><path d="M21 8h-3a2 2 0 0 1-2-2V3" />
            <path d="M3 16h3a2 2 0 0 1 2 2v3" /><path d="M16 21v-3a2 2 0 0 1 2-2h3" />
          </svg>
          <svg v-else viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor"
               stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M8 3H5a2 2 0 0 0-2 2v3" /><path d="M21 8V5a2 2 0 0 0-2-2h-3" />
            <path d="M3 16v3a2 2 0 0 0 2 2h3" /><path d="M16 21h3a2 2 0 0 0 2-2v-3" />
          </svg>
        </button>
      </template>
      <div class="observe-grid" :class="observationView">
        <div v-show="observationView !== 'lidar'" class="observe-card">
          <CameraPreview :expanded="observationExpanded" @toggle-expand="toggleExpand" />
        </div>
        <div v-show="observationView !== 'camera'" class="observe-card">
          <LidarPreview :robot="robot" />
        </div>
      </div>
    </GlassPanel>

    <GlassPanel :title="t('teleop.title')" class="teleop-panel">
      <template #extra>
        <span class="teleop-status" :class="{ on: robot.armed }">
          {{ robot.armed ? t('teleop.statusArmed') : t('teleop.statusLocked') }}
        </span>
      </template>
      <TeleopPanel ref="teleopRef" />
    </GlassPanel>

    <GlassPanel :title="t('control.logsTitle')" class="logs-panel">
      <div v-if="!robot.logs.length" class="muted">{{ t('control.noLogs') }}</div>
      <div v-else class="logs mono">
        <p v-for="(entry, index) in robot.logs" :key="`${index}-${entry.time}`">{{ entry.time }} {{ entry.message }}</p>
      </div>
      <div v-if="store.stderr.length" class="logs mono stderr">
        <p v-for="(line, index) in store.stderr.slice(-10)" :key="`e-${index}`">{{ line }}</p>
      </div>
    </GlassPanel>
  </div>
</template>

<style scoped>
.control-page { --observe-screen-height: 320px; display: flex; flex-direction: column; gap: 14px; }
.control-page.observe-expanded { --observe-screen-height: clamp(380px, 60vh, 700px); }
.control-page.observe-expanded .top-grid,
.control-page.observe-expanded .teleop-panel,
.control-page.observe-expanded .logs-panel { display: none; }
.top-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; align-items: stretch; }
.top-grid :deep(.panel) { height: 100%; }
@media (max-width: 1050px) { .top-grid { grid-template-columns: 1fr; } }
.observe-grid { display: grid; gap: 14px; align-items: stretch; }
.observe-grid.split { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.observe-grid.camera, .observe-grid.lidar { grid-template-columns: minmax(0, 1fr); }
@media (max-width: 1000px) { .observe-grid.split { grid-template-columns: 1fr; } }
.observe-card {
  min-width: 0; display: flex; align-items: stretch; padding: 12px 14px; border-radius: 12px;
  background: rgba(var(--tint-rgb), 0.035); border: 1px solid var(--hairline);
}
.observe-card > * { flex: 1; min-width: 0; }
.obs-expand-btn {
  width: 28px; height: 28px; margin-left: 4px; padding: 0; border-radius: 8px; border: 1px solid var(--hairline);
  background: rgba(var(--paper-rgb), 0.65); color: var(--ink-2); display: grid; place-items: center; cursor: pointer;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.obs-expand-btn:hover, .obs-expand-btn[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); background: rgba(var(--accent-rgb), 0.08); }
.teleop-status {
  padding: 3px 10px; border-radius: 999px; font-size: 12px; color: var(--ink-3);
  background: rgba(var(--tint-rgb), 0.08); white-space: nowrap;
}
.teleop-status.on { color: var(--ok); background: color-mix(in srgb, var(--ok) 12%, transparent); }
.gap { margin-top: 10px; }
.desc { margin: 0 0 12px; font-size: 13px; color: var(--ink-2); }
.actions { display: flex; flex-wrap: wrap; gap: 8px; }
.actions :deep(.el-button + .el-button) { margin-left: 0; }
.muted { font-size: 12px; color: var(--ink-3); }
.missing { margin: 6px 0; padding-left: 18px; font-size: 12px; }
.details { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px 16px; margin: 12px 0; }
.details div { min-width: 0; }
.details dt { font-size: 11px; color: var(--ink-3); }
.details dd { margin: 3px 0 0; font-size: 13px; font-weight: 600; word-break: break-all; }
.services { display: flex; flex-wrap: wrap; gap: 4px 16px; padding-top: 10px; border-top: 1px solid var(--hairline); font-size: 12px; color: var(--ink-3); }
.stats { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
.stat { display: flex; flex-direction: column; gap: 3px; padding: 10px 12px; border-radius: 12px; background: rgba(var(--tint-rgb), 0.04); min-width: 0; }
.stat span { font-size: 11px; color: var(--ink-3); }
.stat b { font-size: 13px; word-break: break-all; }
.stat small { font-size: 11px; color: var(--ink-3); }
.stat b.ok { color: var(--ok); }
.stat b.bad, small.bad { color: var(--bad); }
.logs { max-height: 220px; overflow: auto; font-size: 11.5px; line-height: 1.7; color: var(--ink-2); }
.logs p { margin: 0; word-break: break-all; }
.stderr { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--hairline); color: var(--ink-3); }
</style>
