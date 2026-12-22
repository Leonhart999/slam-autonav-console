<!-- 割草仿真 3D 预览（Three.js）：立体草坪纹理、实时覆盖栅格、花坛禁区、充电桩、割草机器人 3D 模型、
     规划/任务路径、动态障碍、估计位姿与真实位姿；支持跟随/自由/俯视视角、图层开关、缩放、复位与放大/恢复选框 -->
<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { Line2 } from 'three/examples/jsm/lines/Line2.js'
import { LineGeometry } from 'three/examples/jsm/lines/LineGeometry.js'
import { LineMaterial } from 'three/examples/jsm/lines/LineMaterial.js'
import { Aim, FullScreen, ScaleToOriginal, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import { mowerMessages } from '@/mower/messages'
import type { MowerMapConfig, MowerMapSnapshot } from '@/mower/types'
import { isDark } from '@/theme'

type ViewMode = 'follow' | 'free' | 'top'
type LayerKey = 'coverage' | 'plan' | 'mission' | 'truth' | 'grid'

const props = defineProps<{ map: MowerMapSnapshot | null; config: MowerMapConfig }>()
const { t } = useI18n({ useScope: 'local', messages: mowerMessages })

const host = ref<HTMLDivElement | null>(null)
const expanded = ref(false)
const mode = ref<ViewMode>('free')
const layers = reactive<Record<LayerKey, boolean>>({
  coverage: true,
  plan: true,
  mission: true,
  truth: true,
  grid: true,
})

const MODES: { id: ViewMode; labelKey: string }[] = [
  { id: 'follow', labelKey: 'mission.map.viewFollow' },
  { id: 'free', labelKey: 'mission.map.viewFree' },
  { id: 'top', labelKey: 'mission.map.viewTop' },
]
const LAYERS: { id: LayerKey; labelKey: string }[] = [
  { id: 'coverage', labelKey: 'mission.map.layerCoverage' },
  { id: 'plan', labelKey: 'mission.map.layerPlan' },
  { id: 'mission', labelKey: 'mission.map.layerMission' },
  { id: 'truth', labelKey: 'mission.map.layerTruth' },
  { id: 'grid', labelKey: 'mission.map.layerGrid' },
]

const hasLiveData = computed(() => !!(props.map?.odom || props.map?.grid))
const activePose = computed(() => props.map?.odom ?? props.map?.ground_truth ?? null)

let renderer: THREE.WebGLRenderer | null = null
let scene: THREE.Scene | null = null
let persp: THREE.PerspectiveCamera | null = null
let ortho: THREE.OrthographicCamera | null = null
let orbit: OrbitControls | null = null
let pan: OrbitControls | null = null
let raf = 0
let resizeObs: ResizeObserver | null = null
const ORTHO_HALF = 12

// 场景分组
const envGroup = new THREE.Group()
const obstacleGroup = new THREE.Group()
let gridHelper: THREE.GridHelper | null = null
let coverageMesh: THREE.Mesh | null = null
let coverageCanvas: HTMLCanvasElement | null = null
let coverageTexture: THREE.CanvasTexture | null = null
let coveragePlanLine: Line2 | null = null
let missionPlanLine: Line2 | null = null
let mowerRobot: THREE.Group | null = null
let truthGhost: THREE.Group | null = null
let bladeDisc: THREE.Mesh | null = null
let lidarRing: THREE.Mesh | null = null
let followTarget = new THREE.Vector3()
let hasFollowTarget = false

function disposeObject(root: THREE.Object3D) {
  root.traverse((obj) => {
    const mesh = obj as THREE.Mesh
    if (mesh.geometry) mesh.geometry.dispose()
    const mat = mesh.material as THREE.Material | THREE.Material[] | undefined
    if (Array.isArray(mat)) mat.forEach((m) => disposeMaterial(m))
    else if (mat) disposeMaterial(mat)
  })
}

function disposeMaterial(mat: THREE.Material) {
  const m = mat as THREE.MeshStandardMaterial
  if (m.map) m.map.dispose()
  mat.dispose()
}

function lawnCenterAndSpan() {
  const c = props.config
  const w = Math.max(2, c.max_x - c.min_x)
  const h = Math.max(2, c.max_y - c.min_y)
  return { cx: (c.min_x + c.max_x) / 2, cy: (c.min_y + c.max_y) / 2, w, h }
}

/** 生成带自然割草条纹和细腻草地噪点的草坪底图纹理 */
function createGrassTexture(spanX: number, spanY: number): THREE.CanvasTexture {
  const texW = 512
  const texH = Math.max(256, Math.round((512 * spanY) / Math.max(1, spanX)))
  const cv = document.createElement('canvas')
  cv.width = texW
  cv.height = texH
  const ctx = cv.getContext('2d')!

  // 基础草坪深绿
  ctx.fillStyle = '#245e2a'
  ctx.fillRect(0, 0, texW, texH)

  // 交替草坪条纹（模拟高尔夫/庭院草坪）
  const stripes = Math.max(8, Math.round(spanX * 1.1))
  const stripeW = texW / stripes
  for (let i = 0; i < stripes; i++) {
    ctx.fillStyle = i % 2 === 0 ? 'rgba(56, 135, 58, 0.32)' : 'rgba(20, 68, 28, 0.24)'
    ctx.fillRect(i * stripeW, 0, stripeW, texH)
  }

  // 确定性伪随机细腻草叶纹理
  let seed = 1337
  const rand = () => {
    seed = (seed * 16807) % 2147483647
    return (seed - 1) / 2147483646
  }
  for (let i = 0; i < 6500; i++) {
    const x = rand() * texW
    const y = rand() * texH
    const r = rand()
    ctx.fillStyle = r > 0.5 ? 'rgba(134, 212, 92, 0.14)' : 'rgba(12, 46, 18, 0.16)'
    ctx.fillRect(x, y, 2, 2 + rand() * 2)
  }

  const tex = new THREE.CanvasTexture(cv)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 4
  return tex
}

/** 构造 3D 割草机器人模型（参考 1.png：橙色机身、深灰底盘、四轮、顶置激光雷达与方向箭头） */
function createMowerModel(): THREE.Group {
  const g = new THREE.Group()

  // 底部阴影盘
  const shadow = new THREE.Mesh(
    new THREE.CircleGeometry(0.42, 28),
    new THREE.MeshBasicMaterial({ color: 0x051408, transparent: true, opacity: 0.36, depthWrite: false }),
  )
  shadow.position.z = 0.008
  g.add(shadow)

  // 底部割草刀盘指示环
  bladeDisc = new THREE.Mesh(
    new THREE.RingGeometry(0.18, 0.23, 28),
    new THREE.MeshBasicMaterial({ color: 0x84cc16, transparent: true, opacity: 0.72, side: THREE.DoubleSide }),
  )
  bladeDisc.position.set(0.02, 0, 0.025)
  g.add(bladeDisc)

  // 深灰下底盘
  const chassisMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.75, metalness: 0.15 })
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.44, 0.11), chassisMat)
  chassis.position.set(0, 0, 0.095)
  g.add(chassis)

  // 橙色主体外壳
  const shellMat = new THREE.MeshStandardMaterial({ color: 0xea580c, roughness: 0.38, metalness: 0.18 })
  const shell = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.38, 0.14), shellMat)
  shell.position.set(-0.01, 0, 0.19)
  g.add(shell)

  // 前部斜切鼻翼
  const nose = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.34, 0.09), shellMat)
  nose.position.set(0.28, 0, 0.16)
  nose.rotation.y = 0.28
  g.add(nose)

  // 前保险杠 + LED 灯条
  const bumper = new THREE.Mesh(
    new THREE.BoxGeometry(0.05, 0.38, 0.055),
    new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.6 }),
  )
  bumper.position.set(0.35, 0, 0.1)
  g.add(bumper)

  const led = new THREE.Mesh(
    new THREE.BoxGeometry(0.025, 0.22, 0.022),
    new THREE.MeshBasicMaterial({ color: 0x38bdf8 }),
  )
  led.position.set(0.37, 0, 0.13)
  g.add(led)

  // 顶盖黑色装饰板
  const topPlate = new THREE.Mesh(
    new THREE.BoxGeometry(0.36, 0.24, 0.025),
    new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.5, metalness: 0.25 }),
  )
  topPlate.position.set(-0.04, 0, 0.27)
  g.add(topPlate)

  // 顶置激光雷达塔 + 青色发光环
  const lidarBase = new THREE.Mesh(
    new THREE.CylinderGeometry(0.075, 0.085, 0.08, 24),
    new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.35, metalness: 0.4 }),
  )
  lidarBase.rotation.x = Math.PI / 2
  lidarBase.position.set(0.06, 0, 0.32)
  g.add(lidarBase)

  lidarRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.078, 0.012, 10, 24),
    new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.9 }),
  )
  lidarRing.position.set(0.06, 0, 0.335)
  g.add(lidarRing)

  // 四个轮子（后轮更大更宽，前轮略小）
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 })
  const hubMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.35, metalness: 0.6 })
  const wheelSpecs: [number, number, number, number][] = [
    [-0.18, 0.245, 0.105, 0.065],
    [-0.18, -0.245, 0.105, 0.065],
    [0.2, 0.225, 0.072, 0.05],
    [0.2, -0.225, 0.072, 0.05],
  ]
  for (const [wx, wy, rad, width] of wheelSpecs) {
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, width, 20), wheelMat)
    tire.position.set(wx, wy, rad)
    g.add(tire)
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.48, rad * 0.48, width + 0.008, 16), hubMat)
    hub.position.set(wx, wy, rad)
    g.add(hub)
  }

  // 朝向箭头（俯视时清晰分辨车头方向）
  const arrowShape = new THREE.Shape()
  arrowShape.moveTo(0.18, 0)
  arrowShape.lineTo(-0.04, 0.09)
  arrowShape.lineTo(0.01, 0)
  arrowShape.lineTo(-0.04, -0.09)
  arrowShape.closePath()
  const arrow = new THREE.Mesh(
    new THREE.ShapeGeometry(arrowShape),
    new THREE.MeshBasicMaterial({ color: 0xfef08a, side: THREE.DoubleSide }),
  )
  arrow.position.set(0.08, 0, 0.37)
  g.add(arrow)

  return g
}

/** 构造真实位姿对比标记（半透明绿框 + 中心圆点） */
function createTruthMarker(): THREE.Group {
  const g = new THREE.Group()
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.32, 0.37, 28),
    new THREE.MeshBasicMaterial({ color: 0x22c55e, transparent: true, opacity: 0.85, side: THREE.DoubleSide }),
  )
  ring.position.z = 0.03
  const boxGeo = new THREE.BoxGeometry(0.62, 0.42, 0.22)
  const edges = new THREE.LineSegments(
    new THREE.EdgesGeometry(boxGeo),
    new THREE.LineBasicMaterial({ color: 0x22c55e, transparent: true, opacity: 0.9 }),
  )
  boxGeo.dispose()
  edges.position.z = 0.14
  g.add(ring, edges)
  return g
}

/** 重建静态草坪环境：草坪底面、亮黄绿边界、花坛禁区 + 安全环、充电桩、坐标网格 */
function rebuildEnvironment() {
  if (!scene) return
  for (const child of [...envGroup.children]) {
    envGroup.remove(child)
    disposeObject(child)
  }
  if (gridHelper) {
    scene.remove(gridHelper)
    gridHelper.geometry.dispose()
    ;(gridHelper.material as THREE.Material).dispose()
    gridHelper = null
  }
  coverageMesh = null
  if (coverageTexture) {
    coverageTexture.dispose()
    coverageTexture = null
  }

  const c = props.config
  const { cx, cy, w, h } = lawnCenterAndSpan()

  // 1. 地面参考网格（类似 3.png / 1.png 延伸至草坪外围）
  const gridSize = Math.max(24, Math.ceil((Math.max(w, h) * 1.9 + 8) / 2) * 2)
  const majorColor = isDark.value ? 0x334155 : 0x9db4cc
  const minorColor = isDark.value ? 0x1e293b : 0xd5dfea
  gridHelper = new THREE.GridHelper(gridSize, gridSize, majorColor, minorColor)
  gridHelper.rotation.x = Math.PI / 2
  gridHelper.position.set(Math.round(cx), Math.round(cy), -0.025)
  const gm = gridHelper.material as THREE.LineBasicMaterial
  gm.transparent = true
  gm.opacity = isDark.value ? 0.55 : 0.72
  gm.depthWrite = false
  gridHelper.visible = layers.grid
  scene.add(gridHelper)

  // 2. 草坪台基（轻微厚度，立体感更强）
  const baseSlab = new THREE.Mesh(
    new THREE.BoxGeometry(w + 0.16, h + 0.16, 0.08),
    new THREE.MeshStandardMaterial({ color: 0x3b2f26, roughness: 0.95 }),
  )
  baseSlab.position.set(cx, cy, -0.042)
  envGroup.add(baseSlab)

  // 3. 草坪表面
  const grassTex = createGrassTexture(w, h)
  const lawnMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshStandardMaterial({ map: grassTex, roughness: 0.92, metalness: 0.02 }),
  )
  lawnMesh.position.set(cx, cy, 0)
  envGroup.add(lawnMesh)

  // 4. 覆盖栅格叠加层（动态 CanvasTexture）
  coverageCanvas = document.createElement('canvas')
  coverageCanvas.width = 256
  coverageCanvas.height = 256
  coverageTexture = new THREE.CanvasTexture(coverageCanvas)
  coverageTexture.magFilter = THREE.NearestFilter
  coverageTexture.minFilter = THREE.LinearFilter
  coverageMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ map: coverageTexture, transparent: true, opacity: 0.78, depthWrite: false }),
  )
  coverageMesh.position.set(cx, cy, 0.006)
  coverageMesh.visible = layers.coverage
  envGroup.add(coverageMesh)

  // 5. 亮黄绿草坪边界围边（参考 1.png）
  const borderMat = new THREE.MeshBasicMaterial({ color: 0xcbe838 })
  const bw = 0.075
  const bh = 0.035
  const topEdge = new THREE.Mesh(new THREE.BoxGeometry(w + bw * 2, bw, bh), borderMat)
  topEdge.position.set(cx, c.max_y + bw / 2, bh / 2)
  const botEdge = new THREE.Mesh(new THREE.BoxGeometry(w + bw * 2, bw, bh), borderMat)
  botEdge.position.set(cx, c.min_y - bw / 2, bh / 2)
  const leftEdge = new THREE.Mesh(new THREE.BoxGeometry(bw, h, bh), borderMat)
  leftEdge.position.set(c.min_x - bw / 2, cy, bh / 2)
  const rightEdge = new THREE.Mesh(new THREE.BoxGeometry(bw, h, bh), borderMat)
  rightEdge.position.set(c.max_x + bw / 2, cy, bh / 2)
  envGroup.add(topEdge, botEdge, leftEdge, rightEdge)

  // 6. 花坛禁区（参考 1.png：红褐色圆形花坛 + 外圈半透明黄色安全缓冲环）
  for (const zone of c.exclusions) {
    const bedGroup = new THREE.Group()
    bedGroup.position.set(zone.x, zone.y, 0)

    const outerRing = new THREE.Mesh(
      new THREE.RingGeometry(zone.radius, zone.radius + 0.42, 40),
      new THREE.MeshBasicMaterial({ color: 0xd97706, transparent: true, opacity: 0.26, side: THREE.DoubleSide, depthWrite: false }),
    )
    outerRing.position.z = 0.012
    bedGroup.add(outerRing)

    const rim = new THREE.Mesh(
      new THREE.CylinderGeometry(zone.radius + 0.04, zone.radius + 0.06, 0.14, 36),
      new THREE.MeshStandardMaterial({ color: 0x7c2d12, roughness: 0.85 }),
    )
    rim.rotation.x = Math.PI / 2
    rim.position.z = 0.07
    bedGroup.add(rim)

    const soil = new THREE.Mesh(
      new THREE.CylinderGeometry(zone.radius * 0.94, zone.radius * 0.96, 0.16, 36),
      new THREE.MeshStandardMaterial({ color: 0x991b1b, roughness: 0.9 }),
    )
    soil.rotation.x = Math.PI / 2
    soil.position.z = 0.08
    bedGroup.add(soil)

    envGroup.add(bedGroup)
  }

  // 7. 充电桩（蓝色底板 + 竖立桩体 + 绿色状态灯）
  const dockGroup = new THREE.Group()
  dockGroup.position.set(c.dock_x, c.dock_y, 0)
  const pad = new THREE.Mesh(
    new THREE.BoxGeometry(0.74, 0.62, 0.03),
    new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.5, metalness: 0.2 }),
  )
  pad.position.z = 0.015
  const pillar = new THREE.Mesh(
    new THREE.BoxGeometry(0.14, 0.5, 0.34),
    new THREE.MeshStandardMaterial({ color: 0x3b82f6, roughness: 0.4, metalness: 0.25 }),
  )
  pillar.position.set(-0.3, 0, 0.17)
  const dockLed = new THREE.Mesh(
    new THREE.BoxGeometry(0.03, 0.24, 0.04),
    new THREE.MeshBasicMaterial({ color: 0x34d399 }),
  )
  dockLed.position.set(-0.22, 0, 0.28)
  dockGroup.add(pad, pillar, dockLed)
  envGroup.add(dockGroup)

  updateCoverageTexture()
}

function updateCoverageTexture() {
  if (!coverageCanvas || !coverageTexture || !coverageMesh) return
  const grid = props.map?.grid
  const ctx = coverageCanvas.getContext('2d')
  if (!ctx) return

  if (!grid || grid.width <= 0 || grid.height <= 0) {
    ctx.clearRect(0, 0, coverageCanvas.width, coverageCanvas.height)
    coverageTexture.needsUpdate = true
    return
  }

  if (coverageCanvas.width !== grid.width || coverageCanvas.height !== grid.height) {
    coverageCanvas.width = grid.width
    coverageCanvas.height = grid.height
  }

  const img = ctx.createImageData(grid.width, grid.height)
  const buf = img.data
  for (let row = 0; row < grid.height; row++) {
    // Canvas y 向下，世界坐标 y 向上，翻转行序
    const canvasRow = grid.height - 1 - row
    for (let col = 0; col < grid.width; col++) {
      const value = grid.data[row * grid.width + col]
      const idx = (canvasRow * grid.width + col) * 4
      if (value === 100) {
        // 已割区域：明亮鲜草绿，与深绿未割草坪形成清晰割痕对比
        buf[idx] = 110
        buf[idx + 1] = 231
        buf[idx + 2] = 95
        buf[idx + 3] = 185
      } else if (value === 0) {
        buf[idx] = 0
        buf[idx + 1] = 0
        buf[idx + 2] = 0
        buf[idx + 3] = 0
      } else {
        // 禁区/边界外
        buf[idx] = 15
        buf[idx + 1] = 23
        buf[idx + 2] = 42
        buf[idx + 3] = 85
      }
    }
  }
  ctx.putImageData(img, 0, 0)
  coverageTexture.needsUpdate = true

  // 将覆盖层精准对齐 grid 的实际 origin 与尺寸
  const gw = grid.width * grid.resolution
  const gh = grid.height * grid.resolution
  coverageMesh.geometry.dispose()
  coverageMesh.geometry = new THREE.PlaneGeometry(gw, gh)
  coverageMesh.position.set(grid.origin[0] + gw / 2, grid.origin[1] + gh / 2, 0.008)
}

function makePathLine(color: number, linewidth: number): Line2 {
  const mat = new LineMaterial({ color, linewidth, transparent: true, opacity: 0.92 })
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
  line.visible = true
}

function updateDynamicObstacles() {
  for (const child of [...obstacleGroup.children]) {
    obstacleGroup.remove(child)
    disposeObject(child)
  }
  for (const obs of props.map?.obstacles || []) {
    if (!obs.active) continue
    const r = Math.max(0.18, obs.radius)
    const g = new THREE.Group()
    g.position.set(obs.x, obs.y, 0)

    const body = new THREE.Mesh(
      new THREE.CylinderGeometry(r * 0.85, r, 0.36, 24),
      new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.45, metalness: 0.1 }),
    )
    body.rotation.x = Math.PI / 2
    body.position.z = 0.18
    const halo = new THREE.Mesh(
      new THREE.RingGeometry(r, r + 0.14, 28),
      new THREE.MeshBasicMaterial({ color: 0xf87171, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }),
    )
    halo.position.z = 0.015
    g.add(body, halo)
    obstacleGroup.add(g)
  }
}

function syncMapData() {
  updateCoverageTexture()
  updatePathLine(coveragePlanLine, props.map?.coverage_plan, layers.plan, 0.045)
  updatePathLine(missionPlanLine, props.map?.mission_plan, layers.mission, 0.065)
  updateDynamicObstacles()

  const odom = props.map?.odom
  const truth = props.map?.ground_truth
  const displayPose = odom ?? truth
  if (mowerRobot) {
    mowerRobot.visible = true
    if (displayPose) {
      mowerRobot.position.set(displayPose.x, displayPose.y, 0)
      mowerRobot.rotation.z = displayPose.yaw
    } else {
      // 未启动仿真时将割草机器人模型停靠在充电桩位置作为预览
      mowerRobot.position.set(props.config.dock_x, props.config.dock_y, 0)
      mowerRobot.rotation.z = 0
    }
  }
  if (truthGhost) {
    truthGhost.visible = layers.truth && !!truth && !!odom
    if (truth) {
      truthGhost.position.set(truth.x, truth.y, 0)
      truthGhost.rotation.z = truth.yaw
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
  const { cx, cy, w, h } = lawnCenterAndSpan()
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
    followTarget.set(pose.x, pose.y, 0.2)
    hasFollowTarget = true
    orbit.target.copy(followTarget)
    persp.position.set(pose.x - Math.cos(pose.yaw) * 4.5, pose.y - Math.sin(pose.yaw) * 4.5, 3.6)
  } else {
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
  for (const line of [coveragePlanLine, missionPlanLine]) {
    if (line) (line.material as LineMaterial).resolution.set(w, h)
  }
}

function animate(ts: number) {
  raf = requestAnimationFrame(animate)
  if (!renderer || !scene || !persp || !ortho || !orbit || !pan) return

  // 割草刀盘缓慢旋转动画 + 雷达微呼吸
  if (bladeDisc) bladeDisc.rotation.z = ts * 0.006
  if (lidarRing) {
    const pulse = 0.72 + Math.sin(ts * 0.005) * 0.25
    ;(lidarRing.material as THREE.MeshBasicMaterial).opacity = pulse
  }

  // 跟随模式平滑追踪割草机
  if (mode.value === 'follow' && activePose.value) {
    const p = activePose.value
    if (!hasFollowTarget) {
      followTarget.set(p.x, p.y, 0.2)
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

watch(() => props.map, () => syncMapData())
watch(() => props.config, () => {
  rebuildEnvironment()
  syncMapData()
  resetView()
}, { deep: true })
watch(() => ({ ...layers }), () => {
  if (gridHelper) gridHelper.visible = layers.grid
  if (coverageMesh) coverageMesh.visible = layers.coverage
  syncMapData()
})
watch(isDark, () => updateSceneTheme())

onMounted(() => {
  const el = host.value
  if (!el) return
  // 注意：不要修改 THREE.Object3D.DEFAULT_UP（全局共享），否则会污染其他页面新建的相机/物体朝向。
  // 本场景 Z 轴朝上，仅对下面的 persp / ortho 相机单独设置 up。
  scene = new THREE.Scene()
  scene.background = new THREE.Color(isDark.value ? 0x0d1522 : 0xeef3f9)

  // 光照：柔和环境光 + 主日光方向光 + 补光
  const hemi = new THREE.HemisphereLight(0xf8fafc, 0x1e3a24, 1.1)
  const dir = new THREE.DirectionalLight(0xffffff, 1.25)
  dir.position.set(10, -14, 22)
  const fill = new THREE.DirectionalLight(0xbae6fd, 0.35)
  fill.position.set(-12, 10, 10)
  scene.add(hemi, dir, fill)

  persp = new THREE.PerspectiveCamera(44, 1, 0.05, 300)
  persp.up.set(0, 0, 1)
  ortho = new THREE.OrthographicCamera(-ORTHO_HALF, ORTHO_HALF, ORTHO_HALF, -ORTHO_HALF, 0.1, 300)
  ortho.up.set(0, 0, 1)

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.outputColorSpace = THREE.SRGBColorSpace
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
  pan.enabled = false

  coveragePlanLine = makePathLine(0xf59e0b, 2.2)
  missionPlanLine = makePathLine(0x2563eb, 2.8)
  mowerRobot = createMowerModel()
  mowerRobot.visible = false
  truthGhost = createTruthMarker()
  truthGhost.visible = false

  scene.add(envGroup, obstacleGroup, coveragePlanLine, missionPlanLine, mowerRobot, truthGhost)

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
  <div class="mmc-wrap" :class="{ expanded }">
    <Teleport to="body" :disabled="!expanded">
      <div v-if="expanded" class="mmc-backdrop" @click="toggleExpand" />
      <div class="mmc" :class="{ expanded }">
        <div class="mmc-stage">
        <div ref="host" class="mmc-viewport" />

        <!-- 左上角图层开关（参考 3.png 风格） -->
        <div class="mmc-hud tl">
          <button
            v-for="item in LAYERS" :key="item.id" type="button"
            class="mmc-pill" :class="[item.id, { on: layers[item.id] }]"
            :aria-pressed="layers[item.id]"
            @click="layers[item.id] = !layers[item.id]"
          >
            <i class="sw" :class="item.id" />{{ t(item.labelKey) }}
          </button>
        </div>

        <!-- 右上角视角切换 + 缩放/复位/放大恢复选框 -->
        <div class="mmc-hud tr">
          <div class="mmc-seg">
            <button
              v-for="m in MODES" :key="m.id" type="button"
              :class="{ on: mode === m.id }"
              @click="setMode(m.id)"
            >
              {{ t(m.labelKey) }}
            </button>
          </div>
          <button type="button" class="mmc-icon-btn" :title="t('mission.map.zoomIn')" @click="zoomIn">
            <el-icon :size="15"><ZoomIn /></el-icon>
          </button>
          <button type="button" class="mmc-icon-btn" :title="t('mission.map.zoomOut')" @click="zoomOut">
            <el-icon :size="15"><ZoomOut /></el-icon>
          </button>
          <button type="button" class="mmc-icon-btn" :title="t('mission.map.resetView')" @click="resetView">
            <el-icon :size="15"><Aim /></el-icon>
          </button>
          <button
            type="button" class="mmc-icon-btn"
            :title="expanded ? t('mission.map.restore') : t('mission.map.expand')"
            @click="toggleExpand"
          >
            <el-icon :size="15">
              <ScaleToOriginal v-if="expanded" />
              <FullScreen v-else />
            </el-icon>
          </button>
        </div>

        <!-- 左下角实时位姿 HUD -->
        <div v-if="activePose" class="mmc-hud bl mono">
          <span><i>x</i>{{ activePose.x.toFixed(2) }}</span>
          <span><i>y</i>{{ activePose.y.toFixed(2) }}</span>
          <span><i>θ</i>{{ ((activePose.yaw * 180) / Math.PI).toFixed(0) }}°</span>
        </div>

        <!-- 无实时数据提示条（不遮挡 3D 草坪预览） -->
        <div v-if="!hasLiveData" class="mmc-hud br">
          <span class="mmc-wait-tag">{{ t('mission.map.noData') }}</span>
        </div>
      </div>

      <div class="mmc-legend">
        <span><i class="sw covered" />{{ t('mission.map.covered') }}</span>
        <span><i class="sw free" />{{ t('mission.map.free') }}</span>
        <span><i class="sw plan" />{{ t('mission.map.plan') }}</span>
        <span><i class="sw mission" />{{ t('mission.map.missionPlan') }}</span>
        <span><i class="sw robot" />{{ t('mission.map.robot') }}</span>
        <span><i class="sw truth" />{{ t('mission.map.truth') }}</span>
        <span><i class="sw obstacle" />{{ t('mission.map.obstacle') }}</span>
        <span><i class="sw exclusion" />{{ t('mission.map.exclusion') }}</span>
        <span><i class="sw dock" />{{ t('mission.map.dock') }}</span>
      </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.mmc-wrap {
  position: relative;
}
.mmc-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1990;
  background: rgba(8, 13, 24, 0.56);
  backdrop-filter: blur(6px);
}
.mmc {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.mmc.expanded {
  position: fixed;
  inset: 22px;
  z-index: 2000;
  padding: 14px;
  border-radius: 18px;
  background: var(--glass-strong);
  backdrop-filter: var(--blur);
  box-shadow: 0 24px 64px -18px rgba(0, 0, 0, 0.45), inset 0 0 0 1px var(--hairline);
}
.mmc-stage {
  position: relative;
  width: 100%;
  height: 340px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.mmc.expanded .mmc-stage {
  flex: 1;
  height: auto;
  min-height: 0;
}
.mmc-viewport {
  width: 100%;
  height: 100%;
  cursor: grab;
}
.mmc-viewport:active {
  cursor: grabbing;
}
.mmc-hud {
  position: absolute;
  z-index: 3;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  pointer-events: none;
}
.mmc-hud > * {
  pointer-events: auto;
}
.mmc-hud.tl {
  top: 10px;
  left: 10px;
  flex-wrap: wrap;
  max-width: 55%;
}
.mmc-hud.tr {
  top: 10px;
  right: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}
.mmc-hud.bl {
  left: 10px;
  bottom: 10px;
  gap: 10px;
  padding: 4px 10px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.78);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  color: var(--ink);
}
.mmc-hud.bl i {
  font-style: normal;
  color: var(--accent);
  margin-right: 4px;
}
.mmc-hud.br {
  right: 10px;
  bottom: 10px;
}
.mmc-wait-tag {
  padding: 4px 10px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.78);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
  color: var(--ink-2);
}
.mmc-pill {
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
.mmc-pill.on {
  color: var(--ink);
  background: rgba(var(--paper-rgb), 0.92);
  box-shadow: inset 0 0 0 1px rgba(var(--accent-rgb), 0.28), 0 4px 10px -6px rgba(var(--accent-rgb), 0.45);
}
.mmc-seg {
  display: inline-flex;
  padding: 2px;
  border-radius: 9px;
  background: rgba(var(--paper-rgb), 0.72);
  backdrop-filter: blur(10px);
  box-shadow: inset 0 0 0 1px var(--hairline);
}
.mmc-seg button {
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
.mmc-seg button.on {
  background: var(--paper);
  color: var(--accent);
  font-weight: 600;
  box-shadow: 0 1px 4px -1px rgba(var(--shade-rgb), 0.25);
}
.mmc-icon-btn {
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
.mmc-icon-btn:hover {
  color: var(--accent);
  background: rgba(var(--paper-rgb), 0.95);
}
.mmc-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  font-size: 11.5px;
  color: var(--ink-2);
}
.mmc-legend span {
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
.sw.coverage, .sw.covered { background: #6ee75f; }
.sw.free { background: #2d6a32; box-shadow: inset 0 0 0 1px #cbe838; }
.sw.plan { background: #f59e0b; height: 3px; border-radius: 2px; }
.sw.mission { background: #2563eb; height: 3px; border-radius: 2px; }
.sw.robot { background: #ea580c; border-radius: 2px; }
.sw.truth { background: #22c55e; border-radius: 50%; }
.sw.grid { background: #9db4cc; }
.sw.obstacle { background: rgba(239, 68, 68, 0.7); box-shadow: inset 0 0 0 1px #ef4444; border-radius: 50%; }
.sw.exclusion { background: #991b1b; box-shadow: 0 0 0 1.5px rgba(217, 119, 6, 0.7); border-radius: 50%; }
.sw.dock { background: #3b82f6; border-radius: 2px; }
</style>