<!-- 实车 SLAM 建图（移植自 desktop_app MappingPage.tsx + MappingTeleop.tsx）：
     开始/结束建图、实时地图与位姿、建图遥控、保存地图快照到 fishos 地图目录。 -->
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import GlassPanel from '@/components/GlassPanel.vue'
import { api } from '@/api'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import RobotMapCanvas from '@/robot/RobotMapCanvas.vue'
import TeleopPanel from '@/robot/TeleopPanel.vue'
import { useRobotStore } from '@/robot/store'

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const mapping = computed(() => robot.value.mapping)
const map = computed(() => store.map)
const busy = ref('')
const error = ref('')
const discardOpen = ref(false)
const notice = ref('')
const name = ref(defaultName())

function defaultName() {
  const now = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `场地地图-${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`
}

const errText = (e: unknown) => fishosError(e) ?? errorText(e)
const active = computed(() => ['starting', 'running', 'stopping'].includes(mapping.value.status))
const canSave = computed(() => robot.value.bridge === 'ready' && mapping.value.hasMap &&
  !['starting', 'stopping'].includes(mapping.value.status) && (!active.value || mapping.value.mapFresh))
const mapPose = computed(() => (mapping.value.mapFresh ? mapping.value.pose : null))
const tagType = computed(() => mapping.value.status === 'running' ? 'success'
  : mapping.value.status === 'error' ? 'danger'
    : ['starting', 'stopping'].includes(mapping.value.status) ? 'warning' : 'info')

async function run(key: string, operation: () => Promise<unknown>) {
  busy.value = key
  error.value = ''
  notice.value = ''
  try {
    await operation()
  } catch (e) {
    error.value = errText(e)
  } finally {
    busy.value = ''
  }
}

function start(discard = false) {
  discardOpen.value = false
  void run('start', () => robotApi.startMapping(discard))
}
const stop = () => run('stop', () => robotApi.stopMapping())
async function save() {
  await run('save', async () => {
    const result = await robotApi.saveMap(name.value.trim())
    notice.value = t('rmap.savedNotice', { name: result.saved.name })
  })
}
const openFolder = () => run('folder', () => api.openFolder(mapping.value.mapsDirectory))

onMounted(() => { void store.ensure() })
</script>

<template>
  <div class="robot-page mapping-page">
    <GlassPanel :title="t('rmap.session')">
      <template #extra>
        <el-tag :type="tagType">{{ t(`rmap.status.${mapping.status}`) }}</el-tag>
        <el-button type="primary" :loading="busy === 'start'" :disabled="!!busy || active || !!mapping.startBlockReason || robot.bridge !== 'ready'"
                   @click="mapping.unsaved ? (discardOpen = true) : start()">
          {{ mapping.hasMap ? t('rmap.newMap') : t('rmap.start') }}
        </el-button>
        <el-button :loading="busy === 'stop'" :disabled="!!busy || (!active && mapping.status !== 'error') || mapping.status === 'stopping'"
                   @click="stop">{{ t('rmap.stop') }}</el-button>
      </template>
      <p class="desc">
        {{ active ? t('rmap.nextActive') : mapping.unsaved ? t('rmap.nextUnsaved')
          : mapping.hasMap ? t('rmap.nextSaved') : t('rmap.nextStart') }}
      </p>
      <el-alert v-if="discardOpen" type="warning" :closable="false" show-icon :title="t('rmap.discardTitle')" class="gap">
        <p>{{ t('rmap.discardBody') }}</p>
        <div class="actions">
          <el-button size="small" @click="discardOpen = false">{{ t('rmap.backToSave') }}</el-button>
          <el-button size="small" type="danger" @click="start(true)">{{ t('rmap.discardConfirm') }}</el-button>
        </div>
      </el-alert>
      <el-alert v-if="error || mapping.error || (!active && mapping.startBlockReason)" type="warning"
                :closable="false" show-icon class="gap"
                :title="error || mapping.error || mapping.startBlockReason" />
    </GlassPanel>

    <div class="map-layout">
      <GlassPanel :title="t('rmap.liveMap')">
        <template #extra>
          <span class="muted">{{ mapping.unsaved ? t('rmap.unsaved') : mapping.hasMap ? t('rmap.saved') : t('rmap.waitingMap') }}</span>
        </template>
        <div class="canvas-wrap">
          <RobotMapCanvas v-if="map" :frame="map" :pose="mapPose" :label="t('rmap.liveMap')" />
          <div v-else class="empty">
            <h3>{{ mapping.status === 'starting' ? t('rmap.waitingFirst') : t('rmap.emptyTitle') }}</h3>
            <p>{{ mapping.status === 'starting' ? t('rmap.startingHint') : t('rmap.startHint') }}</p>
          </div>
        </div>
        <div class="legend">
          <span>{{ t('rmap.legend') }}</span>
          <span>{{ t('rmap.legendRobot') }}</span>
          <span v-if="map">{{ t('rmap.mapSize', { w: map.width, h: map.height, res: map.resolution.toFixed(3) }) }}</span>
        </div>
        <p class="muted small">
          {{ !mapping.mapFresh && map ? t('rmap.snapshotHint') : map && !mapping.pose ? t('rmap.tfHint') : t('rmap.viewHint') }}
        </p>
      </GlassPanel>

      <GlassPanel :title="t('rmap.teleopTitle')">
        <TeleopPanel mapping />
      </GlassPanel>
    </div>

    <GlassPanel :title="t('rmap.saveTitle')">
      <div class="save-row">
        <label class="name-field">
          <span>{{ t('rmap.mapName') }}</span>
          <el-input v-model="name" maxlength="64" :placeholder="t('rmap.mapNamePlaceholder')" />
        </label>
        <el-button type="primary" :loading="busy === 'save'"
                   :disabled="!!busy || mapping.saving || !canSave || !name.trim()" @click="save">
          {{ mapping.saving ? t('rmap.saving') : t('rmap.save') }}
        </el-button>
        <el-button :loading="busy === 'folder'" :disabled="!!busy || !mapping.mapsDirectory" @click="openFolder">
          {{ t('rmap.openFolder') }}
        </el-button>
      </div>
      <p class="muted small">{{ t('rmap.saveHelp', { dir: mapping.mapsDirectory || '—', name: name.trim() || '—' }) }}</p>
      <el-alert v-if="notice" type="success" :closable="false" show-icon :title="notice" class="gap" />
      <el-alert v-if="mapping.lastSaved" type="success" :closable="false" class="gap"
                :title="t('rmap.lastSaved', { name: mapping.lastSaved.name, time: mapping.lastSaved.savedAt })"
                :description="mapping.lastSaved.path" />
    </GlassPanel>

    <GlassPanel :title="t('rmap.logsTitle')">
      <div v-if="!robot.logs.length" class="muted">{{ t('control.noLogs') }}</div>
      <div v-else class="logs mono">
        <p v-for="(entry, index) in robot.logs" :key="`${index}-${entry.time}`">{{ entry.time }} {{ entry.message }}</p>
      </div>
    </GlassPanel>
  </div>
</template>

<style scoped>
.mapping-page { display: flex; flex-direction: column; gap: 14px; }
.desc { margin: 0; font-size: 13px; color: var(--ink-2); }
.gap { margin-top: 10px; }
.actions { display: flex; gap: 8px; margin-top: 8px; }
.muted { font-size: 12px; color: var(--ink-3); }
.small { margin: 8px 0 0; }
.map-layout { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(280px, 0.9fr); gap: 14px; align-items: start; }
@media (max-width: 1050px) { .map-layout { grid-template-columns: 1fr; } }
.canvas-wrap { position: relative; height: 460px; border-radius: 12px; overflow: hidden; background: var(--canvas-bg); }
.empty { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; padding: 24px; text-align: center; color: var(--ink-2); }
.empty h3 { margin: 0; font-size: 15px; }
.empty p { margin: 0; font-size: 13px; color: var(--ink-3); max-width: 420px; line-height: 1.7; }
.legend { display: flex; flex-wrap: wrap; gap: 4px 16px; margin-top: 10px; font-size: 12px; color: var(--ink-3); }
.save-row { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 10px; }
.name-field { flex: 1 1 260px; display: flex; flex-direction: column; gap: 6px; font-size: 13px; font-weight: 600; }
.logs { max-height: 180px; overflow: auto; font-size: 11.5px; line-height: 1.7; color: var(--ink-2); }
.logs p { margin: 0; word-break: break-all; }
</style>
