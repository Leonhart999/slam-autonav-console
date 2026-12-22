<!-- 工作台：参考 fishos desktop_app 的工作台，汇总实车/仿真的状态预览与各模块入口 -->
<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import {
  Aim, ArrowRight, Connection, DataAnalysis, Files, Grid, Guide, MapLocation, Monitor, Odometer,
  Position, SwitchButton, Tools, VideoPlay,
} from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { robotMessages } from '@/robot/messages'
import { useRobotStore } from '@/robot/store'
import { terminalTaskStatuses } from '@/robot/types'

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const router = useRouter()
const store = useRobotStore()
const robot = computed(() => store.state)

onMounted(() => { void store.ensure() })

const online = computed(() => robot.value.connected && robot.value.odom.fresh && robot.value.scan.fresh)
const navigationActive = computed(() => {
  const task = robot.value.navigation.task
  return !!task && !terminalTaskStatuses.includes(task.status)
})

const statusKey = computed<'unavailable' | 'starting' | 'error' | 'online' | 'waiting' | 'disconnected'>(() => {
  if (store.available && !store.available.ok) return 'unavailable'
  if (store.process === 'error' || robot.value.bridge === 'error') return 'error'
  if (store.process === 'starting') return 'starting'
  if (online.value) return 'online'
  if (robot.value.connected) return 'waiting'
  return 'disconnected'
})
const statusTitle = computed(() => t(`workbench.status.${statusKey.value}`))
const statusDesc = computed(() => {
  if (statusKey.value === 'online' || statusKey.value === 'waiting') {
    return robot.value.blockReason || t(`workbench.desc.${statusKey.value}`)
  }
  if (statusKey.value === 'error') return store.error || robot.value.blockReason || t('workbench.desc.error')
  return t(`workbench.desc.${statusKey.value}`)
})

const nextStep = computed<{ page: string; key: string }>(() => {
  if (statusKey.value === 'unavailable' || statusKey.value === 'error') {
    return { page: '/robot/diagnostics', key: 'diagnostics' }
  }
  if (!robot.value.connected) return { page: '/robot/control', key: 'connect' }
  if (navigationActive.value) return { page: '/robot/tasks', key: 'task' }
  if (robot.value.mapping.status === 'running') {
    return { page: '/robot/mapping', key: robot.value.mapping.unsaved ? 'saveMap' : 'continueMap' }
  }
  if (!online.value) return { page: '/robot/control', key: 'device' }
  if (robot.value.navigation.mapPath) {
    return { page: '/robot/tasks', key: robot.value.navigation.confirmed ? 'createTask' : 'confirmLoc' }
  }
  if (robot.value.mapping.lastSaved) return { page: '/robot/regions', key: 'editRegions' }
  return { page: '/robot/mapping', key: 'startMapping' }
})

const summary = computed(() => {
  const r = robot.value
  const comm = !store.available?.ok ? t('workbench.summary.commUnavailable')
    : store.process === 'starting' ? t('workbench.summary.commStarting')
      : r.connected ? t('workbench.summary.commConnected') : t('workbench.summary.commDisconnected')
  const sensor = r.odom.fresh && r.scan.fresh ? t('workbench.summary.sensorOk')
    : r.odom.fresh || r.scan.fresh ? t('workbench.summary.sensorPartial')
      : t('workbench.summary.sensorWaiting')
  const mapValue = r.mapping.status === 'running' ? t('workbench.summary.mapRunning')
    : r.mapping.status === 'error' ? t('rmap.status.error')
      : r.mapping.lastSaved ? t('workbench.summary.mapSaved') : t('workbench.summary.mapIdle')
  const mapDetail = r.mapping.unsaved ? t('rmap.nextUnsaved')
    : (r.mapping.lastSaved?.name ?? t('workbench.summary.mapDetailNone'))
  const task = r.navigation.task
  const navValue = navigationActive.value ? t('workbench.summary.navRunning')
    : task ? t(`tasks.outcome.${task.status}`) : t('workbench.summary.navIdle')
  return [
    {
      key: 'comm', icon: Connection, label: t('workbench.summary.comm'), value: comm,
      detail: t('workbench.summary.commDetail', { domain: r.config?.domainId ?? 0 }),
    },
    {
      key: 'sensor', icon: Odometer, label: t('workbench.summary.sensor'), value: sensor,
      detail: t('workbench.summary.sensorDetail', {
        odom: r.odom.fresh ? `${r.odom.hz.toFixed(1)} Hz` : '—',
        scan: r.scan.fresh ? `${r.scan.hz.toFixed(1)} Hz` : '—',
      }),
    },
    { key: 'map', icon: MapLocation, label: t('workbench.summary.map'), value: mapValue, detail: mapDetail },
    {
      key: 'nav', icon: Guide, label: t('workbench.summary.nav'), value: navValue,
      detail: task?.message || t('workbench.summary.navDetailIdle'),
    },
  ]
})

const simModules = [
  { path: '/mapping', titleKey: 'nav.mapping', icon: MapLocation, descKey: 'workbench.modules.mapping' },
  { path: '/playback', titleKey: 'nav.playback', icon: VideoPlay, descKey: 'workbench.modules.playback' },
  { path: '/maps', titleKey: 'nav.maps', icon: Files, descKey: 'workbench.modules.maps' },
  { path: '/navigation', titleKey: 'nav.navigation', icon: Position, descKey: 'workbench.modules.navigation' },
  { path: '/evaluation', titleKey: 'nav.evaluation', icon: DataAnalysis, descKey: 'workbench.modules.evaluation' },
  { path: '/monitor', titleKey: 'nav.monitor', icon: Monitor, descKey: 'workbench.modules.simMonitor' },
]
const robotModules = [
  { path: '/robot/control', titleKey: 'nav.robotControl', icon: SwitchButton, descKey: 'workbench.modules.control' },
  { path: '/robot/mapping', titleKey: 'nav.robotMapping', icon: Aim, descKey: 'workbench.modules.robotMapping' },
  { path: '/robot/regions', titleKey: 'nav.robotRegions', icon: MapLocation, descKey: 'workbench.modules.regions' },
  { path: '/robot/tasks', titleKey: 'nav.robotTasks', icon: Guide, descKey: 'workbench.modules.tasks' },
  { path: '/robot/monitor', titleKey: 'nav.robotMonitor', icon: Odometer, descKey: 'workbench.modules.monitor' },
  { path: '/robot/diagnostics', titleKey: 'nav.robotDiagnostics', icon: Tools, descKey: 'workbench.modules.diagnostics' },
]
const logs = computed(() => robot.value.logs.slice().reverse())
const go = (path: string) => { void router.push(path) }
</script>

<template>
  <div class="workbench">
    <section class="wb-card glass wb-status">
      <div class="wb-status-main">
        <span class="wb-status-icon" :class="statusKey"><el-icon :size="25"><Grid /></el-icon></span>
        <div class="wb-status-text">
          <h2>{{ statusTitle }}</h2>
          <p>{{ statusDesc }}</p>
        </div>
      </div>
      <div class="wb-next">
        <span class="wb-next-label">{{ t('workbench.nextStep') }}</span>
        <el-button type="primary" @click="go(nextStep.page)">
          {{ t(`workbench.next.${nextStep.key}`) }}
          <el-icon class="el-icon--right"><ArrowRight /></el-icon>
        </el-button>
        <p>{{ t(`workbench.nextDesc.${nextStep.key}`) }}</p>
      </div>
    </section>

    <div class="wb-metrics">
      <section v-for="item in summary" :key="item.key" class="wb-card glass wb-metric">
        <div class="wb-metric-label">
          <el-icon :size="16"><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </div>
        <strong>{{ item.value }}</strong>
        <p>{{ item.detail }}</p>
      </section>
    </div>

    <GlassPanel :title="t('workbench.workspace')">
      <template #extra><span class="wb-sub">{{ t('workbench.workspaceSub') }}</span></template>
      <div class="wb-group-title">{{ t('workbench.robotGroup') }}</div>
      <div class="wb-modules">
        <button v-for="item in robotModules" :key="item.path" type="button" class="wb-module" @click="go(item.path)">
          <span class="wb-module-icon"><el-icon :size="21"><component :is="item.icon" /></el-icon></span>
          <span class="wb-module-text">
            <strong>{{ t(item.titleKey) }}</strong>
            <small>{{ t(item.descKey) }}</small>
          </span>
          <el-icon class="wb-module-arrow" :size="16"><ArrowRight /></el-icon>
        </button>
      </div>
      <div class="wb-group-title">{{ t('workbench.simGroup') }}</div>
      <div class="wb-modules">
        <button v-for="item in simModules" :key="item.path" type="button" class="wb-module" @click="go(item.path)">
          <span class="wb-module-icon"><el-icon :size="21"><component :is="item.icon" /></el-icon></span>
          <span class="wb-module-text">
            <strong>{{ t(item.titleKey) }}</strong>
            <small>{{ t(item.descKey) }}</small>
          </span>
          <el-icon class="wb-module-arrow" :size="16"><ArrowRight /></el-icon>
        </button>
      </div>
    </GlassPanel>

    <GlassPanel :title="t('workbench.logsTitle')">
      <template #extra><span class="wb-sub">{{ t('workbench.logsCount', { n: robot.logs.length }) }}</span></template>
      <p v-if="!logs.length" class="wb-empty">{{ t('workbench.logsEmpty') }}</p>
      <div v-else class="wb-logs mono">
        <p v-for="(entry, index) in logs" :key="`${index}-${entry.time}`">
          <time>{{ entry.time }}</time><span>{{ entry.message }}</span>
        </p>
      </div>
    </GlassPanel>
  </div>
</template>

<style scoped>
.workbench { display: flex; flex-direction: column; gap: 14px; }
.wb-card { border-radius: var(--radius); }
.wb-status {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px;
  padding: 18px 22px; border-radius: var(--radius);
}
.wb-status-main { display: flex; align-items: center; gap: 14px; min-width: 260px; flex: 1; }
.wb-status-icon {
  width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center; flex: none;
  color: var(--ink-2); background: rgba(var(--tint-rgb), 0.08);
}
.wb-status-icon.online { color: var(--ok); background: color-mix(in srgb, var(--ok) 14%, transparent); }
.wb-status-icon.error, .wb-status-icon.unavailable { color: var(--bad); background: color-mix(in srgb, var(--bad) 12%, transparent); }
.wb-status-icon.starting { color: var(--accent); background: rgba(var(--accent-rgb), 0.12); }
.wb-status-text h2 { margin: 0 0 4px; font-size: 18px; font-weight: 700; color: var(--ink); }
.wb-status-text p { margin: 0; font-size: 13px; color: var(--ink-2); }
.wb-next { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; text-align: right; }
.wb-next-label { font-size: 12px; color: var(--ink-3); }
.wb-next p { margin: 0; font-size: 12px; color: var(--ink-3); max-width: 320px; }
.wb-metrics { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
@media (max-width: 1080px) { .wb-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.wb-metric { padding: 14px 18px; display: flex; flex-direction: column; gap: 5px; min-width: 0; }
.wb-metric-label { display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--ink-3); font-weight: 600; }
.wb-metric strong { font-size: 17px; font-weight: 700; color: var(--ink); }
.wb-metric p { margin: 0; font-size: 12px; color: var(--ink-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.wb-sub { font-size: 12px; color: var(--ink-3); }
.wb-group-title { margin: 4px 0 8px; font-size: 12px; font-weight: 600; letter-spacing: 0.04em; color: var(--ink-3); }
.wb-group-title:not(:first-child) { margin-top: 14px; }
.wb-modules { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 900px) { .wb-modules { grid-template-columns: 1fr; } }
.wb-module {
  display: flex; align-items: center; gap: 12px; padding: 13px 14px; min-width: 0;
  border: 1px solid var(--hairline); border-radius: 12px; background: rgba(var(--paper-rgb), 0.55);
  color: var(--ink); font: inherit; text-align: left; cursor: pointer;
  transition: border-color 0.15s, background 0.15s, transform 0.15s;
}
.wb-module:hover { border-color: var(--accent); background: rgba(var(--accent-rgb), 0.06); }
.wb-module:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.wb-module-icon {
  width: 38px; height: 38px; border-radius: 10px; display: grid; place-items: center; flex: none;
  color: var(--accent); background: rgba(var(--accent-rgb), 0.1);
}
.wb-module-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.wb-module-text strong { font-size: 14px; font-weight: 600; }
.wb-module-text small { font-size: 12px; color: var(--ink-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.wb-module-arrow { color: var(--ink-3); flex: none; }
.wb-module:hover .wb-module-arrow { color: var(--accent); }
.wb-empty { margin: 2px 0; font-size: 13px; color: var(--ink-3); }
.wb-logs { display: flex; flex-direction: column; gap: 4px; max-height: 200px; overflow: auto; font-size: 12px; color: var(--ink-2); }
.wb-logs p { display: flex; gap: 10px; margin: 0; }
.wb-logs time { color: var(--ink-3); flex: none; }
.wb-logs span { word-break: break-all; }
</style>
