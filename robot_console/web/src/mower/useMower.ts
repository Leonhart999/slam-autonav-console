// 割草仿真页面共用的数据轮询：实时状态、平面地图、测试任务列表
import { onMounted, onUnmounted, ref, type Ref } from 'vue'
import { errorText } from '@/messages'
import { mowerApi } from './api'
import type { MowerJob, MowerJobSummary, MowerMapSnapshot, MowerStatus } from './types'

export function useMowerStatus(intervalMs = 1000) {
  const status: Ref<MowerStatus | null> = ref(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      status.value = await mowerApi.status()
      error.value = ''
    } catch (e) {
      error.value = errorText(e)
    } finally {
      busy = false
    }
  }

  onMounted(() => {
    void refresh()
    timer = window.setInterval(() => void refresh(), intervalMs)
  })
  onUnmounted(() => window.clearInterval(timer))
  return { status, error, refresh }
}

export function useMowerMap(active: Ref<boolean> | (() => boolean), intervalMs = 500) {
  const map: Ref<MowerMapSnapshot | null> = ref(null)
  let timer: number | undefined
  let busy = false
  const isActive = () => (typeof active === 'function' ? active() : active.value)

  async function refresh() {
    if (busy || !isActive()) return
    busy = true
    try {
      map.value = await mowerApi.map()
    } catch {
      // 地图预览失败不影响主页面
    } finally {
      busy = false
    }
  }

  onMounted(() => {
    void refresh()
    timer = window.setInterval(() => void refresh(), intervalMs)
  })
  onUnmounted(() => window.clearInterval(timer))
  return { map, refresh }
}

export function useMowerJobs(kinds: string[], intervalMs = 1500) {
  const jobs: Ref<MowerJobSummary[]> = ref([])
  const detail: Ref<MowerJob | null> = ref(null)
  const activeId = ref<string | null>(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      const res = await mowerApi.jobs()
      const filtered = res.jobs.filter((j) => kinds.includes(j.kind))
      jobs.value = filtered
      const running = res.active && filtered.some((j) => j.id === res.active) ? res.active : null
      activeId.value = running
      const target = running ?? filtered[0]?.id ?? null
      if (target) detail.value = await mowerApi.job(target)
      else detail.value = null
      error.value = ''
    } catch (e) {
      error.value = errorText(e)
    } finally {
      busy = false
    }
  }

  async function show(id: string) {
    try {
      detail.value = await mowerApi.job(id)
    } catch (e) {
      error.value = errorText(e)
    }
  }

  onMounted(() => {
    void refresh()
    timer = window.setInterval(() => void refresh(), intervalMs)
  })
  onUnmounted(() => window.clearInterval(timer))
  return { jobs, detail, activeId, error, refresh, show }
}
