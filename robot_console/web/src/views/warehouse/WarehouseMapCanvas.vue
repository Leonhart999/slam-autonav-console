<!-- 仓储移动机器人 3D 写实态势画布（Three.js）：环氧地坪与黄色通道标线、外墙、6 组立体货架托盘、5 个功能作业站、
     动态叉车/行人 3D 模型、AMR 3D 实车模型（差速轮/旋转雷达/车灯/状态光环）、里程计漂移幽灵对比、激光回波与规划路径；
     支持跟随/自由/俯视视角、图层开关、缩放、复位与放大/恢复选框 -->
<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { Line2 } from 'three/examples/jsm/lines/Line2.js'
import { LineGeometry } from 'three/examples/jsm/lines/LineGeometry.js'
import { LineMaterial } from 'three/examples/jsm/lines/LineMaterial.js'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import { warehouseMessages } from '@/warehouse/messages'
import type { WarehouseMapLayout, WarehouseMapSnapshot, WarehouseStation } from '@/warehouse/types'
import { isDark } from '@/theme'

type ViewMode = 'follow' | 'free' | 'top'
type LayerKey = 'scan' | 'path' | 'trail' | 'odom' | 'grid'

const props = withDefaults(defineProps<{
  layout?: WarehouseMapLayout | null
  snapshot?: WarehouseMapSnapshot | null
  height?: number
  running?: boolean
}>(), {
  layout: null,
  snapshot: null,
  height: 440,
  running: false,
})

const { t, te } = useI18n({ useScope: 'local', messages: warehouseMessages })

const host = ref<HTMLDivElement | null>(null)
const expanded = ref(false)
const mode = ref<ViewMode>('free')
const layers = reactive<Record<LayerKey, boolean>>({
  scan: true,
  path: true,
  trail: true,
  odom: true,
  grid: true,
})

const MODES: { id: ViewMode; labelKey: string }[] = [
  { id: 'follow', labelKey: 'map.viewFollow' },
  { id: 'free', labelKey: 'map.viewFree' },
  { id: 'top', labelKey: 'map.viewTop' },
]
const LAYERS: { id: LayerKey; labelKey: string }[] = [
  { id: 'scan', labelKey: 'map.layerScan' },
  { id: 'path', labelKey: 'map.layerPath' },
  { id: 'trail', labelKey: 'map.layerTrail' },
  { id: 'odom', labelKey: 'map.layerOdom' },
  { id: 'grid', labelKey: 'map.layerGrid' },
]

const DEFAULT_LAYOUT: WarehouseMapLayout = {
  origin_x: -6.0, origin_y: -4.0, width: 12.0, height: 8.0, resolution: 0.05,
  shelves: [
    { id: 'S1', x: -2.35, y: -1.90, width: 3.10, height: 0.55 },
    { id: 'S2', x: 2.35, y: -1.90, width: 3.10, height: 0.55 },
    { id: 'S3', x: -2.35, y: 0.00, width: 3.10, height: 0.55 },
    { id: 'S4', x: 2.35, y: 0.00, width: 3.10, height: 0.55 },
    { id: 'S5', x: -2.35, y: 1.90, width: 3.10, height: 0.55 },
    { id: 'S6', x: 2.35, y: 1.90, width: 3.10, height: 0.55 },
  ],
  stations: [
    { id: 'C01', kind: 'charger', name: '充电区 C01', x: -5.0, y: -3.1 },
    { id: 'R01', kind: 'receiving', name: '收货区 R01', x: -4.8, y: 3.1 },
    { id: 'P01', kind: 'pickup', name: '拣选位 P01', x: -4.7, y: 0.95 },
    { id: 'S01', kind: 'dropoff', name: '发货区 S01', x: 4.8, y: 3.1 },
    { id: 'B01', kind: 'buffer', name: '缓存区 B01', x: 4.8, y: -3.1 },
  ],
  scenario_obstacles: {
    aisle_blocked: [{ x: -2.35, y: 0.95, width: 0.60, height: 1.05 }],
    station_occupied: [{ x: 4.8, y: 3.1, width: 0.80, height: 0.80 }],
  },
}

const mapLayout = computed(() => props.layout ?? DEFAULT_LAYOUT)
const layoutKey = computed(() => JSON.stringify(mapLayout.value))

const activePose = computed(() => props.snapshot?.ground_truth ?? props.snapshot?.odom ?? null)
const hasLiveData = computed(() => !!(props.snapshot?.ground_truth || props.snapshot?.odom))

const driftDist = computed(() => {
  const o = props.snapshot?.odom
  const g = props.snapshot?.ground_truth
  if (!o || !g) return 0
  return Math.hypot(o.x - g.x, o.y - g.y)
})

const activeFaultLabel = computed(() => {
  const f = props.snapshot?.fault
  if (!f?.active || !f.fault_type || f.fault_type === 'none') return ''
  const key = `common.faultType.${f.fault_type}`
  return te(key) ? t(key) : f.fault_type
})

const STATION_STYLES: Record<string, { hex: number; tag: string }> = {
  charger: { hex: 0x10b981, tag: '⚡' },
  receiving: { hex: 0x3b82f6, tag: 'IN' },
  pickup: { hex: 0x0ea5e9, tag: 'PK' },
  dropoff: { hex: 0xf59e0b, tag: 'OUT' },
  buffer: { hex: 0x8b5cf6, tag: 'BUF' },
}
const CRATE_COLORS = [0xd99b52, 0xc78541, 0xe0a963, 0xb87636, 0xcfa05c]

let renderer: THREE.WebGLRenderer | null = null
let scene: THREE.Scene | null = null
let persp: THREE.PerspectiveCamera | null = null
let ortho: THREE.OrthographicCamera | null = null
let orbit: OrbitControls | null = null
let pan: OrbitControls | null = null
let sunLight: THREE.DirectionalLight | null = null
let raf = 0
let resizeObs: ResizeObserver | null = null
const ORTHO_HALF = 12
const RACK_H = 2.3

// 场景分组与动态对象
const envGroup = new THREE.Group()
const obstacleGroup = new THREE.Group()
const actorGroup = new THREE.Group()
let gridHelper: THREE.GridHelper | null = null
let trailLine: Line2 | null = null
let globalPathLine: Line2 | null = null
let localPathLine: Line2 | null = null
let scanPoints: THREE.Points | null = null
let scanRays: THREE.LineSegments | null = null
let robot: THREE.Group | null = null
let statusRing: THREE.Mesh | null = null
let lidarSweep: THREE.Group | null = null
let robotCargo: THREE.Mesh | null = null
let tailLight: THREE.Mesh | null = null
let robotWheels: THREE.Mesh[] = []
let odomGhost: THREE.Group | null = null
let driftLine: THREE.Line | null = null
let followTarget = new THREE.Vector3()
let hasFollowTarget = false
let lastScenarioObstacleKey: string | null = null

const chargerPulses: { mesh: THREE.Mesh; phase: number }[] = []
const haloRefs: { mesh: THREE.Mesh; phase: number }[] = []
const beacons: { mat: THREE.MeshBasicMaterial; phase: number }[] = []

function disposeMaterial(mat: THREE.Material) {
  const m = mat as THREE.MeshStandardMaterial
  if (m.map) m.map.dispose()
  mat.dispose()
}

function disposeObject(root: THREE.Object3D) {
  root.traverse((obj) => {
    if ((obj as THREE.Sprite).isSprite) {
      const mat = (obj as THREE.Sprite).material
      if (mat) disposeMaterial(mat)
      return
    }
    const mesh = obj as THREE.Mesh
    if (mesh.geometry) mesh.geometry.dispose()
    const mat = mesh.material as THREE.Material | THREE.Material[] | undefined
    if (Array.isArray(mat)) mat.forEach((m) => disposeMaterial(m))
    else if (mat) disposeMaterial(mat)
  })
}

function clearGroup(group: THREE.Group) {
  for (const child of [...group.children]) {
    group.remove(child)
    disposeObject(child)
  }
}

function warehouseCenterAndSpan() {
  const c = mapLayout.value
  const cx = c.origin_x + c.width / 2
  const cy = c.origin_y + c.height / 2
  return { cx, cy, w: c.width, h: c.height }
}

function drawRoundedRectPath(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  const rr = Math.min(r, w / 2, h / 2)
  ctx.beginPath()
  ctx.moveTo(x + rr, y)
  ctx.arcTo(x + w, y, x + w, y + h, rr)
  ctx.arcTo(x + w, y + h, x, y + h, rr)
  ctx.arcTo(x, y + h, x, y, rr)
  ctx.arcTo(x, y, x + w, y, rr)
  ctx.closePath()
}

/** 环氧地坪纹理：底色渐变、高光带、细腻噪点、1m 伸缩缝、黄色通道导向标线与周界警示线 */
function createEpoxyTexture(originX: number, originY: number, w: number, h: number, dark: boolean): THREE.CanvasTexture {
  const ppm = 64
  const cw = Math.max(64, Math.round(w * ppm))
  const ch = Math.max(64, Math.round(h * ppm))
  const cv = document.createElement('canvas')
  cv.width = cw
  cv.height = ch
  const ctx = cv.getContext('2d')!
  const X = (x: number) => (x - originX) * ppm
  const Y = (y: number) => ch - (y - originY) * ppm

  const base = ctx.createLinearGradient(0, 0, cw, ch)
  if (dark) {
    base.addColorStop(0, '#1b2a40')
    base.addColorStop(0.5, '#1e3048')
    base.addColorStop(1, '#162338')
  } else {
    base.addColorStop(0, '#e8eef5')
    base.addColorStop(0.5, '#dde7f0')
    base.addColorStop(1, '#d2dfec')
  }
  ctx.fillStyle = base
  ctx.fillRect(0, 0, cw, ch)

  // 环氧地坪斜向高光带
  ctx.save()
  ctx.globalAlpha = dark ? 0.05 : 0.12
  ctx.fillStyle = '#ffffff'
  for (let i = -ch; i < cw + ch; i += 150) {
    ctx.beginPath()
    ctx.moveTo(i, 0)
    ctx.lineTo(i + 60, 0)
    ctx.lineTo(i + 60 + ch * 0.55, ch)
    ctx.lineTo(i + ch * 0.55, ch)
    ctx.closePath()
    ctx.fill()
  }
  ctx.restore()

  // 确定性细颗粒噪点
  let seed = 20261221
  const rand = () => {
    seed = (seed * 16807) % 2147483647
    return (seed - 1) / 2147483646
  }
  for (let i = 0; i < 5600; i++) {
    ctx.fillStyle = rand() > 0.5
      ? (dark ? 'rgba(148,163,184,0.08)' : 'rgba(255,255,255,0.34)')
      : (dark ? 'rgba(2,6,23,0.18)' : 'rgba(100,116,139,0.10)')
    ctx.fillRect(rand() * cw, rand() * ch, 1 + rand() * 2, 1 + rand() * 2)
  }

  // 1m 地坪伸缩缝
  ctx.strokeStyle = dark ? 'rgba(148,163,184,0.16)' : 'rgba(71,85,105,0.16)'
  ctx.lineWidth = 1.5
  for (let gx = Math.ceil(originX); gx <= originX + w; gx += 1) {
    const px = X(gx)
    ctx.beginPath(); ctx.moveTo(px, 0); ctx.lineTo(px, ch); ctx.stroke()
  }
  for (let gy = Math.ceil(originY); gy <= originY + h; gy += 1) {
    const py = Y(gy)
    ctx.beginPath(); ctx.moveTo(0, py); ctx.lineTo(cw, py); ctx.stroke()
  }

  // 主通道黄色导向标线（虚线）
  ctx.strokeStyle = dark ? 'rgba(250,204,21,0.45)' : 'rgba(217,119,6,0.55)'
  ctx.lineWidth = 0.045 * ppm
  ctx.setLineDash([0.28 * ppm, 0.22 * ppm])
  const dash = (x1: number, y1: number, x2: number, y2: number) => {
    ctx.beginPath(); ctx.moveTo(X(x1), Y(y1)); ctx.lineTo(X(x2), Y(y2)); ctx.stroke()
  }
  dash(0, -3.6, 0, 3.6)
  for (const laneY of [-2.95, -0.95, 0.95, 2.95]) dash(-5.4, laneY, 5.4, laneY)
  ctx.setLineDash([])

  // 周界蓝色通道警示线
  ctx.strokeStyle = dark ? 'rgba(56,189,248,0.38)' : 'rgba(2,132,199,0.35)'
  ctx.lineWidth = 0.05 * ppm
  const inset = 0.16
  ctx.strokeRect(X(originX + inset), Y(originY + h - inset), (w - inset * 2) * ppm, (h - inset * 2) * ppm)

  const tex = new THREE.CanvasTexture(cv)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 8
  return tex
}

/** 斜纹警示栅栏纹理（巷道封锁 / 站点占用） */
function createHazardTexture(): THREE.CanvasTexture {
  const cv = document.createElement('canvas')
  cv.width = 256
  cv.height = 64
  const ctx = cv.getContext('2d')!
  ctx.fillStyle = '#f59e0b'
  ctx.fillRect(0, 0, 256, 64)
  ctx.fillStyle = '#111827'
  for (let x = -96; x < 256 + 96; x += 48) {
    ctx.beginPath()
    ctx.moveTo(x, 64)
    ctx.lineTo(x + 24, 64)
    ctx.lineTo(x + 88, 0)
    ctx.lineTo(x + 64, 0)
    ctx.closePath()
    ctx.fill()
  }
  const tex = new THREE.CanvasTexture(cv)
  tex.colorSpace = THREE.SRGBColorSpace
  return tex
}

/** 悬浮标签精灵（深色胶囊底 + 白色标题 + 可选副标题 + 强调色圆点） */
function createLabelSprite(title: string, subtitle: string, accent: string, scaleX: number): THREE.Sprite {
  const cv = document.createElement('canvas')
  cv.width = 256
  cv.height = 96
  const ctx = cv.getContext('2d')!
  ctx.clearRect(0, 0, 256, 96)
  ctx.fillStyle = 'rgba(15, 23, 42, 0.84)'
  drawRoundedRectPath(ctx, 4, 6, 248, 84, 22)
  ctx.fill()
  ctx.strokeStyle = 'rgba(148, 163, 184, 0.38)'
  ctx.lineWidth = 2
  ctx.stroke()
  ctx.fillStyle = accent
  ctx.beginPath()
  ctx.arc(34, subtitle ? 34 : 48, 9, 0, Math.PI * 2)
  ctx.fill()
  ctx.fillStyle = '#f8fafc'
  ctx.font = '700 30px ui-sans-serif, system-ui, sans-serif'
  ctx.textAlign = 'left'
  ctx.textBaseline = 'middle'
  ctx.fillText(title, 54, subtitle ? 35 : 49)
  if (subtitle) {
    ctx.fillStyle = '#94a3b8'
    ctx.font = '500 23px ui-sans-serif, system-ui, sans-serif'
    ctx.fillText(subtitle, 54, 68)
  }
  const tex = new THREE.CanvasTexture(cv)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 4
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })
  const sprite = new THREE.Sprite(mat)
  sprite.scale.set(scaleX, scaleX * 0.375, 1)
  return sprite
}

function makeBox(w: number, d: number, h: number, mat: THREE.Material, shadow = true): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, d, h), mat)
  mesh.castShadow = shadow
  mesh.receiveShadow = shadow
  return mesh
}

function roundedRectShape(w: number, h: number, r: number): THREE.Shape {
  const s = new THREE.Shape()
  const x = -w / 2
  const y = -h / 2
  s.moveTo(x + r, y)
  s.lineTo(x + w - r, y)
  s.quadraticCurveTo(x + w, y, x + w, y + r)
  s.lineTo(x + w, y + h - r)
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
  s.lineTo(x + r, y + h)
  s.quadraticCurveTo(x, y + h, x, y + h - r)
  s.lineTo(x, y + r)
  s.quadraticCurveTo(x, y, x + r, y)
  return s
}

/** 作业站 3D 道具（充电桩 / 收货托盘 / 拣选输送台 / 发货托盘 / 缓存货箱） */
function buildStationProp(st: WarehouseStation): THREE.Group {
  const g = new THREE.Group()
  const woodMat = new THREE.MeshStandardMaterial({ color: 0x92400e, roughness: 0.85 })
  const cartonA = new THREE.MeshStandardMaterial({ color: 0xd99b52, roughness: 0.85 })
  const cartonB = new THREE.MeshStandardMaterial({ color: 0xc78541, roughness: 0.85 })
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.6, metalness: 0.25 })

  if (st.kind === 'charger') {
    const pillar = makeBox(0.22, 0.34, 0.78, new THREE.MeshStandardMaterial({ color: 0x059669, roughness: 0.4, metalness: 0.2 }))
    pillar.position.set(-0.4, 0, 0.4)
    const screen = makeBox(0.03, 0.2, 0.24, new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.35 }))
    screen.position.set(-0.285, 0, 0.57)
    const led = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.16, 0.035), new THREE.MeshBasicMaterial({ color: 0x34d399 }))
    led.position.set(-0.285, 0, 0.36)
    g.add(pillar, screen, led)
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.24, 0.31, 36),
      new THREE.MeshBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0.6, side: THREE.DoubleSide, depthWrite: false }),
    )
    ring.position.set(0.1, 0, 0.03)
    g.add(ring)
    chargerPulses.push({ mesh: ring, phase: st.x * 1.7 + st.y })
  } else if (st.kind === 'pickup') {
    for (const [lx, ly] of [[-0.32, -0.17], [-0.32, 0.17], [0.32, -0.17], [0.32, 0.17]]) {
      const leg = makeBox(0.05, 0.05, 0.38, darkMat)
      leg.position.set(lx, ly, 0.19)
      g.add(leg)
    }
    const top = makeBox(0.84, 0.46, 0.08, new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.55, metalness: 0.3 }))
    top.position.set(0, 0, 0.42)
    const belt = makeBox(0.76, 0.36, 0.025, new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.5 }), false)
    belt.position.set(0, 0, 0.472)
    const parcel = makeBox(0.26, 0.24, 0.18, cartonA)
    parcel.position.set(0.14, 0, 0.575)
    g.add(top, belt, parcel)
  } else if (st.kind === 'buffer') {
    const crateA = makeBox(0.4, 0.36, 0.32, cartonA)
    crateA.position.set(-0.23, 0.06, 0.17)
    const crateB = makeBox(0.36, 0.34, 0.28, cartonB)
    crateB.position.set(0.2, -0.04, 0.15)
    const crateC = makeBox(0.28, 0.24, 0.2, cartonB)
    crateC.position.set(-0.23, 0.06, 0.43)
    g.add(crateA, crateB, crateC)
  } else {
    // receiving / dropoff：木托盘 + 纸箱垛
    const pallet = makeBox(0.7, 0.52, 0.08, woodMat)
    pallet.position.set(-0.08, -0.02, 0.06)
    const c1 = makeBox(0.4, 0.36, 0.3, cartonA)
    c1.position.set(-0.23, -0.02, 0.25)
    const c2 = makeBox(0.34, 0.32, 0.24, cartonB)
    c2.position.set(0.18, 0.0, 0.22)
    const c3 = makeBox(0.28, 0.26, 0.2, st.kind === 'dropoff' ? cartonB : cartonA)
    c3.position.set(-0.23, -0.02, 0.5)
    g.add(pallet, c1, c2, c3)
  }
  return g
}

/** 重建静态仓库环境：参考网格、地坪、通道标线、外墙、作业站、立体货架与托盘纸箱 */
function rebuildEnvironment() {
  if (!scene) return
  clearGroup(envGroup)
  chargerPulses.length = 0
  if (gridHelper) {
    scene.remove(gridHelper)
    gridHelper.geometry.dispose()
    disposeMaterial(gridHelper.material as THREE.Material)
    gridHelper = null
  }

  const c = mapLayout.value
  const { cx, cy, w, h } = warehouseCenterAndSpan()
  const dark = isDark.value

  if (sunLight) {
    sunLight.target.position.set(cx, cy, 0)
    sunLight.target.updateMatrixWorld()
  }

  // 1. 地面参考网格（延伸至仓库外围）
  const gridSize = Math.max(24, Math.ceil((Math.max(w, h) * 1.9 + 8) / 2) * 2)
  const majorColor = dark ? 0x334155 : 0x9db4cc
  const minorColor = dark ? 0x1e293b : 0xd5dfea
  gridHelper = new THREE.GridHelper(gridSize, gridSize, majorColor, minorColor)
  gridHelper.rotation.x = Math.PI / 2
  gridHelper.position.set(Math.round(cx), Math.round(cy), -0.03)
  const gm = gridHelper.material as THREE.LineBasicMaterial
  gm.transparent = true
  gm.opacity = dark ? 0.55 : 0.72
  gm.depthWrite = false
  gridHelper.visible = layers.grid
  scene.add(gridHelper)

  // 2. 仓库台基与环氧地坪
  const slab = makeBox(w + 0.36, h + 0.36, 0.14, new THREE.MeshStandardMaterial({ color: dark ? 0x1e293b : 0xcbd5e1, roughness: 0.9 }), false)
  slab.position.set(cx, cy, -0.082)
  slab.receiveShadow = true
  envGroup.add(slab)

  const floorTex = createEpoxyTexture(c.origin_x, c.origin_y, w, h, dark)
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.42, metalness: 0.08 }),
  )
  floor.position.set(cx, cy, 0.002)
  floor.receiveShadow = true
  envGroup.add(floor)

  // 3. 仓库外墙（低矮围护墙 + 压顶）
  const wallT = 0.09
  const wallH = 0.42
  const wallMat = new THREE.MeshStandardMaterial({ color: dark ? 0x334155 : 0x94a3b8, roughness: 0.75 })
  const capMat = new THREE.MeshStandardMaterial({ color: dark ? 0x475569 : 0xb8c4d4, roughness: 0.6 })
  for (const wy of [c.origin_y, c.origin_y + h]) {
    const wall = makeBox(w + wallT, wallT, wallH, wallMat)
    wall.position.set(cx, wy, wallH / 2)
    const cap = makeBox(w + wallT + 0.02, wallT + 0.02, 0.035, capMat)
    cap.position.set(cx, wy, wallH + 0.0175)
    envGroup.add(wall, cap)
  }
  for (const wx of [c.origin_x, c.origin_x + w]) {
    const wall = makeBox(wallT, h + wallT, wallH, wallMat)
    wall.position.set(wx, cy, wallH / 2)
    const cap = makeBox(wallT + 0.02, h + wallT + 0.02, 0.035, capMat)
    cap.position.set(wx, cy, wallH + 0.0175)
    envGroup.add(wall, cap)
  }

  // 4. 五大功能作业站（彩色地垫 + 3D 道具 + 悬浮标签）
  for (const st of c.stations) {
    const style = STATION_STYLES[st.kind] || STATION_STYLES.pickup
    const sg = new THREE.Group()
    sg.position.set(st.x, st.y, 0)
    const border = makeBox(1.19, 0.89, 0.012, new THREE.MeshBasicMaterial({ color: style.hex, transparent: true, opacity: 0.85 }), false)
    border.position.z = 0.008
    border.castShadow = false
    border.receiveShadow = false
    const pad = makeBox(1.1, 0.8, 0.014, new THREE.MeshStandardMaterial({ color: style.hex, transparent: true, opacity: 0.3, roughness: 0.6 }), false)
    pad.position.z = 0.017
    pad.castShadow = false
    pad.receiveShadow = false
    sg.add(border, pad)
    sg.add(buildStationProp(st))
    const accent = `#${style.hex.toString(16).padStart(6, '0')}`
    const label = createLabelSprite(`${style.tag} ${st.id}`, st.name.replace(` ${st.id}`, ''), accent, 1.55)
    label.position.set(0, 0, 1.55)
    sg.add(label)
    envGroup.add(sg)
  }

  // 5. 六组立体货架（钢架立柱 + 橙色横梁 + 托盘纸箱 + 标签）
  const uprightMat = new THREE.MeshStandardMaterial({ color: dark ? 0x3b4a61 : 0x64748b, roughness: 0.5, metalness: 0.45 })
  const beamMat = new THREE.MeshStandardMaterial({ color: 0xea580c, roughness: 0.5, metalness: 0.2 })
  const palletMat = new THREE.MeshStandardMaterial({ color: 0x92400e, roughness: 0.85 })
  const crateMats = CRATE_COLORS.map((cl) => new THREE.MeshStandardMaterial({ color: cl, roughness: 0.82 }))
  const deckLevels = [0.1, 0.86, 1.56]
  const beamLevels = [0.82, 1.52, 2.24]
  const bays = 4

  c.shelves.forEach((shelf, sIdx) => {
    const rack = new THREE.Group()
    rack.position.set(shelf.x, shelf.y, 0)
    const sw = shelf.width
    const sd = shelf.height
    const bayW = sw / bays

    // 立柱（沿 x 方向 5 组，前后各一根）
    for (let i = 0; i <= bays; i++) {
      const ux = -sw / 2 + i * bayW
      for (const uy of [-(sd / 2 - 0.035), sd / 2 - 0.035]) {
        const post = makeBox(0.07, 0.07, RACK_H, uprightMat)
        post.position.set(ux, uy, RACK_H / 2)
        rack.add(post)
      }
    }
    // 横梁（前后两侧，三层）
    for (const bz of beamLevels) {
      for (const uy of [-(sd / 2 - 0.035), sd / 2 - 0.035]) {
        const beam = makeBox(sw + 0.04, 0.05, 0.07, beamMat)
        beam.position.set(0, uy, bz)
        rack.add(beam)
      }
    }
    // 托盘与纸箱（确定性伪随机摆放）
    let seed = 1000 + sIdx * 97
    const rand = () => {
      seed = (seed * 16807) % 2147483647
      return (seed - 1) / 2147483646
    }
    for (let b = 0; b < bays; b++) {
      const bx = -sw / 2 + (b + 0.5) * bayW
      for (let tier = 0; tier < deckLevels.length; tier++) {
        if (tier > 0 && rand() < 0.22) continue
        const dz = deckLevels[tier]
        const pallet = makeBox(bayW * 0.86, sd * 0.78, 0.09, palletMat)
        pallet.position.set(bx, 0, dz + 0.045)
        rack.add(pallet)
        const slots = rand() < 0.35 ? 1 : 2
        for (let s = 0; s < slots; s++) {
          const cw = slots === 1 ? bayW * 0.68 : bayW * 0.34
          const cd = sd * 0.62
          const chh = 0.24 + rand() * 0.16
          const sx = slots === 1 ? bx : bx + (s === 0 ? -bayW * 0.19 : bayW * 0.19)
          const crate = makeBox(cw, cd, chh, crateMats[Math.floor(rand() * crateMats.length)])
          crate.position.set(sx, (rand() - 0.5) * 0.04, dz + 0.09 + chh / 2)
          rack.add(crate)
        }
      }
    }
    // 货架悬浮标签
    const label = createLabelSprite(shelf.id, '', '#f59e0b', 0.82)
    label.position.set(0, 0, RACK_H + 0.32)
    rack.add(label)
    envGroup.add(rack)
  })
}

function makePathLine(color: number, linewidth: number, dashed = false): Line2 {
  const mat = new LineMaterial({
    color,
    linewidth,
    transparent: true,
    opacity: 0.92,
    dashed,
    dashSize: 0.26,
    gapSize: 0.18,
  })
  const line = new Line2(new LineGeometry(), mat)
  line.frustumCulled = false
  line.visible = false
  return line
}

function updatePathLine(line: Line2 | null, pts: number[][] | undefined, visible: boolean, z: number) {
  if (!line) return
  if (!visible || !pts || pts.length < 2) {
    line.visible = false
    return
  }
  const flat: number[] = []
  for (const p of pts) flat.push(p[0], p[1], z)
  line.geometry.dispose()
  const geo = new LineGeometry()
  geo.setPositions(flat)
  line.geometry = geo
  line.computeLineDistances()
  line.visible = true
}

function updateScan() {
  if (!scanPoints || !scanRays) return
  const snap = props.snapshot
  const pts = layers.scan ? (snap?.scan_points || []) : []
  const show = pts.length > 0
  scanPoints.visible = show
  scanRays.visible = show
  if (!show) return
  const scanFault = !!snap?.fault?.active && (
    snap.fault.fault_type === 'phantom_obstacle' || snap.fault.fault_type === 'scan_blind_all'
  )
  const color = scanFault ? 0xf43f5e : 0x06b6d4
  ;(scanPoints.material as THREE.PointsMaterial).color.setHex(color)
  ;(scanRays.material as THREE.LineBasicMaterial).color.setHex(color)

  const pointPos = new Float32Array(pts.length * 3)
  const rayPos: number[] = []
  const truth = snap?.ground_truth || snap?.odom
  const ox = truth ? truth.x + 0.16 * Math.cos(truth.yaw) : 0
  const oy = truth ? truth.y + 0.16 * Math.sin(truth.yaw) : 0
  const oz = 0.46
  for (let i = 0; i < pts.length; i++) {
    const [px, py] = pts[i]
    pointPos[i * 3] = px
    pointPos[i * 3 + 1] = py
    pointPos[i * 3 + 2] = 0.12
    if (i % 3 === 0) rayPos.push(ox, oy, oz, px, py, 0.12)
  }
  const pg = new THREE.BufferGeometry()
  pg.setAttribute('position', new THREE.BufferAttribute(pointPos, 3))
  scanPoints.geometry.dispose()
  scanPoints.geometry = pg
  const rg = new THREE.BufferGeometry()
  rg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(rayPos), 3))
  scanRays.geometry.dispose()
  scanRays.geometry = rg
}

/** 场景静态障碍（巷道封锁 / 站点占用警示围栏） */
function updateScenarioObstacles() {
  const layout = mapLayout.value
  const sceneName = props.snapshot?.scenario_name || ''
  const obs = (layout.scenario_obstacles?.[sceneName] || [])
  const key = `${sceneName}:${JSON.stringify(obs)}`
  if (key === lastScenarioObstacleKey) return
  lastScenarioObstacleKey = key
  clearGroup(obstacleGroup)

  for (const ob of obs) {
    const g = new THREE.Group()
    g.position.set(ob.x, ob.y, 0)
    const zone = new THREE.Mesh(
      new THREE.PlaneGeometry(ob.width, ob.height),
      new THREE.MeshBasicMaterial({ color: 0xef4444, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }),
    )
    zone.position.z = 0.022
    g.add(zone)

    const fenceH = 0.5
    const fenceMat = new THREE.MeshStandardMaterial({ map: createHazardTexture(), roughness: 0.55, metalness: 0.05 })
    const panelX = makeBox(ob.width, 0.05, fenceH, fenceMat)
    panelX.position.set(0, ob.height / 2, fenceH / 2 + 0.02)
    const panelX2 = makeBox(ob.width, 0.05, fenceH, fenceMat)
    panelX2.position.set(0, -ob.height / 2, fenceH / 2 + 0.02)
    const panelY = makeBox(0.05, ob.height, fenceH, fenceMat)
    panelY.position.set(ob.width / 2, 0, fenceH / 2 + 0.02)
    const panelY2 = makeBox(0.05, ob.height, fenceH, fenceMat)
    panelY2.position.set(-ob.width / 2, 0, fenceH / 2 + 0.02)
    g.add(panelX, panelX2, panelY, panelY2)

    const postMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.5 })
    for (const sx of [-1, 1]) {
      for (const sy of [-1, 1]) {
        const post = makeBox(0.07, 0.07, fenceH + 0.14, postMat)
        post.position.set(sx * ob.width / 2, sy * ob.height / 2, (fenceH + 0.14) / 2)
        g.add(post)
      }
    }
    obstacleGroup.add(g)
  }
}

/** 叉车 3D 模型（橙色车身、护顶架、门架货叉、闪烁警示灯），车头朝 +x */
function createForkliftModel(): THREE.Group {
  const g = new THREE.Group()
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.45, metalness: 0.2 })
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.6, metalness: 0.2 })
  const steelMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.35, metalness: 0.6 })

  const shadow = new THREE.Mesh(
    new THREE.CircleGeometry(0.52, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false }),
  )
  shadow.position.z = 0.012
  g.add(shadow)

  const chassis = makeBox(0.98, 0.6, 0.16, darkMat)
  chassis.position.set(0, 0, 0.18)
  const body = makeBox(0.72, 0.56, 0.26, bodyMat)
  body.position.set(-0.12, 0, 0.36)
  const counterweight = makeBox(0.18, 0.52, 0.34, darkMat)
  counterweight.position.set(-0.46, 0, 0.36)
  const seat = makeBox(0.26, 0.3, 0.2, darkMat)
  seat.position.set(-0.12, 0, 0.58)
  const roof = makeBox(0.56, 0.5, 0.04, darkMat)
  roof.position.set(-0.14, 0, 1.1)
  g.add(chassis, body, counterweight, seat, roof)

  for (const sx of [-0.38, 0.1]) {
    for (const sy of [-0.23, 0.23]) {
      const post = makeBox(0.04, 0.04, 0.56, darkMat, false)
      post.position.set(sx, sy, 0.82)
      g.add(post)
    }
  }
  for (const sy of [-0.19, 0.19]) {
    const mast = makeBox(0.07, 0.06, 1.25, steelMat)
    mast.position.set(0.38, sy, 0.72)
    g.add(mast)
    const fork = makeBox(0.42, 0.07, 0.035, steelMat)
    fork.position.set(0.58, sy * 0.6, 0.12)
    g.add(fork)
  }
  const mastTop = makeBox(0.07, 0.44, 0.06, steelMat)
  mastTop.position.set(0.38, 0, 1.28)
  g.add(mastTop)

  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 })
  for (const [wx, wy] of [[0.3, 0.29], [0.3, -0.29], [-0.32, 0.29], [-0.32, -0.29]]) {
    const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.08, 18), wheelMat)
    wheel.position.set(wx, wy, 0.12)
    g.add(wheel)
  }

  const beaconMat = new THREE.MeshBasicMaterial({ color: 0xfef08a })
  const beacon = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.09, 12), beaconMat)
  beacon.rotation.x = Math.PI / 2
  beacon.position.set(-0.14, 0, 1.16)
  g.add(beacon)
  beacons.push({ mat: beaconMat, phase: 0 })
  return g
}

/** 行人 3D 模型（红色上衣、荧光背心、黄色安全帽），面向 +x */
function createPedestrianModel(): THREE.Group {
  const g = new THREE.Group()
  const shadow = new THREE.Mesh(
    new THREE.CircleGeometry(0.3, 20),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.2, depthWrite: false }),
  )
  shadow.position.z = 0.012
  g.add(shadow)

  const legMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.8 })
  const torsoMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.6 })
  const vestMat = new THREE.MeshStandardMaterial({ color: 0xbef264, roughness: 0.5, emissive: 0x3f6212, emissiveIntensity: 0.25 })
  const skinMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.65 })
  const helmetMat = new THREE.MeshStandardMaterial({ color: 0xfef08a, roughness: 0.4 })

  for (const sy of [-0.1, 0.1]) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.72, 10), legMat)
    leg.rotation.x = Math.PI / 2
    leg.position.set(0, sy, 0.38)
    leg.castShadow = true
    g.add(leg)
  }
  const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.17, 0.62, 14), torsoMat)
  torso.rotation.x = Math.PI / 2
  torso.position.set(0, 0, 1.05)
  torso.castShadow = true
  const vest = new THREE.Mesh(new THREE.CylinderGeometry(0.205, 0.205, 0.16, 14), vestMat)
  vest.rotation.x = Math.PI / 2
  vest.position.set(0, 0, 1.13)
  g.add(torso, vest)
  for (const sy of [-0.24, 0.24]) {
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.56, 8), torsoMat)
    arm.rotation.x = Math.PI / 2
    arm.position.set(0, sy, 1.02)
    g.add(arm)
  }
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), skinMat)
  head.position.set(0, 0, 1.55)
  head.castShadow = true
  const helmetGeo = new THREE.SphereGeometry(0.17, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.55)
  helmetGeo.rotateX(Math.PI / 2)
  const helmet = new THREE.Mesh(helmetGeo, helmetMat)
  helmet.position.set(0, 0, 1.56)
  g.add(head, helmet)
  return g
}

function updateActors() {
  clearGroup(actorGroup)
  haloRefs.length = 0
  beacons.length = 0
  for (const actor of props.snapshot?.actors || []) {
    const g = actor.kind === 'forklift' ? createForkliftModel() : createPedestrianModel()
    g.position.set(actor.x, actor.y, 0)
    g.rotation.z = actor.yaw
    const haloR = Math.max(0.3, actor.radius)
    const haloColor = actor.kind === 'forklift' ? 0xf59e0b : 0xef4444
    const halo = new THREE.Mesh(
      new THREE.RingGeometry(haloR, haloR + 0.1, 32),
      new THREE.MeshBasicMaterial({ color: haloColor, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }),
    )
    halo.position.z = 0.025
    g.add(halo)
    haloRefs.push({ mesh: halo, phase: actor.id })

    const name = actor.name || (actor.kind === 'forklift' ? '叉车' : '行人')
    const label = createLabelSprite(name, '', actor.kind === 'forklift' ? '#f59e0b' : '#ef4444', 0.82)
    label.position.set(0, 0, actor.kind === 'forklift' ? 1.72 : 2.06)
    g.add(label)
    actorGroup.add(g)
  }
}

/** AMR 仓储移动机器人 3D 模型（蓝色圆角车身、顶部托盘/货物、差速轮、旋转 LiDAR、前后车灯、状态光环） */
function createRobotModel(): THREE.Group {
  const g = new THREE.Group()

  const shadow = new THREE.Mesh(
    new THREE.CircleGeometry(0.46, 28),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.3, depthWrite: false }),
  )
  shadow.position.z = 0.008
  g.add(shadow)

  statusRing = new THREE.Mesh(
    new THREE.RingGeometry(0.42, 0.48, 40),
    new THREE.MeshBasicMaterial({ color: 0x64748b, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false }),
  )
  statusRing.position.z = 0.02
  g.add(statusRing)

  const chassis = new THREE.Mesh(
    new THREE.ExtrudeGeometry(roundedRectShape(0.6, 0.44, 0.07), { depth: 0.09, bevelEnabled: false }),
    new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.65, metalness: 0.25 }),
  )
  chassis.position.z = 0.1
  chassis.castShadow = true
  g.add(chassis)

  const shell = new THREE.Mesh(
    new THREE.ExtrudeGeometry(roundedRectShape(0.64, 0.48, 0.08), {
      depth: 0.14,
      bevelEnabled: true,
      bevelThickness: 0.015,
      bevelSize: 0.015,
      bevelSegments: 2,
      curveSegments: 6,
    }),
    new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.32, metalness: 0.3 }),
  )
  shell.position.z = 0.2
  shell.castShadow = true
  g.add(shell)

  const plate = makeBox(0.36, 0.3, 0.025, new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.5, metalness: 0.3 }), false)
  plate.position.set(-0.03, 0, 0.375)
  g.add(plate)

  robotCargo = new THREE.Mesh(
    new THREE.BoxGeometry(0.32, 0.28, 0.2),
    new THREE.MeshStandardMaterial({ color: 0xd99b52, roughness: 0.85 }),
  )
  robotCargo.position.set(-0.03, 0, 0.49)
  robotCargo.castShadow = true
  robotCargo.visible = false
  g.add(robotCargo)

  robotWheels = []
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 })
  const hubMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.35, metalness: 0.6 })
  const wheelSpecs: [number, number, number, number][] = [
    [-0.06, 0.255, 0.095, 0.065],
    [-0.06, -0.255, 0.095, 0.065],
    [0.22, 0, 0.055, 0.05],
    [-0.24, 0, 0.055, 0.05],
  ]
  for (const [wx, wy, rad, width] of wheelSpecs) {
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, width, 20), wheelMat)
    tire.position.set(wx, wy, rad)
    tire.castShadow = true
    g.add(tire)
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.48, rad * 0.48, width + 0.008, 14), hubMat)
    hub.position.set(wx, wy, rad)
    g.add(hub)
    robotWheels.push(tire)
  }

  // 前大灯 + 尾灯
  const lampMat = new THREE.MeshBasicMaterial({ color: 0xfef9c3 })
  for (const sy of [-0.15, 0.15]) {
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.09, 0.05), lampMat)
    lamp.position.set(0.325, sy, 0.26)
    g.add(lamp)
  }
  tailLight = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.28, 0.045), new THREE.MeshBasicMaterial({ color: 0xf43f5e }))
  tailLight.position.set(-0.335, 0, 0.28)
  g.add(tailLight)

  // 前部旋转 LiDAR 炮塔
  const turret = new THREE.Mesh(
    new THREE.CylinderGeometry(0.075, 0.085, 0.08, 20),
    new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.35, metalness: 0.45 }),
  )
  turret.rotation.x = Math.PI / 2
  turret.position.set(0.16, 0, 0.4)
  g.add(turret)
  const lidarRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.082, 0.014, 10, 24),
    new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.9 }),
  )
  lidarRing.position.set(0.16, 0, 0.445)
  g.add(lidarRing)
  lidarSweep = new THREE.Group()
  lidarSweep.position.set(0.16, 0, 0.46)
  const sweepArm = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.024, 0.016), new THREE.MeshBasicMaterial({ color: 0x67e8f9 }))
  sweepArm.position.x = 0.065
  lidarSweep.add(sweepArm)
  g.add(lidarSweep)

  // 顶部朝向箭头（俯视时清晰分辨车头方向）
  const arrowShape = new THREE.Shape()
  arrowShape.moveTo(0.15, 0)
  arrowShape.lineTo(-0.05, 0.075)
  arrowShape.lineTo(0, 0)
  arrowShape.lineTo(-0.05, -0.075)
  arrowShape.closePath()
  const arrow = new THREE.Mesh(
    new THREE.ShapeGeometry(arrowShape),
    new THREE.MeshBasicMaterial({ color: 0xfef08a, side: THREE.DoubleSide }),
  )
  arrow.position.set(-0.03, 0, 0.394)
  g.add(arrow)

  return g
}

/** 里程计估计幽灵（半透明红框 + 地面圆环），用于与真值位姿对比 */
function createOdomGhost(): THREE.Group {
  const g = new THREE.Group()
  const boxGeo = new THREE.BoxGeometry(0.66, 0.5, 0.36)
  const fill = new THREE.Mesh(
    boxGeo,
    new THREE.MeshBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.14, depthWrite: false }),
  )
  fill.position.z = 0.2
  const edges = new THREE.LineSegments(
    new THREE.EdgesGeometry(boxGeo),
    new THREE.LineBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.9 }),
  )
  edges.position.z = 0.2
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.4, 0.44, 32),
    new THREE.MeshBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false }),
  )
  ring.position.z = 0.024
  g.add(fill, edges, ring)
  return g
}

function syncMapData() {
  const snap = props.snapshot
  updateScenarioObstacles()
  updateActors()
  updateScan()
  updatePathLine(trailLine, snap?.trail, layers.trail, 0.03)
  updatePathLine(globalPathLine, snap?.global_path, layers.path, 0.05)
  updatePathLine(localPathLine, snap?.local_path, layers.path, 0.07)

  const truth = snap?.ground_truth ?? snap?.odom ?? null
  const gt = snap?.ground_truth ?? null
  const odom = snap?.odom ?? null
  const latched = !!snap?.safety?.latched
  const faultOn = !!snap?.fault?.active

  if (robot) {
    robot.visible = true
    if (truth) {
      robot.position.set(truth.x, truth.y, 0)
      robot.rotation.z = truth.yaw
    } else {
      const charger = mapLayout.value.stations.find((s) => s.kind === 'charger')
      robot.position.set(charger?.x ?? 0, charger?.y ?? 0, 0)
      robot.rotation.z = 0
    }
    const stage = (snap?.mission?.stage || '').toUpperCase()
    if (robotCargo) robotCargo.visible = stage.includes('DROPOFF') || stage.includes('CARRY')
    if (statusRing) {
      const ringMat = statusRing.material as THREE.MeshBasicMaterial
      ringMat.color.setHex(latched ? 0xef4444 : faultOn ? 0xf59e0b : (props.running ? 0x10b981 : 0x64748b))
    }
    if (tailLight) {
      (tailLight.material as THREE.MeshBasicMaterial).color.setHex(latched ? 0xff2d55 : 0xf43f5e)
    }
  }

  if (odomGhost && driftLine) {
    const drift = driftDist.value
    const showGhost = layers.odom && !!odom && !!gt && drift > 0.05
    odomGhost.visible = showGhost
    driftLine.visible = showGhost
    if (showGhost && odom && gt) {
      odomGhost.position.set(odom.x, odom.y, 0)
      odomGhost.rotation.z = odom.yaw
      driftLine.geometry.dispose()
      driftLine.geometry = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(gt.x, gt.y, 0.09),
        new THREE.Vector3(odom.x, odom.y, 0.09),
      ])
      driftLine.computeLineDistances()
    }
  }
}

function updateSceneTheme() {
  if (!scene) return
  scene.background = new THREE.Color(isDark.value ? 0x0d1522 : 0xeef3f9)
  rebuildEnvironment()
  syncMapData()
}

function resetView() {
  if (!persp || !ortho || !orbit || !pan) return
  const { cx, cy, w, h } = warehouseCenterAndSpan()
  const span = Math.max(w, h, 8)
  if (mode.value === 'top') {
    pan.target.set(cx, cy, 0)
    ortho.position.set(cx, cy, 100)
    const aspect = (ortho.right - ortho.left) / Math.max(0.01, ortho.top - ortho.bottom)
    ortho.zoom = Math.min((2 * ORTHO_HALF) / (h * 1.18), (2 * ORTHO_HALF * aspect) / (w * 1.18))
    ortho.updateProjectionMatrix()
    pan.update()
    return
  }
  const pose = activePose.value
  if (mode.value === 'follow' && pose) {
    followTarget.set(pose.x, pose.y, 0.25)
    hasFollowTarget = true
    orbit.target.copy(followTarget)
    persp.position.set(pose.x - Math.cos(pose.yaw) * 5.4, pose.y - Math.sin(pose.yaw) * 5.4, 4.6)
  } else {
    hasFollowTarget = false
    orbit.target.set(cx, cy, 0)
    persp.position.set(cx - span * 0.42, cy - span * 0.78, span * 0.76)
  }
  orbit.update()
}

function zoomBy(factor: number) {
  if (!persp || !ortho || !orbit || !pan) return
  if (mode.value === 'top') {
    ortho.zoom = THREE.MathUtils.clamp(ortho.zoom * factor, 0.35, 12)
    ortho.updateProjectionMatrix()
    pan.update()
    return
  }
  const offset = persp.position.clone().sub(orbit.target)
  const dist = THREE.MathUtils.clamp(offset.length() / factor, 1.8, 60)
  offset.setLength(dist)
  persp.position.copy(orbit.target).add(offset)
  orbit.update()
}

function zoomIn() {
  zoomBy(1.25)
}

function zoomOut() {
  zoomBy(0.8)
}

function toggleExpand() {
  expanded.value = !expanded.value
  void nextTick(() => resize())
}

function setMode(next: ViewMode) {
  mode.value = next
  if (orbit && pan) {
    orbit.enabled = next !== 'top'
    pan.enabled = next === 'top'
  }
  resetView()
}

function resize() {
  const el = host.value
  if (!el || !renderer || !persp || !ortho) return
  const w = Math.max(1, el.clientWidth)
  const h = Math.max(1, el.clientHeight)
  renderer.setSize(w, h)
  persp.aspect = w / h
  persp.updateProjectionMatrix()
  const a = w / h
  ortho.left = -ORTHO_HALF * a
  ortho.right = ORTHO_HALF * a
  ortho.top = ORTHO_HALF
  ortho.bottom = -ORTHO_HALF
  ortho.updateProjectionMatrix()
  for (const line of [trailLine, globalPathLine, localPathLine]) {
    if (line) (line.material as LineMaterial).resolution.set(w, h)
  }
}

let lastTs = 0
function animate(ts: number) {
  raf = requestAnimationFrame(animate)
  if (!renderer || !scene || !persp || !ortho || !orbit || !pan) return
  const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0.016
  lastTs = ts

  // 雷达旋转扫描 + 车轮滚动 + 状态光环呼吸
  if (lidarSweep) lidarSweep.rotation.z = ts * 0.0045
  const linear = props.snapshot?.ground_truth?.linear ?? props.snapshot?.odom?.linear ?? 0
  for (const wheel of robotWheels) wheel.rotation.y -= linear * dt * 10.5
  if (statusRing) {
    const p = 0.5 + 0.5 * Math.sin(ts * 0.004)
    const ringMat = statusRing.material as THREE.MeshBasicMaterial
    ringMat.opacity = props.running ? 0.45 + p * 0.4 : 0.3 + p * 0.2
    const s = 1 + p * 0.06
    statusRing.scale.set(s, s, 1)
  }
  for (const r of chargerPulses) {
    const p = 0.5 + 0.5 * Math.sin(ts * 0.0035 + r.phase)
    r.mesh.scale.set(1 + p * 0.18, 1 + p * 0.18, 1)
    ;(r.mesh.material as THREE.MeshBasicMaterial).opacity = 0.25 + p * 0.5
  }
  for (const b of beacons) {
    const on = Math.sin(ts * 0.012 + b.phase * 1.7) > 0
    b.mat.color.setHex(on ? 0xfef08a : 0xb45309)
  }
  for (const h of haloRefs) {
    const p = 0.5 + 0.5 * Math.sin(ts * 0.006 + h.phase)
    ;(h.mesh.material as THREE.MeshBasicMaterial).opacity = 0.35 + p * 0.4
  }

  // 跟随模式平滑追踪 AMR
  if (mode.value === 'follow' && activePose.value) {
    const p = activePose.value
    if (!hasFollowTarget) {
      followTarget.set(p.x, p.y, 0.25)
      hasFollowTarget = true
    } else {
      const dx = (p.x - followTarget.x) * 0.12
      const dy = (p.y - followTarget.y) * 0.12
      followTarget.x += dx
      followTarget.y += dy
      orbit.target.x += dx
      orbit.target.y += dy
      persp.position.x += dx
      persp.position.y += dy
    }
  }

  if (mode.value === 'top') pan.update()
  else orbit.update()

  renderer.render(scene, mode.value === 'top' ? ortho : persp)
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && expanded.value) toggleExpand()
}

watch(() => props.snapshot, () => syncMapData())
watch(() => props.running, () => syncMapData())
watch(layoutKey, () => {
  rebuildEnvironment()
  syncMapData()
  resetView()
})
watch(() => ({ ...layers }), () => {
  if (gridHelper) gridHelper.visible = layers.grid
  syncMapData()
})
watch(isDark, () => updateSceneTheme())
watch(() => props.height, () => void nextTick(() => resize()))

onMounted(() => {
  const el = host.value
  if (!el) return
  // 注意：不要修改 THREE.Object3D.DEFAULT_UP（全局共享），否则会污染其他页面新建的相机/物体朝向。
  // 本场景 Z 轴朝上，仅对下面的 persp / ortho 相机单独设置 up。
  scene = new THREE.Scene()
  scene.background = new THREE.Color(isDark.value ? 0x0d1522 : 0xeef3f9)

  // 光照：半球环境光 + 主日光（投影）+ 冷色补光
  const hemi = new THREE.HemisphereLight(0xf8fafc, 0x1e293b, 1.05)
  sunLight = new THREE.DirectionalLight(0xffffff, 1.45)
  sunLight.position.set(8, -10, 18)
  sunLight.castShadow = true
  sunLight.shadow.mapSize.set(1024, 1024)
  sunLight.shadow.camera.left = -9
  sunLight.shadow.camera.right = 9
  sunLight.shadow.camera.top = 9
  sunLight.shadow.camera.bottom = -9
  sunLight.shadow.camera.near = 1
  sunLight.shadow.camera.far = 50
  sunLight.shadow.bias = -0.0006
  sunLight.shadow.normalBias = 0.02
  const fill = new THREE.DirectionalLight(0xbae6fd, 0.35)
  fill.position.set(-12, 10, 10)
  scene.add(hemi, sunLight, sunLight.target, fill)

  persp = new THREE.PerspectiveCamera(44, 1, 0.05, 300)
  persp.up.set(0, 0, 1)
  ortho = new THREE.OrthographicCamera(-ORTHO_HALF, ORTHO_HALF, ORTHO_HALF, -ORTHO_HALF, 0.1, 300)
  ortho.up.set(0, 1, 0)

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.outputColorSpace = THREE.SRGBColorSpace
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFShadowMap
  el.appendChild(renderer.domElement)

  orbit = new OrbitControls(persp, renderer.domElement)
  orbit.enableDamping = true
  orbit.dampingFactor = 0.08
  orbit.maxPolarAngle = Math.PI * 0.48
  orbit.minDistance = 1.8
  orbit.maxDistance = 60

  pan = new OrbitControls(ortho, renderer.domElement)
  pan.enableRotate = false
  pan.enableDamping = true
  pan.screenSpacePanning = true
  pan.minZoom = 0.35
  pan.maxZoom = 12
  pan.enabled = false

  trailLine = makePathLine(isDark.value ? 0x38bdf8 : 0x0284c7, 2.4)
  globalPathLine = makePathLine(0x0ea5e9, 2.6, true)
  localPathLine = makePathLine(0x10b981, 3.4)

  scanPoints = new THREE.Points(
    new THREE.BufferGeometry(),
    new THREE.PointsMaterial({ color: 0x06b6d4, size: 0.09, sizeAttenuation: true, transparent: true, opacity: 0.95, depthWrite: false }),
  )
  scanPoints.frustumCulled = false
  scanPoints.visible = false
  scanRays = new THREE.LineSegments(
    new THREE.BufferGeometry(),
    new THREE.LineBasicMaterial({ color: 0x06b6d4, transparent: true, opacity: 0.22, depthWrite: false }),
  )
  scanRays.frustumCulled = false
  scanRays.visible = false

  robot = createRobotModel()
  odomGhost = createOdomGhost()
  odomGhost.visible = false
  driftLine = new THREE.Line(
    new THREE.BufferGeometry(),
    new THREE.LineDashedMaterial({ color: 0xf43f5e, dashSize: 0.16, gapSize: 0.1, transparent: true, opacity: 0.9 }),
  )
  driftLine.frustumCulled = false
  driftLine.visible = false

  scene.add(
    envGroup, obstacleGroup, actorGroup,
    trailLine, globalPathLine, localPathLine,
    scanRays, scanPoints, robot, odomGhost, driftLine,
  )

  rebuildEnvironment()
  syncMapData()
  resize()
  resetView()

  if (typeof ResizeObserver !== 'undefined') {
    resizeObs = new ResizeObserver(() => resize())
    resizeObs.observe(el)
  }
  window.addEventListener('keydown', onKeydown)
  raf = requestAnimationFrame(animate)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  resizeObs?.disconnect()
  window.removeEventListener('keydown', onKeydown)
  orbit?.dispose()
  pan?.dispose()
  if (scene) disposeObject(scene)
  if (renderer) {
    renderer.dispose()
    renderer.domElement.remove()
  }
})

defineExpose({
  expanded,
  zoomIn,
  zoomOut,
  resetView,
  toggleExpand,
})
</script>

<template>
  <div class="wmc-wrap" :class="{ expanded }">
    <Teleport to="body" :disabled="!expanded">
      <div v-if="expanded" class="wmc-backdrop" @click="toggleExpand" />
      <div class="wmc" :class="{ expanded }">
        <div class="wmc-stage" :style="expanded ? undefined : { height: `${height}px` }">
          <div ref="host" class="wmc-viewport" />

          <!-- 左上角图层开关 -->
          <div class="wmc-hud tl">
            <button
              v-for="item in LAYERS" :key="item.id" type="button"
              class="wmc-pill" :class="[item.id, { on: layers[item.id] }]"
              :aria-pressed="layers[item.id]"
              @click="layers[item.id] = !layers[item.id]"
            >
              <i class="sw" :class="item.id" />{{ t(item.labelKey) }}
            </button>
          </div>

          <!-- 右上角视角切换 + 缩放/复位/放大恢复选框 -->
          <div class="wmc-hud tr">
            <div class="wmc-seg">
              <button
                v-for="m in MODES" :key="m.id" type="button"
                :class="{ on: mode === m.id }"
                @click="setMode(m.id)"
              >
                {{ t(m.labelKey) }}
              </button>
            </div>
            <button type="button" class="wmc-icon-btn" :title="t('map.zoomIn')" @click="zoomIn">
              <el-icon :size="15"><ZoomIn /></el-icon>
            </button>
            <button type="button" class="wmc-icon-btn" :title="t('map.zoomOut')" @click="zoomOut">
              <el-icon :size="15"><ZoomOut /></el-icon>
            </button>
            <button type="button" class="wmc-icon-btn" :title="t('map.resetView')" @click="resetView">
              <el-icon :size="15"><Aim /></el-icon>
            </button>
            <button
              type="button" class="wmc-icon-btn"
              :title="expanded ? t('map.restore') : t('map.expand')"
              @click="toggleExpand"
            >
              <el-icon :size="15">
                <ScaleToOriginal v-if="expanded" />
                <FullScreen v-else />
              </el-icon>
            </button>
          </div>

          <!-- 左下角实时位姿与告警 HUD -->
          <div
            v-if="activePose || driftDist > 0.05 || activeFaultLabel || snapshot?.safety?.latched"
            class="wmc-hud bl"
          >
            <span v-if="activePose" class="pose mono">
              <i>x</i>{{ activePose.x.toFixed(2) }}
              <i>y</i>{{ activePose.y.toFixed(2) }}
              <i>θ</i>{{ ((activePose.yaw * 180) / Math.PI).toFixed(0) }}°
            </span>
            <span v-if="driftDist > 0.05" class="wmc-badge warn mono">{{ t('map.driftWarn', { d: driftDist.toFixed(2) }) }}</span>
            <span v-if="activeFaultLabel" class="wmc-badge danger">{{ t('map.faultBadge', { name: activeFaultLabel }) }}</span>
            <span v-if="snapshot?.safety?.latched" class="wmc-badge danger">{{ t('map.estopBadge') }}</span>
          </div>

          <!-- 无实时数据提示条（不遮挡 3D 仓库预览） -->
          <div v-if="!hasLiveData" class="wmc-hud br">
            <span class="wmc-wait-tag">{{ t('map.noData') }}</span>
          </div>
        </div>

        <div class="wmc-legend">
          <span><i class="sw robot" />{{ t('map.legendRobot') }}</span>
          <span><i class="sw odom" />{{ t('map.legendOdom') }}</span>
          <span><i class="sw scan" />{{ t('map.legendScan') }}</span>
          <span><i class="sw path" />{{ t('map.legendPath') }}</span>
          <span><i class="sw trail" />{{ t('map.legendTrail') }}</span>
          <span><i class="sw forklift" />{{ t('map.legendForklift') }}</span>
          <span><i class="sw pedestrian" />{{ t('map.legendPedestrian') }}</span>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.wmc-wrap {
  position: relative;
}
.wmc-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1990;
  background: rgba(8, 13, 24, 0.56);
  backdrop-filter: blur(6px);
}
.wmc {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.wmc.expanded {
  position: fixed;
  inset: 22px;
  z-index: 2000;
  padding: 14px;
  border-radius: 18px;
  background: var(--glass-strong);
  backdrop-filter: var(--blur);
  box-shadow: 0 24px 64px -18px rgba(0, 0, 0, 0.45), inset 0 0 0 1px var(--hairline);
}
.wmc-stage {
  position: relative;
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.wmc.expanded .wmc-stage {
  flex: 1;
  height: auto;
  min-height: 0;
}
.wmc-viewport {
  width: 100%;
  height: 100%;
  cursor: grab;
}
.wmc-viewport:active {
  cursor: grabbing;
}
.wmc-hud {
  position: absolute;
  z-index: 3;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  pointer-events: none;
}
.wmc-hud > * {
  pointer-events: auto;
}
.wmc-hud.tl {
  top: 10px;
  left: 10px;
  flex-wrap: wrap;
  max-width: 55%;
}
.wmc-hud.tr {
  top: 10px;
  right: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}
.wmc-hud.bl {
  left: 10px;
  bottom: 10px;
  flex-wrap: wrap;
  gap: 8px;
  padding: 4px 10px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.78);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  color: var(--ink);
}
.wmc-hud.bl > * {
  pointer-events: none;
}
.wmc-hud.bl .pose {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.wmc-hud.bl .pose i {
  font-style: normal;
  color: var(--accent);
  margin-right: 2px;
}
.wmc-badge {
  padding: 1px 8px;
  border-radius: 999px;
  font-weight: 600;
  color: #fff;
}
.wmc-badge.warn {
  background: rgba(245, 158, 11, 0.9);
}
.wmc-badge.danger {
  background: rgba(239, 68, 68, 0.92);
}
.wmc-hud.br {
  right: 10px;
  bottom: 10px;
}
.wmc-wait-tag {
  padding: 4px 10px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.78);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  color: var(--ink-2);
}
.wmc-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 25px;
  padding: 0 9px;
  border: none;
  border-radius: 999px;
  font: inherit;
  color: var(--ink-3);
  background: rgba(var(--paper-rgb), 0.56);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  cursor: pointer;
  transition: all 0.18s;
}
.wmc-pill.on {
  color: var(--ink);
  background: rgba(var(--paper-rgb), 0.92);
  box-shadow: inset 0 0 0 1px rgba(var(--accent-rgb), 0.28), 0 4px 10px -6px rgba(var(--accent-rgb), 0.45);
}
.wmc-seg {
  display: inline-flex;
  padding: 2px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.72);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.wmc-seg button {
  height: 22px;
  padding: 0 8px;
  border: none;
  border-radius: 7px;
  background: transparent;
  font: inherit;
  color: var(--ink-2);
  cursor: pointer;
  transition: background 0.16s, color 0.16s;
}
.wmc-seg button.on {
  background: var(--paper);
  color: var(--accent);
  font-weight: 600;
  box-shadow: 0 1px 4px -1px rgba(var(--shade-rgb), 0.25);
}
.wmc-icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  padding: 0;
  border: none;
  border-radius: 8px;
  color: var(--ink-2);
  background: rgba(var(--paper-rgb), 0.78);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  cursor: pointer;
  transition: color 0.16s, background 0.16s;
}
.wmc-icon-btn:hover {
  color: var(--accent);
  background: rgba(var(--paper-rgb), 0.95);
}
.wmc-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  font-size: 11.5px;
  color: var(--ink-2);
}
.wmc-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
}
.sw {
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 3px;
}
.sw.robot { background: #0284c7; border-radius: 2px; }
.sw.odom { background: #f43f5e; border-radius: 50%; }
.sw.scan { background: #06b6d4; border-radius: 50%; }
.sw.path { background: #10b981; height: 3px; border-radius: 2px; }
.sw.trail { background: #38bdf8; height: 3px; border-radius: 2px; }
.sw.forklift { background: #f59e0b; border-radius: 2px; }
.sw.pedestrian { background: #ef4444; border-radius: 50%; }
.sw.grid { background: #9db4cc; }
</style>
