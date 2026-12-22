<!-- 实车运行诊断（移植自 desktop_app DiagnosticsPage.tsx）：
     设备健康与故障快照、底盘参数读写、运行环境检查/安装（fishos 安装脚本）、地图与路线备份。 -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { fishosError, robotApi } from '@/robot/api'
import { robotMessages } from '@/robot/messages'
import { useRobotStore } from '@/robot/store'
import type {
  BackupExport, BackupPreview, BackupRestore, ChassisParameterKey, ChassisParameterResult,
  EnvironmentJob, EnvironmentReport, FaultIncident, MapEntry,
} from '@/robot/types'

type Tab = 'device' | 'environment' | 'backup'
const CHASSIS_KEYS: ChassisParameterKey[] = [
  'pid_kp', 'pid_ki', 'pid_kd', 'pid_outlimit', 'wheel_distance', 'wheel_diameter',
  'reducate_ration', 'pulse_ration',
]

const { t } = useI18n({ useScope: 'local', messages: robotMessages })
const store = useRobotStore()
const robot = computed(() => store.state)
const tab = ref<Tab>('device')
const errText = (e: unknown) => fishosError(e) ?? errorText(e)

// ---------------- 故障快照 ----------------
const incidents = computed(() => robot.value.incidents ?? [])
const incident = ref<FaultIncident | null>(null)
const incidentBusy = ref('')
const incidentError = ref('')
async function loadIncident(id: string) {
  incidentBusy.value = id
  incidentError.value = ''
  try {
    incident.value = await robotApi.incident(id)
  } catch (e) {
    incidentError.value = errText(e)
  } finally {
    incidentBusy.value = ''
  }
}

// ---------------- 底盘参数 ----------------
const chassisKey = ref<ChassisParameterKey>('pid_kp')
const chassisValue = ref<number>(0)
const chassisResult = ref<ChassisParameterResult | null>(null)
const chassisError = ref('')
const chassisBusy = ref('')
async function readChassis() {
  chassisBusy.value = 'read'
  chassisError.value = ''
  try {
    const result = await robotApi.readChassisParameter(chassisKey.value)
    chassisResult.value = result
    const numeric = Number(result.value)
    if (Number.isFinite(numeric)) chassisValue.value = numeric
  } catch (e) {
    chassisError.value = errText(e)
  } finally {
    chassisBusy.value = ''
  }
}
async function writeChassis() {
  chassisError.value = ''
  try {
    await ElMessageBox.confirm(t('diag.chassisWriteConfirm', { key: chassisKey.value, value: chassisValue.value }),
      t('diag.chassisTitle'), { type: 'warning' })
  } catch {
    return
  }
  chassisBusy.value = 'write'
  try {
    const result = await robotApi.writeChassisParameter(chassisKey.value, chassisValue.value)
    chassisResult.value = result
    ElMessage.success(result.message || t('diag.chassisWritten'))
  } catch (e) {
    chassisError.value = errText(e)
  } finally {
    chassisBusy.value = ''
  }
}

// ---------------- 运行环境 ----------------
const envReport = ref<EnvironmentReport | null>(null)
const envJob = ref<EnvironmentJob | null>(null)
const envError = ref('')
const envBusy = ref('')
let envTimer: number | undefined
async function checkEnvironment() {
  envBusy.value = 'check'
  envError.value = ''
  try {
    envReport.value = await robotApi.environment()
  } catch (e) {
    envError.value = errText(e)
  } finally {
    envBusy.value = ''
  }
}
async function refreshEnvState() {
  try {
    envJob.value = await robotApi.environmentState()
  } catch {
    /* 状态接口失败不覆盖已有报告 */
  }
}
async function installEnvironment() {
  envBusy.value = 'install'
  envError.value = ''
  try {
    envJob.value = await robotApi.installEnvironment()
  } catch (e) {
    envError.value = errText(e)
  } finally {
    envBusy.value = ''
  }
}

// ---------------- 备份 ----------------
const backupMaps = ref<MapEntry[]>([])
const selectedPaths = ref<string[]>([])
const exportDest = ref('')
const exportResult = ref<BackupExport | null>(null)
const previewPath = ref('')
const preview = ref<BackupPreview | null>(null)
const restoreResult = ref<BackupRestore | null>(null)
const backupBusy = ref('')
const backupError = ref('')
async function loadBackupMaps() {
  try {
    backupMaps.value = await robotApi.regionMaps()
  } catch (e) {
    backupError.value = errText(e)
  }
}
async function exportBackup() {
  if (!selectedPaths.value.length || !exportDest.value.trim()) return
  backupBusy.value = 'export'
  backupError.value = ''
  try {
    exportResult.value = await robotApi.backupExport(selectedPaths.value, [], exportDest.value.trim())
    ElMessage.success(t('diag.backupExportDone', { path: exportResult.value.path }))
  } catch (e) {
    backupError.value = errText(e)
  } finally {
    backupBusy.value = ''
  }
}
async function previewBackup() {
  if (!previewPath.value.trim()) return
  backupBusy.value = 'preview'
  backupError.value = ''
  restoreResult.value = null
  try {
    preview.value = await robotApi.backupPreview(previewPath.value.trim())
  } catch (e) {
    backupError.value = errText(e)
  } finally {
    backupBusy.value = ''
  }
}
async function restoreBackup() {
  if (!preview.value) return
  try {
    await ElMessageBox.confirm(t('diag.backupRestoreConfirm'), t('diag.backupRestore'), { type: 'warning' })
  } catch {
    return
  }
  backupBusy.value = 'restore'
  backupError.value = ''
  try {
    restoreResult.value = await robotApi.backupRestore(preview.value.token)
    preview.value = null
    await loadBackupMaps()
    ElMessage.success(t('diag.backupRestoreDone'))
  } catch (e) {
    backupError.value = errText(e)
  } finally {
    backupBusy.value = ''
  }
}

watch(tab, (value) => {
  if (value === 'environment' && !envReport.value && !envBusy.value) void checkEnvironment()
  if (value === 'backup') void loadBackupMaps()
})

onMounted(async () => {
  void store.ensure()
  await refreshEnvState()
  envTimer = window.setInterval(() => {
    if (envJob.value?.status === 'running') void refreshEnvState()
  }, 2000)
})
onBeforeUnmount(() => { window.clearInterval(envTimer) })
</script>

<template>
  <div class="robot-page diag">
    <el-tabs v-model="tab">
      <el-tab-pane :label="t('diag.tab.device')" name="device">
        <div class="pane">
          <GlassPanel :title="t('diag.health')">
            <div class="health">
              <div class="kv"><span>{{ t('diag.bridge') }}</span><b>{{ store.process }}</b></div>
              <div class="kv"><span>{{ t('diag.connection') }}</span><b :class="robot.connected ? 'ok' : 'bad'">{{ robot.connected ? t('control.connected') : t('control.disconnected') }}</b></div>
              <div class="kv"><span>{{ t('diag.odom') }}</span><b :class="robot.odom.fresh ? 'ok' : 'bad'">{{ robot.odom.hz.toFixed(1) }} Hz</b></div>
              <div class="kv"><span>{{ t('diag.scan') }}</span><b :class="robot.scan.fresh ? 'ok' : 'bad'">{{ robot.scan.hz.toFixed(1) }} Hz</b></div>
              <div class="kv"><span>{{ t('diag.nearest') }}</span><b>{{ robot.nearest != null ? `${robot.nearest.toFixed(2)} m` : '—' }}</b></div>
              <div class="kv"><span>{{ t('diag.pose') }}</span><b class="mono">{{ robot.pose ? `${robot.pose.x.toFixed(2)}, ${robot.pose.y.toFixed(2)}, ${(robot.pose.yaw * 180 / Math.PI).toFixed(0)}°` : '—' }}</b></div>
              <div class="kv"><span>{{ t('diag.limits') }}</span><b class="mono">{{ robot.limits.linear }} m/s · {{ robot.limits.angular }} rad/s · {{ robot.limits.clearance }} m</b></div>
              <div class="kv"><span>{{ t('diag.services') }}</span><b class="mono">agent: {{ robot.services.agent }} · lidar: {{ robot.services.lidar }}</b></div>
            </div>
            <el-alert v-if="robot.blockReason || robot.stopReason" type="info" :closable="false" class="gap"
                      :title="robot.blockReason || robot.stopReason" />
          </GlassPanel>

          <div class="two">
            <GlassPanel :title="t('diag.incidentsTitle')">
              <p v-if="!incidents.length" class="muted">{{ t('diag.incidentsEmpty') }}</p>
              <el-table v-else :data="incidents" size="small" max-height="260">
                <el-table-column :label="t('diag.incidentTime')" width="150">
                  <template #default="{ row }">{{ new Date(row.time).toLocaleString() }}</template>
                </el-table-column>
                <el-table-column prop="task.name" :label="t('diag.incidentTask')" min-width="120" show-overflow-tooltip />
                <el-table-column prop="task.status" :label="t('diag.incidentStatus')" width="100" />
                <el-table-column width="80">
                  <template #default="{ row }">
                    <el-button size="small" :loading="incidentBusy === row.id" @click="loadIncident(row.id)">{{ t('diag.incidentLoad') }}</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-alert v-if="incidentError" type="error" :closable="false" :title="incidentError" class="gap" />
              <div v-if="incident" class="incident-detail">
                <h4>{{ t('diag.incidentDetail') }} · {{ incident.task.name }} · {{ incident.task.status }}</h4>
                <p class="small">{{ incident.task.message }}</p>
                <dl class="props">
                  <div><dt>{{ t('diag.pose') }}</dt><dd class="mono">{{ incident.snapshot.pose ? `${incident.snapshot.pose.x.toFixed(2)}, ${incident.snapshot.pose.y.toFixed(2)}` : '—' }}</dd></div>
                  <div><dt>{{ t('diag.nearest') }}</dt><dd class="mono">{{ incident.snapshot.nearest != null ? `${incident.snapshot.nearest.toFixed(2)} m` : '—' }}</dd></div>
                  <div><dt>{{ t('diag.battery') }}</dt><dd class="mono">{{ incident.snapshot.battery?.voltage != null ? `${incident.snapshot.battery.voltage.toFixed(2)} V` : '—' }}</dd></div>
                  <div><dt>{{ t('diag.incidentTimeline') }}</dt><dd class="mono">{{ incident.timeline.length }}</dd></div>
                </dl>
                <details class="logs"><summary>{{ t('diag.incidentLogs') }}</summary>
                  <div v-for="(entry, index) in incident.snapshot.logs" :key="index" class="mono small">{{ entry.time }} {{ entry.message }}</div>
                </details>
              </div>
            </GlassPanel>

            <GlassPanel :title="t('diag.chassisTitle')">
              <p class="muted small">{{ t('diag.chassisHint') }}</p>
              <div class="chassis-row">
                <el-select v-model="chassisKey" style="min-width: 170px">
                  <el-option v-for="key in CHASSIS_KEYS" :key="key" :label="key" :value="key" />
                </el-select>
                <el-button :loading="chassisBusy === 'read'" :disabled="!!chassisBusy" @click="readChassis">{{ t('diag.chassisRead') }}</el-button>
              </div>
              <div class="chassis-row">
                <el-input-number v-model="chassisValue" :step="0.1" :controls="false" style="width: 170px" />
                <el-button type="primary" :loading="chassisBusy === 'write'" :disabled="!!chassisBusy" @click="writeChassis">{{ t('diag.chassisWrite') }}</el-button>
              </div>
              <el-alert v-if="chassisError" type="error" :closable="false" :title="chassisError" class="gap" />
              <el-alert v-if="chassisResult" :type="chassisResult.success ? 'success' : 'warning'" :closable="false" class="gap"
                        :title="`${chassisResult.key} = ${chassisResult.value}${chassisResult.restartRequired ? ' · ' + t('diag.chassisRestart') : ''}`"
                        :description="chassisResult.message" />
            </GlassPanel>
          </div>

          <GlassPanel :title="t('diag.logsTitle')">
            <div v-if="!robot.logs.length && !store.stderr.length" class="muted">{{ t('diag.noLogs') }}</div>
            <div class="logs mono">
              <p v-for="(entry, index) in robot.logs" :key="`l-${index}`">{{ entry.time }} {{ entry.message }}</p>
              <p v-for="(line, index) in store.stderr.slice(-10)" :key="`e-${index}`" class="muted">{{ line }}</p>
            </div>
          </GlassPanel>
        </div>
      </el-tab-pane>

      <el-tab-pane :label="t('diag.tab.environment')" name="environment">
        <div class="pane">
          <GlassPanel :title="t('diag.envTitle')">
            <template #extra>
              <el-button :loading="envBusy === 'check'" :disabled="!!envBusy" @click="checkEnvironment">
                {{ envBusy === 'check' ? t('diag.envChecking') : t('diag.envCheck') }}
              </el-button>
              <el-button type="primary" :loading="envBusy === 'install'" :disabled="!!envBusy || envJob?.status === 'running'" @click="installEnvironment">
                {{ envJob?.status === 'running' ? t('diag.envInstalling') : t('diag.envInstall') }}
              </el-button>
            </template>
            <p v-if="!envReport" class="muted">{{ t('diag.envNoReport') }}</p>
            <template v-else>
              <p class="muted small">{{ t('diag.envSystem', { system: envReport.system }) }} · {{ t('diag.envWorkspace', { path: envReport.workspace }) }} · {{ t('diag.envCheckedAt', { time: envReport.checkedAt }) }}</p>
              <el-alert v-if="!envReport.supported" type="warning" :closable="false" :title="t('diag.envUnsupported')" class="gap" />
              <div v-for="item in envReport.items" :key="item.id" class="env-item">
                <el-tag size="small" :type="item.status === 'ready' ? 'success' : 'danger'">
                  {{ item.status === 'ready' ? t('diag.envItemReady') : t('diag.envItemMissing') }}
                </el-tag>
                <strong>{{ item.label }}</strong>
                <details v-if="item.detail" class="env-detail"><summary>{{ t('diag.envDetail') }}</summary><pre class="mono">{{ item.detail }}</pre></details>
              </div>
            </template>
            <el-alert v-if="envError" type="error" :closable="false" :title="envError" class="gap" />
          </GlassPanel>

          <GlassPanel v-if="envJob && envJob.status !== 'idle'" :title="t('diag.envJob')">
            <template #extra>
              <el-tag size="small" :type="envJob.status === 'success' ? 'success' : envJob.status === 'error' ? 'danger' : 'warning'">
                {{ t(`diag.envStatus.${envJob.status}`) }}
              </el-tag>
            </template>
            <p>{{ envJob.message }}</p>
            <el-progress v-if="envJob.progress" :percentage="Math.round(envJob.progress.step / envJob.progress.total * 100)"
                         :format="() => `${envJob!.progress!.step}/${envJob!.progress!.total} ${envJob!.progress!.label}`" />
            <details v-if="envJob.log" class="logs" open><summary>{{ t('diag.envLog') }}</summary><pre class="mono">{{ envJob.log }}</pre></details>
          </GlassPanel>
        </div>
      </el-tab-pane>

      <el-tab-pane :label="t('diag.tab.backup')" name="backup">
        <div class="pane">
          <el-alert v-if="backupError" type="error" :closable="false" show-icon :title="backupError" />
          <GlassPanel :title="t('diag.backupExportTitle')">
            <el-checkbox-group v-model="selectedPaths" class="map-checks">
              <el-checkbox v-for="item in backupMaps" :key="item.path" :value="item.path">{{ item.name }}</el-checkbox>
            </el-checkbox-group>
            <p v-if="!backupMaps.length" class="muted">{{ t('diag.backupNoMaps') }}</p>
            <div class="backup-row">
              <el-input v-model="exportDest" :placeholder="t('diag.backupDestPlaceholder')" style="max-width: 420px" />
              <el-button type="primary" :loading="backupBusy === 'export'" :disabled="!!backupBusy || !selectedPaths.length || !exportDest.trim()" @click="exportBackup">
                {{ t('diag.backupExport') }}
              </el-button>
            </div>
            <el-alert v-if="exportResult" type="success" :closable="false" class="gap"
                      :title="t('diag.backupExportDone', { path: exportResult.path })" :description="`${t('diag.backupMaps')}: ${exportResult.maps.length} · ${t('diag.backupRoutes')}: ${exportResult.routeCount}`" />
          </GlassPanel>

          <GlassPanel :title="t('diag.backupPreviewTitle')">
            <div class="backup-row">
              <el-input v-model="previewPath" :placeholder="t('diag.backupFilePlaceholder')" style="max-width: 420px" />
              <el-button :loading="backupBusy === 'preview'" :disabled="!!backupBusy || !previewPath.trim()" @click="previewBackup">{{ t('diag.backupPreview') }}</el-button>
            </div>
            <div v-if="preview" class="preview-box">
              <p><strong>{{ preview.filename }}</strong> · {{ t('diag.backupCreatedAt') }} {{ preview.createdAt }}</p>
              <p class="muted small">{{ t('diag.backupMaps') }}: {{ preview.maps.map((m) => `${m.name}(${m.regions})`).join('、') || '—' }} · {{ t('diag.backupRoutes') }}: {{ preview.routeCount }}</p>
              <el-alert v-if="preview.warnings.length" type="warning" :closable="false" :title="preview.warnings.join('；')" class="gap" />
              <el-button type="primary" :loading="backupBusy === 'restore'" :disabled="!!backupBusy" @click="restoreBackup">{{ t('diag.backupRestore') }}</el-button>
            </div>
            <el-alert v-if="restoreResult" type="success" :closable="false" class="gap"
                      :title="t('diag.backupRestoreDone')" :description="`${restoreResult.directory} · ${restoreResult.maps.length} ${t('diag.backupMaps')}`" />
          </GlassPanel>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<style scoped>
.diag { display: flex; flex-direction: column; gap: 10px; }
.pane { display: flex; flex-direction: column; gap: 12px; }
.two { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); gap: 12px; align-items: start; }
@media (max-width: 1050px) { .two { grid-template-columns: 1fr; } }
.health { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 8px 14px; }
.kv { display: flex; flex-direction: column; gap: 2px; font-size: 12px; }
.kv span { color: var(--ink-3); }
.kv b { font-size: 13px; word-break: break-all; }
.ok { color: var(--ok); }
.bad { color: var(--bad); }
.gap { margin-top: 10px; }
.muted { font-size: 12px; color: var(--ink-3); }
.small { margin: 4px 0; font-size: 12px; }
.incident-detail { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--hairline); }
.incident-detail h4 { margin: 0 0 4px; font-size: 13px; }
.props { margin: 8px 0; display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 12px; }
.props div { display: flex; justify-content: space-between; gap: 8px; }
.props dt { color: var(--ink-3); }
.props dd { margin: 0; }
.logs { margin-top: 8px; max-height: 220px; overflow: auto; font-size: 11.5px; line-height: 1.65; color: var(--ink-2); }
.logs p, .logs div { margin: 0; word-break: break-all; }
.logs pre { margin: 6px 0 0; white-space: pre-wrap; word-break: break-all; font-size: 11px; }
.chassis-row { display: flex; gap: 8px; margin-top: 10px; }
.env-item { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--hairline); font-size: 13px; }
.env-detail { margin-left: auto; font-size: 12px; color: var(--ink-3); }
.env-detail pre { margin-top: 6px; max-width: 420px; max-height: 140px; overflow: auto; white-space: pre-wrap; word-break: break-all; }
.map-checks { display: flex; flex-direction: column; gap: 2px; }
.backup-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.preview-box { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--hairline); }
</style>
