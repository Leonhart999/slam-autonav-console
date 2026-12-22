// 实车状态仓库：维护 WebSocket 订阅（robot / robot_map 流）并把 fishos 设备桥接的状态提供给页面。
import { defineStore } from 'pinia'
import { ref, shallowRef } from 'vue'
import { useStatusStore } from '@/stores/status'
import { robotApi } from './api'
import {
  initialCameraState, initialRobotState, type CameraState, type MapFrame, type RobotAvailability,
  type RobotProcess, type RobotSnapshot, type RobotState,
} from './types'

function message(e: unknown): string {
  if (e && typeof e === 'object' && 'coded' in e) {
    const coded = (e as { coded: { code: string; params: Record<string, unknown> } }).coded
    if (coded.code === 'fishos_error') return String(coded.params.message ?? '')
  }
  return e instanceof Error ? e.message : String(e)
}

export const useRobotStore = defineStore('robot', () => {
  const status = useStatusStore()
  const state = ref<RobotState>(initialRobotState())
  const map = shallowRef<MapFrame | null>(null)
  const camera = ref<CameraState>(initialCameraState())
  const process = ref<RobotProcess>('stopped')
  const error = ref('')
  const started = ref(false)
  const available = ref<RobotAvailability | null>(null)
  const stderr = ref<string[]>([])
  const lastMessageAt = ref(0)
  let attached = false
  let ensurePromise: Promise<void> | null = null

  function apply(snapshot: Partial<RobotSnapshot> & { process?: RobotProcess }) {
    if (snapshot.state) state.value = snapshot.state
    if ('map' in snapshot) map.value = snapshot.map ?? null
    if (snapshot.camera) camera.value = snapshot.camera
    if (snapshot.process) process.value = snapshot.process
    if (snapshot.error !== undefined) error.value = snapshot.error
    if (snapshot.started !== undefined) started.value = snapshot.started
    if (snapshot.available) available.value = snapshot.available
    if (snapshot.stderr) stderr.value = snapshot.stderr
    lastMessageAt.value = Date.now()
  }

  function attach() {
    if (attached) return
    attached = true
    status.addJsonHandler((msg) => {
      if (msg.type === 'robot') apply(msg as unknown as RobotSnapshot)
      else if (msg.type === 'robot_map') map.value = (msg.map as MapFrame | null) ?? null
    })
  }

  async function refresh() {
    try {
      apply(await robotApi.state())
    } catch (e) {
      error.value = message(e)
    }
  }

  /** 进入实车页面时调用：连接 WebSocket 的 robot 流；可用时自动启动 fishos 设备服务。 */
  function ensure(): Promise<void> {
    attach()
    status.connect()
    status.subscribe('robot')
    if (ensurePromise) return ensurePromise
    ensurePromise = (async () => {
      await refresh()
      if (available.value?.ok && !started.value && process.value === 'stopped') {
        try {
          apply(await robotApi.startBridge())
        } catch (e) {
          error.value = message(e)
        }
      }
    })()
    return ensurePromise
  }

  async function startBridge() {
    try {
      apply(await robotApi.startBridge())
    } catch (e) {
      error.value = message(e)
      throw e
    }
  }

  async function stopBridge() {
    try {
      apply(await robotApi.stopBridge())
    } catch (e) {
      error.value = message(e)
      throw e
    }
  }

  function setCamera(next: CameraState) {
    camera.value = next
  }

  return { state, map, camera, process, error, started, available, stderr, lastMessageAt, ensure, refresh, startBridge, stopBridge, apply, setCamera }
})
