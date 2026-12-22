// 仓储仿真页面共用的数据轮询：实时状态、2D 仓库地图、测试任务列表
import { onMounted, onUnmounted, ref, type Ref } from 'vue'
import { errorText } from '@/messages'
import { warehouseApi } from './api'
import type { WarehouseJob, WarehouseJobSummary, WarehouseMapSnapshot, WarehouseStatus } from './types'

export function useWarehouseStatus(intervalMs = 1000) {
  const status: Ref<WarehouseStatus | null> = ref(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      status.value = await warehouseApi.status()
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

export function useWarehouseMap(active: Ref<boolean> | (() => boolean), intervalMs = 350) {
  const map: Ref<WarehouseMapSnapshot | null> = ref(null)
  let timer: number | undefined
  let busy = false
  const isActive = () => (typeof active === 'function' ? active() : active.value)

  async function refresh() {
    if (busy || !isActive()) return
    busy = true
    try {
      map.value = await warehouseApi.map()
    } catch {
      // 地图刷新失败不影响主页面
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

export function useWarehouseJobs(kinds: string[], intervalMs = 1500) {
  const jobs: Ref<WarehouseJobSummary[]> = ref([])
  const detail: Ref<WarehouseJob | null> = ref(null)
  const activeId = ref<string | null>(null)
  const selectedId = ref<string | null>(null)
  const error = ref('')
  let timer: number | undefined
  let busy = false

  async function refresh() {
    if (busy) return
    busy = true
    try {
      const res = await warehouseApi.jobs()
      const filtered = res.jobs.filter((j) => kinds.includes(j.kind))
      jobs.value = filtered
      const running = res.active_id && filtered.some((j) => j.id === res.active_id) ? res.active_id : null
      activeId.value = running
      const target = running
        ?? (selectedId.value && filtered.some((j) => j.id === selectedId.value) ? selectedId.value : null)
        ?? filtered[0]?.id
        ?? null
      if (target) {
        selectedId.value = target
        detail.value = await warehouseApi.job(target)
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
      detail.value = await warehouseApi.job(id)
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
