export type EnvironmentAction = 'system' | 'ros' | 'nav' | 'agent' | 'lidar' | 'interfaces'
export interface EnvironmentReport {
  context?: { label: string; detail: string }[]
  supported: boolean
  system: string
  workspace: string
  checkedAt: string
  items: {
    id: string
    label: string
    status: 'ready' | 'missing'
    action: EnvironmentAction
    detail: string
  }[]
}
export interface EnvironmentJob {
  progress?: { step: number; total: number; label: string }
  status: 'idle' | 'running' | 'success' | 'error'
  message: string
  log: string
  logPath?: string
}
