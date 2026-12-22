// 页面路由。meta.titleKey 是菜单标题在语言包里的键，meta.step 是还没实现的页面计划在第几步做
import type { Component } from 'vue'
import { MapLocation, VideoPlay, Files, Position, DataAnalysis, Monitor, Box, Aim, Guide, Odometer, SwitchButton, Tools, Grid, Lightning, CircleCheck, Histogram, TrendCharts, Warning } from '@element-plus/icons-vue'
import { createRouter, createWebHashHistory, type RouteRecordSingleView } from 'vue-router'
import { startPath } from '@/settings/prefs'
const MonitorView = () => import('@/views/MonitorView.vue')
const MappingView = () => import('@/views/MappingView.vue')
const PlaybackView = () => import('@/views/PlaybackView.vue')
const NavigationView = () => import('@/views/NavigationView.vue')
const MapsView = () => import('@/views/MapsView.vue')
const EvaluationView = () => import('@/views/EvaluationView.vue')
const PluginsView = () => import('@/views/PluginsView.vue')
const PluginPageHost = () => import('@/views/PluginPageHost.vue')
const SettingsView = () => import('@/views/SettingsView.vue')
const WorkbenchView = () => import('@/views/WorkbenchView.vue')
const RobotControlView = () => import('@/views/robot/ControlView.vue')
const RobotMappingView = () => import('@/views/robot/RobotMappingView.vue')
const RobotRegionsView = () => import('@/views/robot/RobotRegionsView.vue')
const RobotTasksView = () => import('@/views/robot/RobotTasksView.vue')
const RobotMonitorView = () => import('@/views/robot/RobotMonitorView.vue')
const RobotDiagnosticsView = () => import('@/views/robot/RobotDiagnosticsView.vue')
const MowerOverviewView = () => import('@/views/mower/MowerOverviewView.vue')
const MowerMissionView = () => import('@/views/mower/MowerMissionView.vue')
const MowerScenariosView = () => import('@/views/mower/MowerScenariosView.vue')
const MowerFaultsView = () => import('@/views/mower/MowerFaultsView.vue')
const MowerReliabilityView = () => import('@/views/mower/MowerReliabilityView.vue')
const MowerStressView = () => import('@/views/mower/MowerStressView.vue')
const MowerPerformanceView = () => import('@/views/mower/MowerPerformanceView.vue')
const MowerAbnormalView = () => import('@/views/mower/MowerAbnormalView.vue')
const WarehouseOverviewView = () => import('@/views/warehouse/WarehouseOverviewView.vue')
const WarehouseMissionView = () => import('@/views/warehouse/WarehouseMissionView.vue')
const WarehouseScenariosView = () => import('@/views/warehouse/WarehouseScenariosView.vue')
const WarehouseFaultsView = () => import('@/views/warehouse/WarehouseFaultsView.vue')
const WarehouseReliabilityView = () => import('@/views/warehouse/WarehouseReliabilityView.vue')
const WarehouseStressView = () => import('@/views/warehouse/WarehouseStressView.vue')
const WarehousePerformanceView = () => import('@/views/warehouse/WarehousePerformanceView.vue')
const WarehouseAbnormalView = () => import('@/views/warehouse/WarehouseAbnormalView.vue')
const QuadrupedOverviewView = () => import('@/views/quadruped/QuadrupedOverviewView.vue')
const QuadrupedMissionView = () => import('@/views/quadruped/QuadrupedMissionView.vue')
const QuadrupedScenariosView = () => import('@/views/quadruped/QuadrupedScenariosView.vue')
const QuadrupedFaultsView = () => import('@/views/quadruped/QuadrupedFaultsView.vue')
const QuadrupedReliabilityView = () => import('@/views/quadruped/QuadrupedReliabilityView.vue')
const QuadrupedStressView = () => import('@/views/quadruped/QuadrupedStressView.vue')
const QuadrupedPerformanceView = () => import('@/views/quadruped/QuadrupedPerformanceView.vue')
const QuadrupedAbnormalView = () => import('@/views/quadruped/QuadrupedAbnormalView.vue')

/** step: set only on pages that still show PlaceholderView (all pages are built now; kept for future pages) */
interface PageMeta {
  titleKey: string
  icon: Component
  step?: number
  /** foot: a tool page in the bottom group of the side menu (no number), otherwise a numbered workflow page */
  place?: 'foot'
  /** robot: real-robot pages (fishos-main control) in their own group; mower: lawn mower simulation pages in
   *  their own group; warehouse: warehouse AMR simulation pages in their own group; quadruped: quadruped robot dog
   *  simulation pages in their own group; home: unnumbered dashboard */
  group?: 'robot' | 'mower' | 'warehouse' | 'quadruped' | 'home'
}

export const pages: (RouteRecordSingleView & { meta: PageMeta })[] = [
  // 工作台放在 01 建图上面（不计入 01–05 的流程序号），汇总实车与仿真各模块的入口与状态预览
  { path: '/workbench', name: 'workbench', component: WorkbenchView, meta: { titleKey: 'nav.workbench', icon: Grid, group: 'home' } },
  {
    path: '/mapping', name: 'mapping', component: MappingView, meta: { titleKey: 'nav.mapping', icon: MapLocation },
    // bag playback used to be a mode of the mapping page (?source=bag)
    beforeEnter: (to) => (to.query.source === 'bag' ? { path: '/playback' } : true),
  },
  { path: '/playback', name: 'playback', component: PlaybackView, meta: { titleKey: 'nav.playback', icon: VideoPlay } },
  { path: '/maps', name: 'maps', component: MapsView, meta: { titleKey: 'nav.maps', icon: Files } },
  { path: '/navigation', name: 'navigation', component: NavigationView, meta: { titleKey: 'nav.navigation', icon: Position } },
  { path: '/evaluation', name: 'evaluation', component: EvaluationView, meta: { titleKey: 'nav.evaluation', icon: DataAnalysis } },
  { path: '/monitor', name: 'monitor', component: MonitorView, meta: { titleKey: 'nav.monitor', icon: Monitor, place: 'foot' } },
  { path: '/plugins', name: 'plugins', component: PluginsView, meta: { titleKey: 'nav.plugins', icon: Box, place: 'foot' } },
  // 实车控制（fishos-main 设备服务与离线工具）：界面沿用控制台框架，控制逻辑来自 fishos-main
  { path: '/robot/control', name: 'robot-control', component: RobotControlView, meta: { titleKey: 'nav.robotControl', icon: SwitchButton, group: 'robot' } },
  { path: '/robot/mapping', name: 'robot-mapping', component: RobotMappingView, meta: { titleKey: 'nav.robotMapping', icon: Aim, group: 'robot' } },
  { path: '/robot/regions', name: 'robot-regions', component: RobotRegionsView, meta: { titleKey: 'nav.robotRegions', icon: MapLocation, group: 'robot' } },
  { path: '/robot/tasks', name: 'robot-tasks', component: RobotTasksView, meta: { titleKey: 'nav.robotTasks', icon: Guide, group: 'robot' } },
  { path: '/robot/monitor', name: 'robot-monitor', component: RobotMonitorView, meta: { titleKey: 'nav.robotMonitor', icon: Odometer, group: 'robot' } },
  { path: '/robot/diagnostics', name: 'robot-diagnostics', component: RobotDiagnosticsView, meta: { titleKey: 'nav.robotDiagnostics', icon: Tools, group: 'robot' } },
  // 割草机器人仿真（工程内 lawn_mower_ws，独立 ROS_DOMAIN_ID）：左侧「割草仿真」分组，按序号排列
  { path: '/mower/overview', name: 'mower-overview', component: MowerOverviewView, meta: { titleKey: 'nav.mowerOverview', icon: Odometer, group: 'mower' } },
  { path: '/mower/mission', name: 'mower-mission', component: MowerMissionView, meta: { titleKey: 'nav.mowerMission', icon: Position, group: 'mower' } },
  { path: '/mower/scenarios', name: 'mower-scenarios', component: MowerScenariosView, meta: { titleKey: 'nav.mowerScenarios', icon: Files, group: 'mower' } },
  { path: '/mower/faults', name: 'mower-faults', component: MowerFaultsView, meta: { titleKey: 'nav.mowerFaults', icon: Lightning, group: 'mower' } },
  { path: '/mower/reliability', name: 'mower-reliability', component: MowerReliabilityView, meta: { titleKey: 'nav.mowerReliability', icon: CircleCheck, group: 'mower' } },
  { path: '/mower/stress', name: 'mower-stress', component: MowerStressView, meta: { titleKey: 'nav.mowerStress', icon: Histogram, group: 'mower' } },
  { path: '/mower/performance', name: 'mower-performance', component: MowerPerformanceView, meta: { titleKey: 'nav.mowerPerformance', icon: TrendCharts, group: 'mower' } },
  { path: '/mower/abnormal', name: 'mower-abnormal', component: MowerAbnormalView, meta: { titleKey: 'nav.mowerAbnormal', icon: Warning, group: 'mower' } },
  // 仓储机器人仿真（工程内 warehouse_robot_ws，独立 ROS_DOMAIN_ID=94）：左侧「仓储仿真」分组，按序号排列
  { path: '/warehouse/overview', name: 'warehouse-overview', component: WarehouseOverviewView, meta: { titleKey: 'nav.warehouseOverview', icon: Odometer, group: 'warehouse' } },
  { path: '/warehouse/mission', name: 'warehouse-mission', component: WarehouseMissionView, meta: { titleKey: 'nav.warehouseMission', icon: Position, group: 'warehouse' } },
  { path: '/warehouse/scenarios', name: 'warehouse-scenarios', component: WarehouseScenariosView, meta: { titleKey: 'nav.warehouseScenarios', icon: Files, group: 'warehouse' } },
  { path: '/warehouse/faults', name: 'warehouse-faults', component: WarehouseFaultsView, meta: { titleKey: 'nav.warehouseFaults', icon: Lightning, group: 'warehouse' } },
  { path: '/warehouse/reliability', name: 'warehouse-reliability', component: WarehouseReliabilityView, meta: { titleKey: 'nav.warehouseReliability', icon: CircleCheck, group: 'warehouse' } },
  { path: '/warehouse/stress', name: 'warehouse-stress', component: WarehouseStressView, meta: { titleKey: 'nav.warehouseStress', icon: Histogram, group: 'warehouse' } },
  { path: '/warehouse/performance', name: 'warehouse-performance', component: WarehousePerformanceView, meta: { titleKey: 'nav.warehousePerformance', icon: TrendCharts, group: 'warehouse' } },
  { path: '/warehouse/abnormal', name: 'warehouse-abnormal', component: WarehouseAbnormalView, meta: { titleKey: 'nav.warehouseAbnormal', icon: Warning, group: 'warehouse' } },
  // 四足机器狗仿真（工程内 quadruped_robot_ws，独立 ROS_DOMAIN_ID=95，宇树 Go2 3D 可视化）：左侧「四足仿真」分组，按序号排列
  { path: '/quadruped/overview', name: 'quadruped-overview', component: QuadrupedOverviewView, meta: { titleKey: 'nav.quadrupedOverview', icon: Odometer, group: 'quadruped' } },
  { path: '/quadruped/mission', name: 'quadruped-mission', component: QuadrupedMissionView, meta: { titleKey: 'nav.quadrupedMission', icon: Position, group: 'quadruped' } },
  { path: '/quadruped/scenarios', name: 'quadruped-scenarios', component: QuadrupedScenariosView, meta: { titleKey: 'nav.quadrupedScenarios', icon: Files, group: 'quadruped' } },
  { path: '/quadruped/faults', name: 'quadruped-faults', component: QuadrupedFaultsView, meta: { titleKey: 'nav.quadrupedFaults', icon: Lightning, group: 'quadruped' } },
  { path: '/quadruped/reliability', name: 'quadruped-reliability', component: QuadrupedReliabilityView, meta: { titleKey: 'nav.quadrupedReliability', icon: CircleCheck, group: 'quadruped' } },
  { path: '/quadruped/stress', name: 'quadruped-stress', component: QuadrupedStressView, meta: { titleKey: 'nav.quadrupedStress', icon: Histogram, group: 'quadruped' } },
  { path: '/quadruped/performance', name: 'quadruped-performance', component: QuadrupedPerformanceView, meta: { titleKey: 'nav.quadrupedPerformance', icon: TrendCharts, group: 'quadruped' } },
  { path: '/quadruped/abnormal', name: 'quadruped-abnormal', component: QuadrupedAbnormalView, meta: { titleKey: 'nav.quadrupedAbnormal', icon: Warning, group: 'quadruped' } },
]

/** Numbered workflow pages (top of the side menu), tool pages (bottom group) and real-robot pages */
export const mainPages = pages.filter((p) => p.meta.place !== 'foot' && !p.meta.group)
export const footPages = pages.filter((p) => p.meta.place === 'foot')
export const robotPages = pages.filter((p) => p.meta.group === 'robot')
export const mowerPages = pages.filter((p) => p.meta.group === 'mower')
export const warehousePages = pages.filter((p) => p.meta.group === 'warehouse')
export const quadrupedPages = pages.filter((p) => p.meta.group === 'quadruped')
export const homePages = pages.filter((p) => p.meta.group === 'home')

export const router = createRouter({
  // hash 模式：地址形如 /#/monitor，后端只需提供 index.html，刷新页面不会 404
  history: createWebHashHistory(),
  // Pages added by plugins (plugins/host.ts) are not in `pages`: one route shows them all, also before they load
  // '/' leads to the start page chosen in Settings → General (the last page, or a fixed one)
  routes: [
    { path: '/', redirect: () => (import.meta.env.MODE === 'console-preview' ? '/mapping'
      : startPath((p) => pages.some((x) => x.path === p) || /^\/ext\/[\w-]+\/[\w-]+$/.test(p))) },
    ...pages,
    { path: '/ext/:id/:page', name: 'plugin-page', component: PluginPageHost },
    // Settings: the side menu shows the settings sections while one of these is open (App.vue)
    { path: '/settings', redirect: '/settings/general' },
    { path: '/settings/:section', name: 'settings', component: SettingsView },
  ],
})
