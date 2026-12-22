// 四足机器狗仿真数值与状态格式化工具
export function fmtNum(value: number | null | undefined, digits = 2, suffix = ''): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${Number(value).toFixed(digits)}${suffix}`
}

export function fmtTime(ts: number | null | undefined): string {
  if (!ts) return '—'
  return new Date(ts * 1000).toLocaleTimeString('zh-CN', { hour12: false })
}

export function fmtDuration(sec: number | null | undefined): string {
  if (sec === null || sec === undefined || Number.isNaN(sec)) return '—'
  const s = Math.max(0, Number(sec))
  if (s < 60) return `${s.toFixed(1)}s`
  const m = Math.floor(s / 60)
  const r = Math.round(s % 60)
  return `${m}m ${r}s`
}

export function safetyTagType(mode?: string | null): 'success' | 'warning' | 'danger' | 'info' {
  if (mode === 'READY') return 'success'
  if (mode === 'WARNING') return 'warning'
  if (mode === 'SAFE_STOP') return 'danger'
  return 'info'
}

export function healthTagType(state?: string | null): 'success' | 'warning' | 'danger' | 'info' {
  if (!state) return 'info'
  const up = state.toUpperCase()
  if (['NOMINAL', 'NORMAL', 'HEALTHY', 'STABLE', 'READY', 'PASSED', 'COMPLETED'].includes(up)) return 'success'
  if (['DEGRADED', 'WARNING', 'DERATED', 'FALLBACK', 'CHARGING', 'PAUSED', 'RUNNING'].includes(up)) return 'warning'
  if (['UNSAFE', 'STALE', 'CRITICAL', 'PROTECTED', 'FALLEN', 'UNSTABLE', 'SAFE_STOP', 'FAILED'].includes(up)) return 'danger'
  return 'info'
}
