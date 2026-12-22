<!-- 四足机器狗 3D 写实可视化画布（Three.js）：
     宇树 Unitree Go2 / Go2-W 轮足 / Go2-Edu 12 自由度机器狗 3D 写实模型（流线机身、碳黑电池舱、
     前脸光学面罩、双目深度相机、4D LiDAR 旋转光束、LED 状态灯带、四足触地力光环、12 关节实时驱动）
     + 与后端 TERRAIN_LAB_LAYOUT / terrain_lab.world 完全一致的 10m×10m 地形实验室
       （硬质地坪、低摩擦冰面、软地草坪、15°坡道、四级楼梯、行走轨迹与落足点）；
     ROS 坐标映射：Three.x = ROS.x，Three.y = ROS.z，Three.z = -ROS.y（俯视：+X 向右、+Y 向上）；
     支持自由 / 跟随 / 俯视 3D 模式、图层开关、缩放、复位与全屏放大视口。 -->
<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch, type Component } from 'vue'
import { useI18n } from 'vue-i18n'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { Aim, Bottom, Compass, FullScreen, Grid, MapLocation, Place, ScaleToOriginal, Share, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import { quadrupedMessages } from '@/quadruped/messages'
import type { QuadrupedMapSnapshot, QuadrupedTerrainLayout, QuadrupedTerrainZone } from '@/quadruped/types'
import { isDark } from '@/theme'

type ViewMode = 'free' | 'follow' | 'top'
type LayerKey = 'terrain' | 'trail' | 'footholds' | 'grid'

const props = withDefaults(defineProps<{
  snapshot?: QuadrupedMapSnapshot | null
  model?: string
  height?: number
  running?: boolean
}>(), {
  snapshot: null,
  model: 'unitree_go2',
  height: 450,
  running: false,
})

const { t, te } = useI18n({ useScope: 'local', messages: quadrupedMessages })

const host = ref<HTMLDivElement | null>(null)
const expanded = ref(false)
const mode = ref<ViewMode>('follow')
const layers = reactive<Record<LayerKey, boolean>>({
  terrain: true,
  trail: true,
  footholds: true,
  grid: true,
})

const MODES: { id: ViewMode; labelKey: string; icon: Component }[] = [
  { id: 'free', labelKey: 'scene3d.viewFree', icon: Compass },
  { id: 'follow', labelKey: 'scene3d.viewFollow', icon: Aim },
  { id: 'top', labelKey: 'scene3d.viewTop', icon: Bottom },
]
const LAYERS: { id: LayerKey; labelKey: string; icon: Component }[] = [
  { id: 'terrain', labelKey: 'scene3d.layerTerrain', icon: MapLocation },
  { id: 'trail', labelKey: 'scene3d.layerTrail', icon: Share },
  { id: 'footholds', labelKey: 'scene3d.layerFootholds', icon: Place },
  { id: 'grid', labelKey: 'scene3d.layerGrid', icon: Grid },
]

const activeFaultText = computed(() => {
  const f = props.snapshot?.active_fault
  if (!f?.active || !f.fault_type || f.fault_type === 'none') return ''
  const key = `common.faultType.${f.fault_type}`
  const label = te(key) ? t(key) : f.fault_type
  return t('scene3d.faultBanner', { fault: label, rem: (f.remaining ?? 0).toFixed(1) })
})

// 优先使用页面当前选中的模型（停止轮询时也能立即切换足式/轮式），快照模型仅作兜底
const currentModel = computed(() => props.model || props.snapshot?.model || 'unitree_go2')

let renderer: THREE.WebGLRenderer | null = null
let scene: THREE.Scene | null = null
let persp: THREE.PerspectiveCamera | null = null
let ortho: THREE.OrthographicCamera | null = null
let orbit: OrbitControls | null = null
let pan: OrbitControls | null = null
let raf = 0
let resizeObs: ResizeObserver | null = null
const ORTHO_HALF = 5.8

const terrainGroup = new THREE.Group()
const footholdGroup = new THREE.Group()
let gridHelper: THREE.GridHelper | null = null
let trailLine: THREE.Line | null = null
let dogRoot: THREE.Group | null = null
let bodyTiltGroup: THREE.Group | null = null
let lidarRotor: THREE.Group | null = null
let ledBarMat: THREE.MeshStandardMaterial | null = null
let eduRack: THREE.Group | null = null
let obstacleMesh: THREE.Mesh | null = null
let obstacleRing: THREE.Mesh | null = null
let obstacleRingMat: THREE.MeshBasicMaterial | null = null
// 机器狗机载雷达 HUD：底盘刻度盘 + 旋转扫描扇面 + 扩散脉冲环
let radarGroup: THREE.Group | null = null
let radarSweep: THREE.Group | null = null
let radarDiscMat: THREE.MeshBasicMaterial | null = null
let radarSweepMat: THREE.MeshBasicMaterial | null = null
let radarPulse: THREE.Mesh | null = null
let radarPulseMat: THREE.MeshBasicMaterial | null = null
let lastTrailKey = ''
let lastFootholdKey = ''
let lastLayoutSig = ''

const RADAR_DIAMETER = 2.1
const RADAR_COLOR_DARK = 0x22d3ee
const RADAR_COLOR_LIGHT = 0x0891b2

// 与后端 TERRAIN_LAB_LAYOUT / terrain_lab.world 一致的兜底布局（快照到达后以服务器布局为准）
const FALLBACK_LAYOUT: QuadrupedTerrainLayout = {
  width: 10,
  height: 10,
  zones: [
    { id: 'hard_flat', kind: 'hard_flat', name: '硬质平地', x: 0, y: 0, z: 0, w: 8, h: 8, thickness: 0.10 },
    { id: 'low_friction', kind: 'low_friction', name: '低摩擦通道', x: -1.5, y: -3.0, z: 0.006, w: 3.5, h: 1.2, thickness: 0.012 },
    { id: 'soft_ground', kind: 'soft_ground', name: '软地草坪', x: -3.0, y: 2.5, z: 0.015, w: 1.8, h: 1.8, thickness: 0.03 },
    {
      id: 'slope_up', kind: 'slope', name: '15° 标准坡道', x: 3.0, y: 2.4, z: 0.388,
      w: 3.0, h: 1.5, thickness: 0.12, pitch_rad: 0.261799,
    },
    {
      id: 'stairs_up', kind: 'stairs', name: '12cm 四级楼梯', x: 2.725, y: -2.3, z: 0.24,
      w: 1.40, h: 1.4, thickness: 0.48,
      steps: [
        { x: 2.20, y: -2.3, z: 0.06, w: 0.35, h: 1.4, d: 0.12 },
        { x: 2.55, y: -2.3, z: 0.12, w: 0.35, h: 1.4, d: 0.24 },
        { x: 2.90, y: -2.3, z: 0.18, w: 0.35, h: 1.4, d: 0.36 },
        { x: 3.25, y: -2.3, z: 0.24, w: 0.35, h: 1.4, d: 0.48 },
      ],
    },
  ],
}

const ZONE_COLORS: Record<string, number> = {
  low_friction: 0x38bdf8,
  soft_ground: 0x22c55e,
  slope: 0xea580c,
  stairs: 0xf59e0b,
}

const ZONE_LABEL_HEX: Record<string, string> = {
  low_friction: '#38bdf8',
  soft_ground: '#22c55e',
  slope: '#f97316',
  stairs: '#f59e0b',
}

interface LegRig {
  abduction: THREE.Group
  hip: THREE.Group
  knee: THREE.Group
  wheelGroup: THREE.Group | null
  contactRing: THREE.Mesh
  contactMat: THREE.MeshBasicMaterial
}

const LEG_KEYS = ['front_left', 'front_right', 'rear_left', 'rear_right'] as const
const legRigs: Record<string, LegRig> = {}
const followTarget = new THREE.Vector3(0, 0.34, 0)
let hasFollow = false
let lastFrameSec = 0

// 12 自由度机器狗几何参数（与 URDF 大腿/小腿 0.225m 比例一致）
const THIGH_LEN = 0.225
const SHIN_LEN = 0.225
const HIP_DEFAULT = 0.68
const KNEE_DEFAULT = -1.36
const FOOT_DROP = 2 * THIGH_LEN * Math.cos(HIP_DEFAULT)
const WHEEL_RADIUS = 0.086
const STAND_HEIGHT_LEGGED = FOOT_DROP + 0.030
const STAND_HEIGHT_WHEELED = FOOT_DROP + WHEEL_RADIUS + 0.006

function targetHeight(): number {
  return currentModel.value === 'unitree_go2_w' ? STAND_HEIGHT_WHEELED : STAND_HEIGHT_LEGGED
}

/** 释放一个 Group 下所有子对象的几何体、材质与贴图，避免切换模型/刷新轨迹时泄漏显存。 */
function disposeObject(root: THREE.Object3D) {
  root.traverse((obj) => {
    const mesh = obj as THREE.Mesh
    if (mesh.geometry) mesh.geometry.dispose()
    const mat = mesh.material as THREE.Material | THREE.Material[] | undefined
    if (Array.isArray(mat)) {
      for (const m of mat) {
        const map = (m as THREE.MeshStandardMaterial).map
        if (map) map.dispose()
        m.dispose()
      }
    } else if (mat) {
      const map = (mat as THREE.MeshStandardMaterial).map
      if (map) map.dispose()
      mat.dispose()
    }
  })
}

function disposeGroup(group: THREE.Group) {
  const children = [...group.children]
  group.clear()
  for (const child of children) disposeObject(child)
}

function makeZoneLabel(text: string, color: string): THREE.Sprite {
  const canvas = document.createElement('canvas')
  canvas.width = 320
  canvas.height = 64
  const ctx = canvas.getContext('2d')
  if (ctx) {
    ctx.fillStyle = 'rgba(15, 23, 42, 0.78)'
    ctx.beginPath()
    ctx.roundRect(6, 8, 308, 48, 12)
    ctx.fill()
    ctx.strokeStyle = color
    ctx.lineWidth = 3
    ctx.stroke()
    ctx.fillStyle = '#f8fafc'
    ctx.font = 'bold 22px sans-serif'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(text, 160, 33)
  }
  const tex = new THREE.CanvasTexture(canvas)
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })
  const sprite = new THREE.Sprite(mat)
  sprite.scale.set(1.55, 0.31, 1)
  return sprite
}

function zoneLabelText(zone: QuadrupedTerrainZone): string {
  const key = `common.terrain.${zone.kind === 'slope' ? 'slope' : zone.kind}`
  if (te(key)) return t(key)
  return zone.name
}

/** 生成白色 alpha 贴图（由材质 color 着色）：s 为画布边长 */
function makeHudTexture(size: number, draw: (ctx: CanvasRenderingContext2D, s: number) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')
  if (ctx) draw(ctx, size)
  const tex = new THREE.CanvasTexture(canvas)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 4
  return tex
}

/** 雷达底盘刻度盘：外圈主环 + 分段弧 + 罗盘刻度 + 同心虚线环 + 十字准线 */
function makeRadarDiscTexture(): THREE.CanvasTexture {
  return makeHudTexture(1024, (ctx, s) => {
    const R = s * 0.462
    ctx.translate(s / 2, s / 2)
    ctx.strokeStyle = '#ffffff'
    ctx.fillStyle = '#ffffff'
    ctx.lineCap = 'round'
    // 外圈主环
    ctx.globalAlpha = 0.92
    ctx.lineWidth = 5
    ctx.beginPath()
    ctx.arc(0, 0, R, 0, Math.PI * 2)
    ctx.stroke()
    // 外侧四段科技弧（与主轴之间留缺口）
    ctx.globalAlpha = 0.72
    ctx.lineWidth = 9
    for (let i = 0; i < 4; i++) {
      ctx.beginPath()
      ctx.arc(0, 0, R * 1.055, i * Math.PI / 2 + 0.16, (i + 1) * Math.PI / 2 - 0.16)
      ctx.stroke()
    }
    // 6° 细刻度 / 30° 中刻度 / 90° 主刻度
    for (let deg = 0; deg < 360; deg += 6) {
      const a = (deg * Math.PI) / 180
      const major = deg % 90 === 0
      const mid = deg % 30 === 0
      const r0 = R * (major ? 0.84 : mid ? 0.88 : 0.925)
      ctx.globalAlpha = major ? 0.95 : mid ? 0.68 : 0.32
      ctx.lineWidth = major ? 7 : mid ? 5 : 3
      ctx.beginPath()
      ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0)
      ctx.lineTo(Math.cos(a) * R * 0.965, Math.sin(a) * R * 0.965)
      ctx.stroke()
    }
    // 内圈虚线环与细环
    ctx.setLineDash([16, 14])
    ctx.globalAlpha = 0.48
    ctx.lineWidth = 4
    ctx.beginPath()
    ctx.arc(0, 0, R * 0.68, 0, Math.PI * 2)
    ctx.stroke()
    ctx.setLineDash([])
    ctx.globalAlpha = 0.32
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.arc(0, 0, R * 0.38, 0, Math.PI * 2)
    ctx.stroke()
    // 十字准线与 45° 辅助线
    ctx.globalAlpha = 0.22
    ctx.lineWidth = 2.5
    for (let i = 0; i < 2; i++) {
      const a = (i * Math.PI) / 2
      const dx = Math.cos(a)
      const dy = Math.sin(a)
      ctx.beginPath()
      ctx.moveTo(dx * R * 0.38, dy * R * 0.38)
      ctx.lineTo(dx * R * 0.84, dy * R * 0.84)
      ctx.moveTo(-dx * R * 0.38, -dy * R * 0.38)
      ctx.lineTo(-dx * R * 0.84, -dy * R * 0.84)
      ctx.stroke()
    }
    ctx.globalAlpha = 0.14
    for (let i = 0; i < 4; i++) {
      const a = Math.PI / 4 + (i * Math.PI) / 2
      ctx.beginPath()
      ctx.moveTo(Math.cos(a) * R * 0.38, Math.sin(a) * R * 0.38)
      ctx.lineTo(Math.cos(a) * R * 0.68, Math.sin(a) * R * 0.68)
      ctx.stroke()
    }
    // 四个方位角标点
    ctx.globalAlpha = 0.9
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 2
      ctx.beginPath()
      ctx.arc(Math.cos(a) * R * 1.055, Math.sin(a) * R * 1.055, 6, 0, Math.PI * 2)
      ctx.fill()
    }
  })
}

/** 雷达扫描扇面：约 83° 的拖尾渐变 + 高亮前沿扫描线 */
function makeRadarSweepTexture(): THREE.CanvasTexture {
  const sweep = Math.PI * 0.46
  return makeHudTexture(1024, (ctx, s) => {
    const c = s / 2
    const R = s * 0.452
    const frac = sweep / (Math.PI * 2)
    const grad = ctx.createConicGradient(-sweep, c, c)
    grad.addColorStop(0, 'rgba(255,255,255,0)')
    grad.addColorStop(frac * 0.45, 'rgba(255,255,255,0.05)')
    grad.addColorStop(frac * 0.78, 'rgba(255,255,255,0.2)')
    grad.addColorStop(frac * 0.97, 'rgba(255,255,255,0.5)')
    grad.addColorStop(frac, 'rgba(255,255,255,0.72)')
    grad.addColorStop(Math.min(1, frac + 0.002), 'rgba(255,255,255,0)')
    grad.addColorStop(1, 'rgba(255,255,255,0)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(c, c, R, 0, Math.PI * 2)
    ctx.fill()
    // 径向渐隐：圆心柔和、外缘收边
    ctx.globalCompositeOperation = 'destination-in'
    const rg = ctx.createRadialGradient(c, c, 0, c, c, R)
    rg.addColorStop(0, 'rgba(0,0,0,0.25)')
    rg.addColorStop(0.5, 'rgba(0,0,0,1)')
    rg.addColorStop(0.92, 'rgba(0,0,0,0.92)')
    rg.addColorStop(1, 'rgba(0,0,0,0)')
    ctx.fillStyle = rg
    ctx.fillRect(0, 0, s, s)
    ctx.globalCompositeOperation = 'source-over'
    // 前沿高亮扫描线 + 外沿光点
    const edge = ctx.createLinearGradient(c, c, c + R, c)
    edge.addColorStop(0, 'rgba(255,255,255,0.12)')
    edge.addColorStop(0.55, 'rgba(255,255,255,0.85)')
    edge.addColorStop(1, 'rgba(255,255,255,0.95)')
    ctx.strokeStyle = edge
    ctx.lineWidth = 5
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(c, c)
    ctx.lineTo(c + R, c)
    ctx.stroke()
    ctx.fillStyle = 'rgba(255,255,255,0.95)'
    ctx.beginPath()
    ctx.arc(c + R * 0.97, c, 8, 0, Math.PI * 2)
    ctx.fill()
  })
}

/** 落足点接触标记：细光环 + 四角定位弧 + 中心十字 */
function makeContactMarkerTexture(): THREE.CanvasTexture {
  return makeHudTexture(256, (ctx, s) => {
    ctx.translate(s / 2, s / 2)
    ctx.strokeStyle = '#ffffff'
    ctx.fillStyle = '#ffffff'
    ctx.lineCap = 'round'
    ctx.globalAlpha = 0.95
    ctx.lineWidth = 7
    ctx.beginPath()
    ctx.arc(0, 0, s * 0.3, 0, Math.PI * 2)
    ctx.stroke()
    ctx.globalAlpha = 0.68
    ctx.lineWidth = 6
    for (let i = 0; i < 4; i++) {
      const a = i * Math.PI / 2 + Math.PI / 4
      ctx.beginPath()
      ctx.arc(0, 0, s * 0.4, a - 0.3, a + 0.3)
      ctx.stroke()
    }
    ctx.globalAlpha = 0.85
    ctx.beginPath()
    ctx.arc(0, 0, s * 0.05, 0, Math.PI * 2)
    ctx.fill()
    ctx.globalAlpha = 0.5
    ctx.lineWidth = 4
    for (let i = 0; i < 2; i++) {
      const a = (i * Math.PI) / 2
      const dx = Math.cos(a)
      const dy = Math.sin(a)
      ctx.beginPath()
      ctx.moveTo(dx * s * 0.11, dy * s * 0.11)
      ctx.lineTo(dx * s * 0.2, dy * s * 0.2)
      ctx.moveTo(-dx * s * 0.11, -dy * s * 0.11)
      ctx.lineTo(-dx * s * 0.2, -dy * s * 0.2)
      ctx.stroke()
    }
  })
}

/** 4D LiDAR 扫描光束：细长扇形，沿长度与两侧渐隐 */
function makeBeamTexture(): THREE.CanvasTexture {
  return makeHudTexture(256, (ctx, s) => {
    const gx = ctx.createLinearGradient(0, 0, s, 0)
    gx.addColorStop(0, 'rgba(255,255,255,0.9)')
    gx.addColorStop(0.35, 'rgba(255,255,255,0.42)')
    gx.addColorStop(1, 'rgba(255,255,255,0)')
    ctx.fillStyle = gx
    ctx.fillRect(0, 0, s, s)
    ctx.globalCompositeOperation = 'destination-in'
    const gy = ctx.createLinearGradient(0, 0, 0, s)
    gy.addColorStop(0, 'rgba(0,0,0,0)')
    gy.addColorStop(0.32, 'rgba(0,0,0,1)')
    gy.addColorStop(0.68, 'rgba(0,0,0,1)')
    gy.addColorStop(1, 'rgba(0,0,0,0)')
    ctx.fillStyle = gy
    ctx.fillRect(0, 0, s, s)
  })
}

function buildTerrainLab() {
  disposeGroup(terrainGroup)
  obstacleMesh = null
  obstacleRing = null
  obstacleRingMat = null
  const layout = props.snapshot?.layout ?? FALLBACK_LAYOUT
  const width = layout.width || 10
  const depth = layout.height || 10

  // 实验室硬质地坪（10m x 10m）
  const floor = new THREE.Mesh(
    new THREE.BoxGeometry(width, 0.08, depth),
    new THREE.MeshStandardMaterial({
      color: isDark.value ? 0x1e293b : 0xdbe4ef,
      roughness: 0.72,
      metalness: 0.08,
    }),
  )
  floor.position.set(0, -0.04, 0)
  floor.receiveShadow = true
  terrainGroup.add(floor)

  // 安全外框边框
  const borderMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.45 })
  const bw = 0.08
  const makeBorder = (w: number, d: number, x: number, z: number) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.02, d), borderMat)
    m.position.set(x, 0.01, z)
    terrainGroup.add(m)
  }
  makeBorder(width, bw, 0, -(depth / 2 - 0.04))
  makeBorder(width, bw, 0, depth / 2 - 0.04)
  makeBorder(bw, depth, -(width / 2 - 0.04), 0)
  makeBorder(bw, depth, width / 2 - 0.04, 0)

  // 按 TERRAIN_LAB_LAYOUT 渲染地形区：ROS(x, y) -> Three(x, -y)，保证与仿真/世界文件一致
  for (const zone of layout.zones) {
    if (zone.kind === 'hard_flat') continue
    const zx = zone.x
    const zz = -zone.y
    const color = ZONE_COLORS[zone.kind] ?? 0x64748b
    let labelY = zone.z + 0.45

    if (zone.kind === 'low_friction') {
      const ice = new THREE.Mesh(
        new THREE.BoxGeometry(zone.w, Math.max(zone.thickness, 0.024), zone.h),
        new THREE.MeshStandardMaterial({
          color,
          roughness: 0.12,
          metalness: 0.25,
          transparent: true,
          opacity: 0.84,
        }),
      )
      ice.position.set(zx, Math.max(zone.thickness, 0.024) / 2, zz)
      ice.receiveShadow = true
      terrainGroup.add(ice)
    } else if (zone.kind === 'soft_ground') {
      const grass = new THREE.Mesh(
        new THREE.BoxGeometry(zone.w, Math.max(zone.thickness, 0.036), zone.h),
        new THREE.MeshStandardMaterial({ color, roughness: 0.92, metalness: 0.02 }),
      )
      grass.position.set(zx, Math.max(zone.thickness, 0.036) / 2, zz)
      grass.receiveShadow = true
      terrainGroup.add(grass)
    } else if (zone.kind === 'slope') {
      // 与 Gazebo 世界一致：长方体绕 ROS +Y 轴俯仰 pitch_rad（映射到 Three 绕 Z 轴 -pitch_rad）。
      // 后端入口位于 +X 侧（x=4.6, yaw=π），因此坡道低端在 ROS +X、高端在 -X。
      const pitch = zone.pitch_rad ?? 0.261799
      const ramp = new THREE.Mesh(
        new THREE.BoxGeometry(zone.w, zone.thickness, zone.h),
        new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.14 }),
      )
      ramp.position.set(zx, zone.z, zz)
      ramp.rotation.z = -pitch
      ramp.castShadow = true
      ramp.receiveShadow = true
      terrainGroup.add(ramp)
      labelY = zone.z + Math.sin(pitch) * zone.w * 0.5 + 0.35
    } else if (zone.kind === 'stairs') {
      const steps = zone.steps ?? []
      const stairColors = [0x9a3412, 0xb45309, 0xd97706, 0xf59e0b]
      let topHeight = 0.12
      steps.forEach((st, idx) => {
        const mesh = new THREE.Mesh(
          new THREE.BoxGeometry(st.w, st.d, st.h),
          new THREE.MeshStandardMaterial({ color: stairColors[idx % stairColors.length], roughness: 0.5 }),
        )
        mesh.position.set(st.x, st.z, -st.y)
        mesh.castShadow = true
        mesh.receiveShadow = true
        terrainGroup.add(mesh)
        topHeight = Math.max(topHeight, st.d)
      })
      labelY = topHeight + 0.42
    }

    const label = makeZoneLabel(zoneLabelText(zone), ZONE_LABEL_HEX[zone.kind] ?? '#f59e0b')
    label.position.set(zx, labelY, zz)
    terrainGroup.add(label)
  }

  // 前向障碍物柱（位置由 applyLivePose 按机器人位姿更新）+ 地面脉冲告警环
  obstacleMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.14, 0.46, 24),
    new THREE.MeshStandardMaterial({
      color: 0xef4444, emissive: 0x7f1d1d, emissiveIntensity: 0.55, roughness: 0.35, metalness: 0.2,
    }),
  )
  obstacleMesh.position.set(1.2, 0.23, 0)
  obstacleMesh.castShadow = true
  obstacleMesh.visible = false
  obstacleRingMat = new THREE.MeshBasicMaterial({
    color: 0xf87171, transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide,
  })
  obstacleRing = new THREE.Mesh(new THREE.RingGeometry(0.185, 0.215, 48), obstacleRingMat)
  obstacleRing.rotation.x = -Math.PI / 2
  obstacleRing.position.y = -0.222
  obstacleMesh.add(obstacleRing)
  terrainGroup.add(obstacleMesh)
}

function buildRobotDog() {
  if (!scene) return
  removeRobotDog()
  const model = currentModel.value
  const isWheeled = model === 'unitree_go2_w'
  const isEdu = model === 'go2_edu'
  const isGeneric = model === 'generic_quadruped'

  const root = new THREE.Group()
  const tilt = new THREE.Group()
  tilt.position.y = isWheeled ? STAND_HEIGHT_WHEELED : STAND_HEIGHT_LEGGED
  root.add(tilt)

  // ---------- 材质：银白外壳 / 碳黑结构 / 金属关节 / 青色状态灯 ----------
  const shellColor = isGeneric ? 0x8a94a3 : isEdu ? 0xeef3f9 : 0xf3f6fa
  const accentColor = isWheeled ? 0x06b6d4 : isEdu ? 0x0ea5e9 : 0x38bdf8
  const shellMat = new THREE.MeshStandardMaterial({ color: shellColor, roughness: 0.24, metalness: 0.42 })
  const silverMat = new THREE.MeshStandardMaterial({ color: 0xc4cedb, roughness: 0.22, metalness: 0.78 })
  const graphiteMat = new THREE.MeshStandardMaterial({ color: 0x161b23, roughness: 0.46, metalness: 0.4 })
  const darkMetalMat = new THREE.MeshStandardMaterial({ color: 0x262d38, roughness: 0.3, metalness: 0.78 })
  const accentMat = new THREE.MeshStandardMaterial({
    color: accentColor,
    emissive: accentColor,
    emissiveIntensity: 0.32,
    roughness: 0.25,
    metalness: 0.55,
  })
  const rubberMat = new THREE.MeshStandardMaterial({ color: 0x0b0f16, roughness: 0.92, metalness: 0.04 })
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x020617, roughness: 0.06, metalness: 0.9 })
  const lensMat = new THREE.MeshStandardMaterial({
    color: 0x0ea5e9,
    emissive: 0x0369a1,
    emissiveIntensity: 0.75,
    roughness: 0.12,
    metalness: 0.35,
  })

  const addBox = (
    parent: THREE.Object3D, w: number, h: number, d: number, radius: number,
    mat: THREE.Material, x: number, y: number, z: number, cast = true,
  ) => {
    const r = Math.max(0.002, Math.min(radius, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001))
    const mesh = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 4, r), mat)
    mesh.position.set(x, y, z)
    mesh.castShadow = cast
    mesh.receiveShadow = cast
    parent.add(mesh)
    return mesh
  }

  // ---------- 1. 流线型主躯干（银白上壳 + 碳黑底盘电池舱） ----------
  addBox(tilt, 0.55, 0.155, 0.205, 0.06, shellMat, -0.015, 0.005, 0)
  const chest = addBox(tilt, 0.14, 0.13, 0.19, 0.045, shellMat, 0.235, 0.0, 0)
  chest.rotation.z = -0.16
  // 腹部高能电池舱与底部检修盖
  addBox(tilt, 0.44, 0.068, 0.17, 0.024, graphiteMat, -0.005, -0.082, 0)
  addBox(tilt, 0.16, 0.02, 0.14, 0.008, darkMetalMat, 0.14, -0.118, 0)
  // 顶部碳纤维脊背与防滑散热槽
  addBox(tilt, 0.34, 0.024, 0.125, 0.01, graphiteMat, -0.035, 0.086, 0)
  for (let i = 0; i < 4; i++) {
    addBox(tilt, 0.13, 0.006, 0.018, 0.002, darkMetalMat, -0.075 + i * 0.05, 0.099, 0, false)
  }
  // 两侧护板、散热格栅与状态装饰条
  for (const side of [-1, 1]) {
    addBox(tilt, 0.30, 0.075, 0.014, 0.006, graphiteMat, 0.0, 0.005, side * 0.106)
    for (let i = 0; i < 4; i++) {
      addBox(tilt, 0.012, 0.034, 0.008, 0.003, darkMetalMat, -0.09 + i * 0.04, 0.0, side * 0.115, false)
    }
    addBox(tilt, 0.23, 0.009, 0.008, 0.003, accentMat, 0.015, 0.036, side * 0.115, false)
  }
  // 尾部护杠提手
  const handleBar = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.135, 14), darkMetalMat)
  handleBar.rotation.x = Math.PI / 2
  handleBar.position.set(-0.268, 0.105, 0)
  tilt.add(handleBar)
  for (const side of [-1, 1]) {
    addBox(tilt, 0.03, 0.03, 0.022, 0.008, darkMetalMat, -0.25, 0.092, side * 0.055)
  }

  // ---------- 2. 头部：光学面罩 + 双目相机 + LED 状态灯带 + 4D LiDAR ----------
  const headGroup = new THREE.Group()
  headGroup.position.set(0.292, 0.004, 0)
  tilt.add(headGroup)
  addBox(headGroup, 0.05, 0.115, 0.175, 0.02, graphiteMat, -0.02, 0, 0)
  const headShell = addBox(headGroup, 0.125, 0.125, 0.17, 0.046, shellMat, 0.025, 0.0, 0)
  headShell.rotation.z = -0.10
  const visor = addBox(headGroup, 0.03, 0.092, 0.148, 0.012, glassMat, 0.086, 0.0, 0, false)
  visor.rotation.z = -0.10
  for (const side of [-1, 1]) {
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.0205, 0.0205, 0.01, 20), silverMat)
    ring.rotation.z = Math.PI / 2
    ring.position.set(0.101, 0.014, side * 0.044)
    headGroup.add(ring)
    const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.0145, 0.0145, 0.014, 20), lensMat)
    lens.rotation.z = Math.PI / 2
    lens.position.set(0.106, 0.014, side * 0.044)
    headGroup.add(lens)
  }
  ledBarMat = new THREE.MeshStandardMaterial({
    color: 0x10b981, emissive: 0x10b981, emissiveIntensity: 1.5, roughness: 0.18,
  })
  const ledBar = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.016, 0.108), ledBarMat)
  ledBar.position.set(0.104, -0.026, 0)
  headGroup.add(ledBar)
  // 头顶 4D LiDAR 穹顶与旋转扫描光束
  const lidarBase = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.046, 0.014, 24), silverMat)
  lidarBase.position.set(0.022, 0.073, 0)
  headGroup.add(lidarBase)
  const lidarDome = new THREE.Mesh(
    new THREE.SphereGeometry(0.038, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2),
    glassMat,
  )
  lidarDome.position.set(0.022, 0.073, 0)
  headGroup.add(lidarDome)
  const lidarBand = new THREE.Mesh(new THREE.TorusGeometry(0.040, 0.004, 10, 28), accentMat)
  lidarBand.rotation.x = Math.PI / 2
  lidarBand.position.set(0.022, 0.078, 0)
  headGroup.add(lidarBand)
  lidarRotor = new THREE.Group()
  lidarRotor.position.set(0.022, 0.085, 0)
  // 细长渐变扫描光束（贴合雷达质感，替代原先粗圆锥）
  const beamGeo = new THREE.PlaneGeometry(0.66, 0.16)
  beamGeo.translate(0.33, 0, 0)
  const beam = new THREE.Mesh(
    beamGeo,
    new THREE.MeshBasicMaterial({
      map: makeBeamTexture(), color: accentColor, transparent: true, opacity: 0.85,
      side: THREE.DoubleSide, depthWrite: false,
    }),
  )
  beam.rotation.x = -Math.PI / 2
  lidarRotor.add(beam)
  headGroup.add(lidarRotor)

  // ---------- 3. Go2-Edu 科研版背部算力盒 + 多线雷达 + 双天线 ----------
  eduRack = new THREE.Group()
  eduRack.position.set(-0.02, 0.098, 0)
  addBox(eduRack, 0.16, 0.035, 0.125, 0.01, graphiteMat, -0.05, 0.018, 0)
  addBox(eduRack, 0.105, 0.045, 0.10, 0.012, silverMat, -0.06, 0.055, 0)
  const topLidar = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.04, 0.055, 24), graphiteMat)
  topLidar.position.set(0.07, 0.05, 0)
  eduRack.add(topLidar)
  const topBand = new THREE.Mesh(new THREE.CylinderGeometry(0.0405, 0.0405, 0.008, 24), accentMat)
  topBand.position.set(0.07, 0.062, 0)
  eduRack.add(topBand)
  for (const side of [-1, 1]) {
    const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.12, 8), darkMetalMat)
    ant.position.set(-0.135, 0.075, side * 0.05)
    eduRack.add(ant)
  }
  eduRack.visible = isEdu
  tilt.add(eduRack)

  // ---------- 4. 四足 / 轮足总成 ----------
  const legSpecs = [
    { key: 'front_left', x: 0.19, zSign: -1 },
    { key: 'front_right', x: 0.19, zSign: 1 },
    { key: 'rear_left', x: -0.185, zSign: -1 },
    { key: 'rear_right', x: -0.185, zSign: 1 },
  ]
  // 流线型锥度大腿装甲板
  const thighShape = new THREE.Shape()
  thighShape.moveTo(-0.042, 0.016)
  thighShape.quadraticCurveTo(0, 0.034, 0.042, 0.016)
  thighShape.quadraticCurveTo(0.036, -0.03, 0.030, -THIGH_LEN + 0.032)
  thighShape.quadraticCurveTo(0.026, -THIGH_LEN + 0.002, 0.0, -THIGH_LEN)
  thighShape.quadraticCurveTo(-0.026, -THIGH_LEN + 0.002, -0.030, -THIGH_LEN + 0.032)
  thighShape.quadraticCurveTo(-0.036, -0.03, -0.042, 0.016)
  const thighGeoShared = new THREE.ExtrudeGeometry(thighShape, {
    depth: 0.034, bevelEnabled: true, bevelThickness: 0.005, bevelSize: 0.004, bevelSegments: 2,
  })
  thighGeoShared.translate(0, 0, -0.017)

  const contactTex = makeContactMarkerTexture()
  const contactSize = isWheeled ? 0.30 : 0.14
  for (const spec of legSpecs) {
    const abdGroup = new THREE.Group()
    abdGroup.position.set(spec.x, -0.005, spec.zSign * 0.105)
    tilt.add(abdGroup)

    // 外展电机（绕 ROS X 轴）
    const abdMotor = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.082, 24), graphiteMat)
    abdMotor.rotation.z = Math.PI / 2
    abdMotor.castShadow = true
    abdGroup.add(abdMotor)
    const abdCap = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.088, 20), silverMat)
    abdCap.rotation.z = Math.PI / 2
    abdGroup.add(abdCap)

    const hipGroup = new THREE.Group()
    hipGroup.position.set(0, 0, spec.zSign * 0.06)
    abdGroup.add(hipGroup)

    // 髋关节电机鼓（外侧银盖 + 装饰环 + 轴心）
    const hipDrum = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.056, 28), graphiteMat)
    hipDrum.rotation.x = Math.PI / 2
    hipDrum.castShadow = true
    hipGroup.add(hipDrum)
    const hipCap = new THREE.Mesh(new THREE.CylinderGeometry(0.040, 0.040, 0.060, 24), silverMat)
    hipCap.rotation.x = Math.PI / 2
    hipGroup.add(hipCap)
    const hipAccent = new THREE.Mesh(new THREE.TorusGeometry(0.042, 0.004, 10, 30), accentMat)
    hipAccent.position.z = spec.zSign * 0.031
    hipGroup.add(hipAccent)
    const hipCore = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.064, 18), darkMetalMat)
    hipCore.rotation.x = Math.PI / 2
    hipGroup.add(hipCore)

    // 大腿装甲板 + 碳纤维加强筋
    const thigh = new THREE.Mesh(thighGeoShared, shellMat)
    thigh.castShadow = true
    hipGroup.add(thigh)
    addBox(hipGroup, 0.016, THIGH_LEN * 0.68, 0.042, 0.005, graphiteMat, 0, -THIGH_LEN * 0.47, 0)

    // 膝关节电机
    const kneeDrum = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.033, 0.054, 22), graphiteMat)
    kneeDrum.rotation.x = Math.PI / 2
    kneeDrum.position.set(0, -THIGH_LEN, 0)
    hipGroup.add(kneeDrum)
    const kneeCap = new THREE.Mesh(new THREE.CylinderGeometry(0.021, 0.021, 0.058, 18), silverMat)
    kneeCap.rotation.x = Math.PI / 2
    kneeCap.position.set(0, -THIGH_LEN, 0)
    hipGroup.add(kneeCap)

    const kneeGroup = new THREE.Group()
    kneeGroup.position.set(0, -THIGH_LEN, 0)
    hipGroup.add(kneeGroup)

    // 碳纤维小腿 + 银色护板
    const shin = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.013, SHIN_LEN, 16), graphiteMat)
    shin.position.set(0, -SHIN_LEN / 2, 0)
    shin.castShadow = true
    kneeGroup.add(shin)
    const shinBlade = addBox(kneeGroup, 0.020, SHIN_LEN * 0.52, 0.018, 0.005, silverMat, 0.012, -SHIN_LEN * 0.3, 0)
    shinBlade.rotation.z = 0.04

    let wheelGroup: THREE.Group | null = null
    if (isWheeled) {
      // Go2-W 轮足：双侧轮叉 + 橡胶胎 + 轮毂电机 + 胎面花纹
      for (const fz of [-1, 1]) {
        addBox(kneeGroup, 0.03, 0.066, 0.012, 0.005, silverMat, 0, -SHIN_LEN + 0.008, fz * 0.034)
      }
      wheelGroup = new THREE.Group()
      wheelGroup.position.set(0, -SHIN_LEN, 0)
      kneeGroup.add(wheelGroup)
      const tire = new THREE.Mesh(
        new THREE.TorusGeometry(WHEEL_RADIUS - 0.024, 0.024, 14, 36),
        rubberMat,
      )
      tire.castShadow = true
      wheelGroup.add(tire)
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.048, 0.05, 28), silverMat)
      hub.rotation.x = Math.PI / 2
      wheelGroup.add(hub)
      const hubCore = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.056, 20), darkMetalMat)
      hubCore.rotation.x = Math.PI / 2
      wheelGroup.add(hubCore)
      for (const fz of [-1, 1]) {
        const rimAccent = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.004, 10, 28), accentMat)
        rimAccent.position.z = fz * 0.027
        wheelGroup.add(rimAccent)
        for (let b = 0; b < 5; b++) {
          const ang = (b * Math.PI * 2) / 5
          const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.006, 10), darkMetalMat)
          bolt.rotation.x = Math.PI / 2
          bolt.position.set(Math.cos(ang) * 0.038, Math.sin(ang) * 0.038, fz * 0.028)
          wheelGroup.add(bolt)
        }
      }
      for (let tIdx = 0; tIdx < 14; tIdx++) {
        const ang = (tIdx * Math.PI * 2) / 14
        const lug = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.008, 0.05), darkMetalMat)
        lug.position.set(
          Math.cos(ang) * (WHEEL_RADIUS - 0.003),
          Math.sin(ang) * (WHEEL_RADIUS - 0.003),
          0,
        )
        lug.rotation.z = ang + Math.PI / 2
        wheelGroup.add(lug)
      }
    } else {
      // 足式：踝关节银色护套 + 橡胶防滑脚垫
      const ankle = new THREE.Mesh(new THREE.SphereGeometry(0.02, 16, 16), silverMat)
      ankle.position.set(0, -SHIN_LEN + 0.004, 0)
      kneeGroup.add(ankle)
      const paw = new THREE.Mesh(new THREE.SphereGeometry(0.027, 18, 16), rubberMat)
      paw.scale.set(1.18, 0.9, 1.06)
      paw.position.set(0, -SHIN_LEN, 0)
      paw.castShadow = true
      kneeGroup.add(paw)
      const toe = new THREE.Mesh(new THREE.TorusGeometry(0.019, 0.0035, 8, 22), accentMat)
      toe.rotation.x = Math.PI / 2
      toe.position.set(0, -SHIN_LEN - 0.016, 0)
      kneeGroup.add(toe)
    }

    const contactMat = new THREE.MeshBasicMaterial({
      map: contactTex, color: 0x22c55e, transparent: true, opacity: 0.92,
      depthWrite: false, side: THREE.DoubleSide,
    })
    const contactRing = new THREE.Mesh(new THREE.PlaneGeometry(contactSize, contactSize), contactMat)
    contactRing.rotation.x = -Math.PI / 2
    contactRing.position.set(spec.x, 0.014, spec.zSign * 0.165)
    root.add(contactRing)

    legRigs[spec.key] = { abduction: abdGroup, hip: hipGroup, knee: kneeGroup, wheelGroup, contactRing, contactMat }
  }

  // ---------- 5. 机载雷达 HUD：刻度底盘 + 旋转扫描扇面 + 扩散脉冲环 ----------
  const radarHex = isDark.value ? RADAR_COLOR_DARK : RADAR_COLOR_LIGHT
  radarGroup = new THREE.Group()
  radarGroup.position.y = 0.016
  root.add(radarGroup)

  radarDiscMat = new THREE.MeshBasicMaterial({
    map: makeRadarDiscTexture(), color: radarHex, transparent: true, opacity: 0.88,
    depthWrite: false, side: THREE.DoubleSide,
  })
  const radarDisc = new THREE.Mesh(new THREE.PlaneGeometry(RADAR_DIAMETER, RADAR_DIAMETER), radarDiscMat)
  radarDisc.rotation.x = -Math.PI / 2
  radarGroup.add(radarDisc)

  radarSweep = new THREE.Group()
  radarGroup.add(radarSweep)
  radarSweepMat = new THREE.MeshBasicMaterial({
    map: makeRadarSweepTexture(), color: radarHex, transparent: true, opacity: 0.62,
    depthWrite: false, side: THREE.DoubleSide,
  })
  const radarSweepMesh = new THREE.Mesh(new THREE.PlaneGeometry(RADAR_DIAMETER, RADAR_DIAMETER), radarSweepMat)
  radarSweepMesh.rotation.x = -Math.PI / 2
  radarSweepMesh.position.y = 0.004
  radarSweep.add(radarSweepMesh)

  radarPulseMat = new THREE.MeshBasicMaterial({
    color: radarHex, transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide,
  })
  radarPulse = new THREE.Mesh(new THREE.RingGeometry(0.962, 1.0, 72), radarPulseMat)
  radarPulse.rotation.x = -Math.PI / 2
  radarPulse.position.y = 0.008
  radarGroup.add(radarPulse)

  dogRoot = root
  bodyTiltGroup = tilt
  scene.add(root)
}

function removeRobotDog() {
  if (dogRoot) {
    scene?.remove(dogRoot)
    disposeObject(dogRoot)
    dogRoot = null
  }
  for (const key of Object.keys(legRigs)) delete legRigs[key]
  bodyTiltGroup = null
  lidarRotor = null
  ledBarMat = null
  eduRack = null
  radarGroup = null
  radarSweep = null
  radarDiscMat = null
  radarSweepMat = null
  radarPulse = null
  radarPulseMat = null
  lastFrameSec = 0
}

function updateTrail() {
  if (!scene) return
  const pts = props.snapshot?.trail ?? []
  const key = layers.trail
    ? `${pts.length}:${pts.length ? `${pts[0][0]},${pts[0][1]}:${pts[pts.length - 1][0]},${pts[pts.length - 1][1]}` : ''}`
    : 'off'
  if (key === lastTrailKey) return
  lastTrailKey = key
  if (trailLine) {
    scene.remove(trailLine)
    trailLine.geometry.dispose()
    ;(trailLine.material as THREE.Material).dispose()
    trailLine = null
  }
  if (!layers.trail || pts.length < 2) return
  // ROS(x, y) -> Three(x, -y)，与地形和机器人位姿保持同一坐标系
  const vectors = pts.map(([x, y]) => new THREE.Vector3(x, 0.04, -y))
  trailLine = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(vectors),
    new THREE.LineBasicMaterial({ color: 0x0ea5e9 }),
  )
  scene.add(trailLine)
}

function updateFootholds() {
  const legs = props.snapshot?.footholds?.legs ?? []
  const odom = props.snapshot?.odom
  const key = layers.footholds
    ? JSON.stringify([odom?.x ?? 0, odom?.y ?? 0, odom?.yaw ?? 0, legs])
    : 'off'
  if (key === lastFootholdKey) return
  lastFootholdKey = key
  disposeGroup(footholdGroup)
  if (!layers.footholds) return
  const ox = odom?.x ?? 0
  const oy = odom?.y ?? 0
  const yaw = odom?.yaw ?? 0
  const cos = Math.cos(yaw)
  const sin = Math.sin(yaw)
  for (const item of legs) {
    // 落足点为 base_footprint 系坐标，按机器人位姿（含偏航）旋转到 odom 世界系
    const wx = ox + cos * item.x - sin * item.y
    const wy = oy + sin * item.x + cos * item.y
    const marker = new THREE.Mesh(
      new THREE.CylinderGeometry(0.035, 0.035, 0.012, 16),
      new THREE.MeshBasicMaterial({
        color: item.safe ? 0x10b981 : 0xef4444,
        transparent: true,
        opacity: 0.78,
      }),
    )
    marker.position.set(wx, Math.max(0.02, item.z + 0.02), -wy)
    footholdGroup.add(marker)
  }
}

function applyLivePose(timeSec: number) {
  if (!dogRoot || !bodyTiltGroup) return
  const snap = props.snapshot
  const odom = snap?.odom
  const est = snap?.estimation
  const safety = snap?.safety
  const joints = snap?.joints ?? {}
  const contacts = snap?.contacts

  if (odom) {
    dogRoot.position.set(odom.x, Math.max(0, odom.z), -odom.y)
    dogRoot.rotation.y = odom.yaw
  } else {
    dogRoot.position.set(0, 0, 0)
    dogRoot.rotation.y = Math.sin(timeSec * 0.25) * 0.14
  }

  const dt = Math.min(0.05, Math.max(0, timeSec - lastFrameSec))
  lastFrameSec = timeSec
  const isWheeled = currentModel.value === 'unitree_go2_w'
  const standing = isWheeled ? STAND_HEIGHT_WHEELED : STAND_HEIGHT_LEGGED
  const baseHeight = snap?.robot?.state_name === 'LIE_DOWN' ? (isWheeled ? 0.25 : 0.21) : standing
  const rollRad = est ? THREE.MathUtils.degToRad(est.roll_deg) : 0
  const pitchRad = est ? THREE.MathUtils.degToRad(est.pitch_deg) : 0
  const breath = props.running ? 0 : Math.sin(timeSec * 2.2) * 0.006
  bodyTiltGroup.position.y = baseHeight + breath
  bodyTiltGroup.rotation.x = rollRad
  bodyTiltGroup.rotation.z = -pitchRad

  const hasJoints = Object.keys(joints).length >= 12
  const wheelOmega = isWheeled
    ? (odom
      ? ((odom.linear_x ?? 0) / WHEEL_RADIUS)
      : 0.85)
    : 0

  for (const key of LEG_KEYS) {
    const rig = legRigs[key]
    if (!rig) continue
    const abd = hasJoints ? (joints[`${key}_hip_abduction`] ?? 0) : 0
    // 宇树 Go2 真实膝盖向后 (<) 姿态：大腿后摆负角度，小腿前收正角度
    const hip = hasJoints ? (joints[`${key}_hip_flexion`] ?? HIP_DEFAULT) : HIP_DEFAULT + breath * 1.6
    const knee = hasJoints ? (joints[`${key}_knee`] ?? KNEE_DEFAULT) : KNEE_DEFAULT - breath * 3.2
    rig.abduction.rotation.x = abd
    rig.hip.rotation.z = -hip
    rig.knee.rotation.z = -knee

    if (rig.wheelGroup && Math.abs(wheelOmega) > 0.001) {
      rig.wheelGroup.rotation.z -= wheelOmega * dt
    }

    const isContact = contacts ? Boolean((contacts as unknown as Record<string, unknown>)[key]) : true
    rig.contactRing.visible = isContact
    rig.contactMat.color.setHex(isContact ? 0x22c55e : 0xf59e0b)
  }

  const modeName = safety?.mode_name ?? 'READY'
  const statusHex = modeName === 'SAFE_STOP' ? 0xef4444 : modeName === 'WARNING' ? 0xf59e0b : 0x10b981
  const radarHex = modeName === 'SAFE_STOP'
    ? 0xef4444
    : modeName === 'WARNING'
      ? 0xf59e0b
      : (isDark.value ? RADAR_COLOR_DARK : RADAR_COLOR_LIGHT)
  if (ledBarMat) {
    ledBarMat.color.setHex(statusHex)
    ledBarMat.emissive.setHex(statusHex)
  }
  if (radarDiscMat) radarDiscMat.color.setHex(radarHex)
  if (radarSweepMat) radarSweepMat.color.setHex(radarHex)
  if (radarSweep) radarSweep.rotation.y = timeSec * 1.9
  if (radarPulse && radarPulseMat) {
    const phase = (timeSec % 2.6) / 2.6
    const scale = 0.18 + phase * 0.86
    radarPulse.scale.set(scale, scale, 1)
    radarPulseMat.color.setHex(radarHex)
    radarPulseMat.opacity = 0.5 * (1 - phase) * (1 - phase)
  }
  if (eduRack) eduRack.visible = currentModel.value === 'go2_edu'
  if (lidarRotor) lidarRotor.rotation.y = timeSec * 4.2
  if (obstacleMesh) {
    const obsDist = snap?.obstacle_x ?? 0
    const showObs = Boolean(props.running && obsDist > 0.15 && obsDist < 2.5)
    obstacleMesh.visible = showObs
    if (showObs) {
      const yaw = dogRoot.rotation.y
      obstacleMesh.position.set(
        dogRoot.position.x + Math.cos(yaw) * obsDist,
        0.23,
        dogRoot.position.z - Math.sin(yaw) * obsDist,
      )
    }
  }
  if (obstacleRing && obstacleRingMat) {
    const p = 0.5 + 0.5 * Math.sin(timeSec * 5.2)
    const s = 1 + 0.16 * p
    obstacleRing.scale.set(s, s, 1)
    obstacleRingMat.opacity = 0.35 + 0.45 * p
  }
}

function resetCamera() {
  const ty = targetHeight()
  const target = dogRoot
    ? dogRoot.position.clone().add(new THREE.Vector3(0, ty, 0))
    : new THREE.Vector3(0, ty, 0)
  if (persp && orbit) {
    persp.position.set(target.x + 1.9, target.y + 1.15, target.z + 1.9)
    orbit.target.copy(target)
    orbit.update()
  }
  if (ortho && pan) {
    ortho.up.set(0, 0, -1)
    ortho.position.set(target.x, 14, target.z)
    ortho.zoom = 1.15
    ortho.updateProjectionMatrix()
    pan.target.set(target.x, 0, target.z)
    pan.update()
  }
}

function zoom(factor: number) {
  if (mode.value === 'top' && ortho) {
    ortho.zoom = THREE.MathUtils.clamp(ortho.zoom * factor, 0.4, 5.0)
    ortho.updateProjectionMatrix()
  } else if (persp && orbit) {
    const delta = persp.position.clone().sub(orbit.target).multiplyScalar(1 / factor)
    if (delta.length() > 0.7 && delta.length() < 22) {
      persp.position.copy(orbit.target).add(delta)
      orbit.update()
    }
  }
}

function setMode(next: ViewMode) {
  mode.value = next
  if (orbit) orbit.enabled = next !== 'top'
  if (pan) pan.enabled = next === 'top'
  if (next === 'top') resetCamera()
}

function toggleExpand() {
  expanded.value = !expanded.value
  void nextTick(handleResize)
}

function handleResize() {
  if (!host.value || !renderer || !persp || !ortho) return
  const w = Math.max(240, host.value.clientWidth)
  const h = Math.max(240, host.value.clientHeight)
  renderer.setSize(w, h)
  persp.aspect = w / h
  persp.updateProjectionMatrix()
  const aspect = w / h
  ortho.left = -ORTHO_HALF * aspect
  ortho.right = ORTHO_HALF * aspect
  ortho.top = ORTHO_HALF
  ortho.bottom = -ORTHO_HALF
  ortho.updateProjectionMatrix()
}

function initScene() {
  if (!host.value) return
  // 重置跨挂载复用的模块级状态（离开页面后重新进入时，避免沿用旧跟随目标/缓存键）
  hasFollow = false
  lastTrailKey = ''
  lastFootholdKey = ''
  lastFrameSec = 0
  followTarget.set(0, 0.34, 0)
  scene = new THREE.Scene()
  scene.background = new THREE.Color(isDark.value ? 0x0b1220 : 0xeef4fb)
  scene.fog = new THREE.Fog(isDark.value ? 0x0b1220 : 0xeef4fb, 14, 34)

  const w = Math.max(320, host.value.clientWidth)
  const h = Math.max(320, host.value.clientHeight)

  persp = new THREE.PerspectiveCamera(44, w / h, 0.05, 80)
  // 显式指定 Y 轴朝上（不能依赖全局 THREE.Object3D.DEFAULT_UP，其他模块可能修改它）
  persp.up.set(0, 1, 0)
  persp.position.set(2.0, 1.45, 2.0)

  const aspect = w / h
  ortho = new THREE.OrthographicCamera(-ORTHO_HALF * aspect, ORTHO_HALF * aspect, ORTHO_HALF, -ORTHO_HALF, 0.1, 50)
  ortho.up.set(0, 0, -1)
  ortho.position.set(0, 14, 0)
  ortho.lookAt(0, 0, 0)

  renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  host.value.appendChild(renderer.domElement)

  orbit = new OrbitControls(persp, renderer.domElement)
  orbit.enableDamping = true
  orbit.dampingFactor = 0.08
  orbit.minPolarAngle = 0.08
  orbit.maxPolarAngle = Math.PI / 2 - 0.08
  orbit.minDistance = 0.9
  orbit.maxDistance = 18
  orbit.target.set(0, targetHeight(), 0)

  pan = new OrbitControls(ortho, renderer.domElement)
  pan.enableRotate = false
  pan.screenSpacePanning = true
  pan.enableDamping = true
  pan.mouseButtons = {
    LEFT: THREE.MOUSE.PAN,
    MIDDLE: THREE.MOUSE.DOLLY,
    RIGHT: THREE.MOUSE.PAN,
  }
  pan.enabled = false

  scene.add(new THREE.HemisphereLight(0xf8fafc, 0x334155, 0.95))
  const sun = new THREE.DirectionalLight(0xffffff, 1.25)
  sun.position.set(6, 11, 7)
  sun.castShadow = true
  sun.shadow.mapSize.set(1024, 1024)
  sun.shadow.camera.near = 1
  sun.shadow.camera.far = 28
  sun.shadow.camera.left = -7
  sun.shadow.camera.right = 7
  sun.shadow.camera.top = 7
  sun.shadow.camera.bottom = -7
  scene.add(sun)

  gridHelper = new THREE.GridHelper(10, 20, 0x64748b, 0x94a3b8)
  gridHelper.position.y = 0.005
  ;(gridHelper.material as THREE.Material).opacity = 0.28
  ;(gridHelper.material as THREE.Material).transparent = true
  scene.add(gridHelper)

  lastLayoutSig = JSON.stringify(props.snapshot?.layout ?? null)
  buildTerrainLab()
  scene.add(terrainGroup)
  scene.add(footholdGroup)
  buildRobotDog()
  resetCamera()

  resizeObs = new ResizeObserver(() => handleResize())
  resizeObs.observe(host.value)

  const clock = new THREE.Clock()
  const animate = () => {
    raf = requestAnimationFrame(animate)
    const elapsed = clock.getElapsedTime()
    applyLivePose(elapsed)
    terrainGroup.visible = layers.terrain
    footholdGroup.visible = layers.footholds
    if (gridHelper) gridHelper.visible = layers.grid

    if (mode.value === 'follow' && dogRoot && orbit && persp) {
      const target = dogRoot.position.clone().add(new THREE.Vector3(0, targetHeight(), 0))
      if (hasFollow) {
        const delta = target.clone().sub(followTarget)
        persp.position.add(delta)
        orbit.target.add(delta)
      }
      followTarget.copy(target)
      hasFollow = true
      orbit.update()
    } else if (mode.value === 'free' && orbit) {
      hasFollow = false
      orbit.update()
    } else if (mode.value === 'top' && pan) {
      hasFollow = false
      pan.update()
    }

    if (renderer && scene && persp && ortho) {
      renderer.render(scene, mode.value === 'top' ? ortho : persp)
    }
  }
  animate()
}

watch(() => props.snapshot, () => {
  updateTrail()
  updateFootholds()
  const sig = JSON.stringify(props.snapshot?.layout ?? null)
  if (scene && sig !== lastLayoutSig) {
    lastLayoutSig = sig
    buildTerrainLab()
  }
})
watch(() => layers.trail, () => updateTrail())
watch(() => layers.footholds, () => updateFootholds())

watch(isDark, (dark) => {
  if (!scene) return
  const bg = dark ? 0x0b1220 : 0xeef4fb
  scene.background = new THREE.Color(bg)
  scene.fog = new THREE.Fog(bg, 14, 34)
  buildTerrainLab()
})

watch(currentModel, () => {
  if (!scene) return
  buildRobotDog()
  hasFollow = false
})

onMounted(() => initScene())

onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  resizeObs?.disconnect()
  resizeObs = null
  removeRobotDog()
  disposeGroup(terrainGroup)
  disposeGroup(footholdGroup)
  obstacleMesh = null
  obstacleRing = null
  obstacleRingMat = null
  if (trailLine) {
    trailLine.geometry.dispose()
    ;(trailLine.material as THREE.Material).dispose()
    trailLine = null
  }
  gridHelper = null
  orbit?.dispose()
  pan?.dispose()
  orbit = null
  pan = null
  renderer?.dispose()
  renderer?.domElement.remove()
  renderer = null
  scene = null
  persp = null
  ortho = null
  hasFollow = false
  lastTrailKey = ''
  lastFootholdKey = ''
})
</script>

<template>
  <section class="qp-stage glass" :class="{ expanded }">
    <header class="qp-stage-head">
      <div class="qp-stage-title">
        <i class="qp-tick" />
        <span class="qp-stage-name">{{ t('scene3d.title') }}</span>
        <el-tag size="small" :type="running ? 'success' : 'info'" effect="plain">
          {{ running ? t('scene3d.liveBadge') : t('scene3d.previewBadge') }}
        </el-tag>
        <el-tag v-if="activeFaultText" size="small" type="danger" effect="dark">
          {{ activeFaultText }}
        </el-tag>
      </div>
      <div class="qp-stage-actions">
        <button type="button" class="qp-icon-btn" :title="t('scene3d.zoomIn')" @click="zoom(1.2)">
          <el-icon :size="15"><ZoomIn /></el-icon>
        </button>
        <button type="button" class="qp-icon-btn" :title="t('scene3d.zoomOut')" @click="zoom(0.83)">
          <el-icon :size="15"><ZoomOut /></el-icon>
        </button>
        <button type="button" class="qp-icon-btn" :title="t('scene3d.resetView')" @click="resetCamera">
          <el-icon :size="15"><Aim /></el-icon>
        </button>
        <button
          type="button"
          class="qp-icon-btn"
          :title="expanded ? t('scene3d.restore') : t('scene3d.expand')"
          @click="toggleExpand"
        >
          <el-icon :size="15">
            <ScaleToOriginal v-if="expanded" />
            <FullScreen v-else />
          </el-icon>
        </button>
      </div>
    </header>

    <div class="qp-stage-subbar">
      <div class="qp-seg" role="group">
        <button
          v-for="m in MODES" :key="m.id" type="button"
          :class="{ active: mode === m.id }" :aria-pressed="mode === m.id" @click="setMode(m.id)"
        >
          <el-icon :size="13"><component :is="m.icon" /></el-icon>
          <span>{{ t(m.labelKey) }}</span>
        </button>
      </div>
      <div class="qp-seg qp-seg-layers" role="group">
        <button
          v-for="l in LAYERS" :key="l.id" type="button"
          :class="{ active: layers[l.id] }" :aria-pressed="layers[l.id]" @click="layers[l.id] = !layers[l.id]"
        >
          <el-icon :size="13"><component :is="l.icon" /></el-icon>
          <span>{{ t(l.labelKey) }}</span>
        </button>
      </div>
    </div>

    <div
      ref="host"
      class="qp-canvas-host"
      :style="{ minHeight: expanded ? 'calc(100vh - 132px)' : `${height}px` }"
    />

    <div class="qp-coord-hint">{{ t('scene3d.coordHint') }}</div>

    <div v-if="!running" class="qp-idle-banner">
      {{ t('scene3d.idleHint') }}
    </div>
  </section>
</template>

<style scoped>
.qp-stage {
  position: relative;
  min-width: 0;
  border-radius: var(--radius);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.qp-stage.expanded {
  position: fixed;
  inset: 18px;
  z-index: 2000;
  background: var(--page);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.42);
}

.qp-stage-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 12px 16px 8px;
}

.qp-stage-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--ink);
}

.qp-tick {
  width: 3px;
  height: 14px;
  border-radius: 2px;
  background: var(--accent-grad);
  box-shadow: 0 0 8px rgba(var(--accent-rgb), 0.55);
  flex-shrink: 0;
}

.qp-stage-name {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.qp-stage-actions {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
}

.qp-icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  padding: 0;
  border: none;
  border-radius: 8px;
  background: rgba(var(--tint-rgb), 0.06);
  color: var(--ink-2);
  cursor: pointer;
  transition: color 0.16s, background 0.16s;
}

.qp-icon-btn:hover {
  color: var(--accent);
  background: rgba(var(--accent-rgb), 0.14);
}

.qp-icon-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}

.qp-stage-subbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 0 16px 10px;
  border-bottom: 1px solid var(--hairline);
}

.qp-seg {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 3px;
  border-radius: 10px;
  background: rgba(var(--tint-rgb), 0.055);
  box-shadow: inset 0 0 0 1px var(--hairline);
}

.qp-seg button {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  border: none;
  background: transparent;
  color: var(--ink-2);
  font-size: 11.5px;
  font-weight: 500;
  line-height: 1;
  padding: 5px 10px 5px 8px;
  border-radius: 7px;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.16s, color 0.16s, box-shadow 0.16s;
}

.qp-seg button .el-icon {
  opacity: 0.78;
  transition: opacity 0.16s, color 0.16s;
}

.qp-seg button:hover {
  color: var(--ink);
  background: rgba(var(--accent-rgb), 0.09);
}

.qp-seg button:hover .el-icon {
  opacity: 1;
}

.qp-seg button:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}

.qp-seg button.active {
  color: color-mix(in srgb, var(--accent) 72%, var(--ink));
  font-weight: 600;
  background: linear-gradient(135deg, rgba(var(--accent-rgb), 0.2), rgba(var(--accent-rgb), 0.07));
  box-shadow: inset 0 0 0 1px rgba(var(--accent-rgb), 0.4), 0 2px 10px -4px rgba(var(--accent-rgb), 0.55);
}

.qp-seg button.active .el-icon {
  opacity: 1;
  color: var(--accent);
}

.qp-canvas-host {
  width: 100%;
  position: relative;
  flex: 1 1 auto;
}

.qp-canvas-host :deep(canvas) {
  position: absolute;
  top: 0;
  left: 0;
  display: block;
}

.qp-coord-hint {
  position: absolute;
  top: 92px;
  left: 14px;
  padding: 3px 9px;
  border-radius: 7px;
  font-size: 11px;
  line-height: 1.4;
  color: var(--ink-2);
  background: rgba(var(--paper-rgb), 0.72);
  box-shadow: inset 0 0 0 1px var(--hairline);
  backdrop-filter: blur(6px);
  pointer-events: none;
}

.qp-idle-banner {
  position: absolute;
  left: 14px;
  right: 14px;
  bottom: 12px;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12px;
  line-height: 1.45;
  background: rgba(15, 23, 42, 0.78);
  color: #f8fafc;
  backdrop-filter: blur(8px);
  pointer-events: none;
}
</style>
