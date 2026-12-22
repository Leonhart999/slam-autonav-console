<!-- 14 仓储仿真总览：仿真启停（Nav2 完整 / 低内存 MVP）、按需桥接内存监控、3D 仓库态势（跟随/自由/俯视）、班次快速切换、话题频率与在线节点 -->
<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import GlassPanel from '@/components/GlassPanel.vue'
import { errorText } from '@/messages'
import { warehouseApi } from '@/warehouse/api'
import { missionTone, num, pct } from '@/warehouse/format'
import { warehouseMessages } from '@/warehouse/messages'
import { useWarehouseMap, useWarehouseStatus } from '@/warehouse/useWarehouse'
import WarehouseMapCanvas from './WarehouseMapCanvas.vue'

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })
const { status, error, refresh } = useWarehouseStatus(1000)
const { map } = useWarehouseMap(() => !!status.value?.running, 400)

const mapView = ref<InstanceType<typeof WarehouseMapCanvas> | null>(null)
const backend = ref('nav2')
const scenario = ref('normal_operation')
const dynamicObstacle = ref(true)
const transportFaults = ref(false)
const rviz = ref(false)
const initialized = ref(false)
const busy = ref('')

watch(status, (val) => {
  if (val && !initialized.value) {
    backend.value = val.default_backend || 'nav2'
    scenario.value = val.default_scenario || 'normal_operation'
    initialized.value = true
  }
}, { immediate: true })

const running = computed(() => !!status.value?.running)
const bridge = computed(() => status.value?.bridge ?? null)
const mission = computed(() => bridge.value?.mission ?? null)
const safety = computed(() => bridge.value?.safety ?? null)
const loc = computed(() => bridge.value?.localization ?? null)
const battery = computed(() => bridge.value?.battery ?? null)
const res = computed(() => status.value?.resources ?? null)

function label(prefix: string, key: string | null | undefined): string {
  if (!key) return '—'
  const full = `${prefix}.${key}`
  return te(full) ? t(full) : key
}

async function runAction(tag: string, fn: () => Promise<unknown>, okMsg?: string) {
  busy.value = tag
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

const startSim = () => runAction('start', () => warehouseApi.start({
  backend: backend.value,
  scenario: scenario.value,
  dynamic_obstacle: dynamicObstacle.value,
  transport_faults: transportFaults.value,
  rviz: rviz.value,
}), t('overview.started'))

const stopSim = () => runAction('stop', () => warehouseApi.stop(), t('overview.stopped'))
const resetSim = () => runAction('resetSim', () => warehouseApi.resetSimulation(), t('overview.resetSim'))
const resetSafety = () => runAction('resetSafety', () => warehouseApi.resetSafety(), t('overview.resetSafety'))
const resetLoc = () => runAction('resetLoc', () => warehouseApi.resetLocalization(), t('overview.resetLoc'))

const switchShift = (name: string) => runAction(`shift:${name}`, () => warehouseApi.switchScenario(name))
const toggleDynamic = (val: boolean) => runAction('dyn', () => warehouseApi.setDynamicObstacle(val))

const rateEntries = computed(() => Object.entries(bridge.value?.rates ?? {}))
</script>

<template>
  <div class="wh-page">
    <div v-if="error" class="wh-banner danger">{{ error }}</div>
    <div v-if="status && !status.install_ready" class="wh-banner danger">{{ t('common.installMissing') }}</div>

    <div class="wh-stat-grid">
      <div class="wh-stat" :class="running ? 'ok' : ''">
        <div class="label">{{ t('overview.kpi.simState') }}</div>
        <div class="value">{{ running ? t('common.running') : t('common.stopped') }}</div>
        <div class="sub">{{ running ? label('common.backend', status?.backend) : t('common.inactive') }}</div>
      </div>

      <div class="wh-stat" :class="status?.bridge_active ? 'ok' : ''">
        <div class="label">{{ t('overview.kpi.bridge', { domain: status?.ros_domain_id ?? 94 }) }}</div>
        <div class="value">{{ status?.bridge_active ? t('common.active') : t('common.inactive') }}</div>
        <div class="sub">{{ status?.bridge_active ? `${bridge?.nodes.length ?? 0} nodes` : '0 B (on-demand)' }}</div>
      </div>

      <div class="wh-stat" :class="(res?.warehouse_rss_mib ?? 0) > 2048 ? 'warn' : ''">
        <div class="label">{{ t('overview.kpi.memory') }}</div>
        <div class="value mono">{{ res ? `${num(res.warehouse_rss_mib, 0)} MiB` : '—' }}</div>
        <div class="sub mono">CPU {{ res ? `${num(res.warehouse_cpu_pct, 1)}%` : '—' }} · {{ res?.warehouse_procs ?? 0 }} procs</div>
      </div>

      <div class="wh-stat" :class="(res?.system_avail_gib ?? 99) < 2.0 ? 'bad' : 'ok'">
        <div class="label">{{ t('overview.kpi.sysMem') }}</div>
        <div class="value mono">{{ res ? `${num(res.system_avail_gib, 1)} GiB` : '—' }}</div>
        <div class="sub mono">RAM {{ res ? `${num(res.system_mem_pct, 0)}%` : '—' }}</div>
      </div>

      <div class="wh-stat">
        <div class="label">{{ t('overview.kpi.mission') }}</div>
        <div class="value">
          <el-tag size="small" :type="missionTone(mission?.state_label)">
            {{ label('common.missionState', mission?.state_label ?? 'IDLE') }}
          </el-tag>
        </div>
        <div class="sub">{{ mission?.stage || '—' }} · {{ pct(mission?.progress ?? 0) }}</div>
      </div>

      <div class="wh-stat" :class="safety ? (safety.latched || !safety.command_allowed ? 'bad' : 'ok') : ''">
        <div class="label">{{ t('overview.kpi.safety') }}</div>
        <div class="value">{{ safety ? (safety.latched ? t('map.estopBadge') : t('common.ready')) : '—' }}</div>
        <div class="sub">{{ safety?.reason || 'OK' }}</div>
      </div>

      <div class="wh-stat" :class="loc ? (loc.localized ? 'ok' : 'warn') : ''">
        <div class="label">{{ t('overview.kpi.localization') }}</div>
        <div class="value">{{ loc ? label('common.locState', loc.state_label) : '—' }}</div>
        <div class="sub mono">var {{ loc ? num(loc.position_variance, 4) : '—' }}</div>
      </div>

      <div class="wh-stat" :class="(bridge?.collision_count ?? 0) > 0 ? 'bad' : ''">
        <div class="label">{{ t('overview.kpi.battery') }}</div>
        <div class="value mono">{{ battery ? pct(battery.percentage) : '—' }}</div>
        <div class="sub mono">collisions: {{ bridge?.collision_count ?? 0 }}</div>
      </div>
    </div>

    <div class="wh-cols asymmetric">
      <div class="wh-stack">
        <GlassPanel :title="t('map.title')">
          <template #extra>
            <el-tag v-if="bridge?.scenario_name" size="small" type="info">
              {{ label('common.shift', bridge.scenario_name) }}
            </el-tag>
            <el-tag v-if="bridge?.fault?.active" size="small" type="danger">
              {{ label('common.faultType', bridge.fault.fault_type) }}
            </el-tag>
            <div class="wh-map-tools">
              <button type="button" class="wh-tool-btn" :title="t('map.zoomIn')" @click="mapView?.zoomIn()">
                <el-icon :size="15"><ZoomIn /></el-icon>
              </button>
              <button type="button" class="wh-tool-btn" :title="t('map.zoomOut')" @click="mapView?.zoomOut()">
                <el-icon :size="15"><ZoomOut /></el-icon>
              </button>
              <button type="button" class="wh-tool-btn" :title="t('map.resetView')" @click="mapView?.resetView()">
                <el-icon :size="15"><Aim /></el-icon>
              </button>
              <button
                type="button" class="wh-tool-btn"
                :title="mapView?.expanded ? t('map.restore') : t('map.expand')"
                @click="mapView?.toggleExpand()"
              >
                <el-icon :size="15">
                  <ScaleToOriginal v-if="mapView?.expanded" />
                  <FullScreen v-else />
                </el-icon>
              </button>
            </div>
          </template>
          <WarehouseMapCanvas ref="mapView" :layout="status?.map" :snapshot="map" :running="running" :height="430" />
        </GlassPanel>

        <GlassPanel :title="t('overview.ratesTitle')">
          <template #extra>
            <span class="mono" style="font-size: 12px; color: var(--ink-3)">
              {{ t('overview.nodesLabel', { n: bridge?.nodes.length ?? 0 }) }}
            </span>
          </template>
          <div v-if="!running || !bridge" class="wh-empty">{{ t('overview.noData') }}</div>
          <template v-else>
            <div class="wh-stat-grid">
              <div v-for="[topic, hz] in rateEntries" :key="topic" class="wh-stat">
                <div class="label mono">{{ topic }}</div>
                <div class="value mono">{{ num(hz, 1) }} Hz</div>
                <div class="sub mono">age {{ num(bridge.ages[topic], 2) }} s</div>
              </div>
            </div>
            <div class="wh-section-title">{{ t('overview.nodesLabel', { n: bridge.nodes.length }) }}</div>
            <div class="wh-chips">
              <el-tag v-for="n in bridge.nodes" :key="n" size="small" type="info" class="mono">{{ n }}</el-tag>
            </div>
          </template>
        </GlassPanel>
      </div>

      <div class="wh-stack">
        <GlassPanel :title="t('overview.controlTitle')">
          <p class="wh-hint">{{ t('overview.memoryNote') }}</p>
          <div class="wh-form">
            <label class="wh-field">
              <span>{{ t('overview.backend') }}</span>
              <el-select v-model="backend" :disabled="running">
                <el-option v-for="b in status?.backends ?? ['nav2', 'mvp']" :key="b" :value="b" :label="label('common.backend', b)" />
              </el-select>
            </label>
            <label class="wh-field">
              <span>{{ t('overview.scenario') }}</span>
              <el-select v-model="scenario" :disabled="running">
                <el-option v-for="s in status?.shift_scenarios ?? []" :key="s" :value="s" :label="label('common.shift', s)" />
              </el-select>
            </label>
            <label class="wh-field check">
              <el-switch v-model="dynamicObstacle" :disabled="running" />
              <span>{{ t('overview.dynamicObstacle') }}</span>
            </label>
            <label class="wh-field check">
              <el-switch v-model="transportFaults" :disabled="running" />
              <span>{{ t('overview.transportFaults') }}</span>
            </label>
            <label class="wh-field check">
              <el-switch v-model="rviz" :disabled="running" />
              <span>{{ t('overview.rviz') }}</span>
            </label>
          </div>
          <div class="wh-actions">
            <el-button v-if="!running" type="primary" :loading="busy === 'start'" :disabled="!status?.install_ready" @click="startSim">
              {{ t('overview.start') }}
            </el-button>
            <el-button v-else type="danger" :loading="busy === 'stop'" @click="stopSim">
              {{ t('overview.stop') }}
            </el-button>
            <el-button :disabled="!running" :loading="busy === 'resetSim'" @click="resetSim">{{ t('overview.resetSim') }}</el-button>
            <el-button :disabled="!running" :loading="busy === 'resetSafety'" @click="resetSafety">{{ t('overview.resetSafety') }}</el-button>
            <el-button :disabled="!running" :loading="busy === 'resetLoc'" @click="resetLoc">{{ t('overview.resetLoc') }}</el-button>
          </div>
        </GlassPanel>

        <GlassPanel :title="t('overview.quickShift')">
          <div class="wh-chips">
            <el-button
              v-for="s in status?.shift_scenarios ?? []"
              :key="s"
              size="small"
              :type="bridge?.scenario_name === s ? 'primary' : 'default'"
              :disabled="!running"
              :loading="busy === `shift:${s}`"
              @click="switchShift(s)"
            >
              {{ label('common.shift', s) }}
            </el-button>
          </div>
          <div v-if="running && bridge" class="wh-actions">
            <el-switch
              :model-value="bridge.dynamic_obstacle_enabled"
              :disabled="busy === 'dyn'"
              @change="(v) => toggleDynamic(Boolean(v))"
            />
            <span style="font-size: 13px">{{ t('overview.dynamicObstacle') }}</span>
          </div>
        </GlassPanel>
      </div>
    </div>
  </div>
</template>
