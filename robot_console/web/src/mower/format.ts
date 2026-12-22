// 割草仿真页面共用的小工具：数值格式化、时间、状态颜色
import type * as MowerMessagesModule from './messages'

export type MowerMessagesType = (typeof MowerMessagesModule.mowerMessages)['zh-CN']
export function pct(value: number | null | undefined, digits = 1): string {
  if (value == null || !Number.isFinite(value)) return '—'
  return `${(value * 100).toFixed(digits)}%`
}

export function num(value: number | null | undefined, digits = 2): string {
  if (value == null || !Number.isFinite(value)) return '—'
  return value.toFixed(digits)
}

export function distance(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value)) return '—'
  return value > 100 ? '∞' : `${value.toFixed(2)} m`
}

export function duration(seconds: number | null | undefined): string {
  if (seconds == null || !Number.isFinite(seconds)) return '—'
  if (seconds < 60) return `${seconds.toFixed(1)} s`
  const minutes = Math.floor(seconds / 60)
  const rest = Math.round(seconds - minutes * 60)
  return `${minutes} 分 ${rest} 秒`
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

export type ChipTone = 'success' | 'warning' | 'danger' | 'info' | 'primary'

export function missionTone(state: string | null | undefined): ChipTone {
  switch ((state || '').toUpperCase()) {
    case 'COMPLETED':
    case 'MOWING':
    case 'NAVIGATING':
    case 'CLEAR':
      return 'success'
    case 'PLANNING':
    case 'PAUSED':
    case 'BLOCKED':
    case 'AVOIDING':
    case 'SLOW':
    case 'REPLANNING':
    case 'RECOVERING':
    case 'RESUMING':
    case 'RETURNING_TO_DOCK':
    case 'CHARGING':
    case 'FINAL_RETURN':
      return 'warning'
    case 'ABORTED':
    case 'FAILED':
    case 'STOP':
    case 'STALE':
      return 'danger'
    case 'CANCELED':
    case 'IDLE':
    default:
      return 'info'
  }
}

export function jobTone(state: string | null | undefined): ChipTone {
  switch (state) {
    case 'succeeded': return 'success'
    case 'running': return 'primary'
    case 'failed': return 'danger'
    default: return 'info'
  }
}

export function jobStateText(state: string, t: (key: string) => string): string {
  if (state === 'running') return t('common.job.running')
  if (state === 'succeeded') return t('common.job.succeeded')
  if (state === 'failed') return t('common.job.failed')
  if (state === 'canceled') return t('common.job.canceled')
  return state
}
