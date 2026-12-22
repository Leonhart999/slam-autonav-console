// 四足机器狗仿真页面共用轮询钩子：实时状态、3D 场景快照、自动化测试任务
import { onMounted, onUnmounted, ref, type Ref } from 'vue'
import { errorText } from '@/messages'
import { quadrupedApi } from './api'
import type { QuadrupedJob, QuadrupedMapSnapshot, QuadrupedStatus } from './types'

export function useQuadrupedStatus(intervalMs = 1000) {
  const status: Ref<QuadrupedStatus | null> = ref(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      status.value = await quadrupedApi.status()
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

export function useQuadrupedMap(active: Ref<boolean> | (() => boolean), intervalMs = 220) {
  const map: Ref<QuadrupedMapSnapshot | null> = ref(null)
  let timer: number | undefined
  let busy = false
  const isActive = () => (typeof active === 'function' ? active() : active.value)

  async function refresh() {
    if (busy) return
    busy = true
    try {
      map.value = await quadrupedApi.map()
    } catch {
      // 3D 快照刷新失败不影响主页面
    } finally {
      busy = false
    }
  }

  onMounted(() => {
    void refresh()
    timer = window.setInterval(() => {
      if (isActive() || !map.value) void refresh()
    }, intervalMs)
  })
  onUnmounted(() => window.clearInterval(timer))
  return { map, refresh }
}

export function useQuadrupedJobs(kinds: string[], intervalMs = 1500) {
  const jobs: Ref<QuadrupedJob[]> = ref([])
  const detail: Ref<QuadrupedJob | null> = ref(null)
  const activeId = ref<string | null>(null)
  const selectedId = ref<string | null>(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      const res = await quadrupedApi.jobs()
      const filtered = res.jobs.filter((j) => kinds.includes(j.kind))
      jobs.value = filtered
      const running = res.active_job_id && filtered.some((j) => j.id === res.active_job_id) ? res.active_job_id : null
      activeId.value = running
      const target = running
        ?? (selectedId.value && filtered.some((j) => j.id === selectedId.value) ? selectedId.value : null)
        ?? filtered[0]?.id
        ?? null
      if (target) {
        selectedId.value = target
        detail.value = await quadrupedApi.job(target)
      } else {
        detail.value = null
      }
      error.value = ''
    } catch (e) {
      error.value = errorText(e)
    } finally {
      busy = false
    }
  }

  async function show(id: string) {
    selectedId.value = id
    try {
      detail.value = await quadrupedApi.job(id)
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
