// 仓储仿真通用格式化与状态色调工具

export type ChipTone = 'success' | 'warning' | 'danger' | 'info' | 'primary'

export function num(value: number | null | undefined, digits = 2): string {
  if (value == null || !Number.isFinite(value)) return '—'
  return value.toFixed(digits)
}

export function pct(value: number | null | undefined, digits = 0): string {
  if (value == null || !Number.isFinite(value)) return '—'
  return `${(value * 100).toFixed(digits)}%`
}

export function duration(seconds: number | null | undefined): string {
  if (seconds == null || !Number.isFinite(seconds)) return '—'
  if (seconds < 60) return `${seconds.toFixed(1)} s`
  const m = Math.floor(seconds / 60)
  const s = Math.round(seconds - m * 60)
  return `${m}m ${s}s`
}

export function clockTime(ts: number | null | undefined): string {
  if (!ts) return '—'
  const d = new Date(ts * 1000)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

export function dateTime(ts: number | null | undefined): string {
  if (!ts) return '—'
  const d = new Date(ts * 1000)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getMonth() + 1}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

export function missionTone(state: string | null | undefined): ChipTone {
  switch ((state || '').toUpperCase()) {
    case 'COMPLETED':
    case 'RUNNING':
    case 'LOCALIZED':
      return 'success'
    case 'PAUSED':
    case 'INITIALIZING':
    case 'UNCERTAIN':
      return 'warning'
    case 'FAILED':
    case 'REJECTED':
    case 'STALE':
      return 'danger'
    case 'CANCELED':
    case 'IDLE':
    default:
      return 'info'
  }
}

export function jobTone(status: string | null | undefined): ChipTone {
  switch (status) {
    case 'passed':
    case 'succeeded':
      return 'success'
    case 'running':
      return 'primary'
    case 'failed':
      return 'danger'
    case 'canceled':
    case 'interrupted':
      return 'warning'
    default:
      return 'info'
  }
}
