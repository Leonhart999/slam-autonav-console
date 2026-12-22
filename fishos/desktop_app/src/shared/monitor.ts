export type MonitorKind = 'node' | 'topic' | 'service' | 'action'
export interface MonitorResource {
  kind: MonitorKind
  name: string
  types: string[]
  publishers: number | null
  subscribers: number | null
}
export interface MonitorEndpoint {
  node: string
  role: string
  qos?: Record<string, string | number>
}
export interface MonitorDetail {
  resource: MonitorResource
  endpoints: MonitorEndpoint[]
  relations: { kind: MonitorKind; name: string; types: string[]; role: string }[]
  error: string
}
export interface MonitorSample {
  topic: string
  type: string
  receivedAt: number | null
  ageMs: number | null
  count: number
  hz: number
  trend: { time: number; hz: number }[]
  message: unknown
  error: string
}
export interface MonitorSnapshot {
  capturedAt: number
  graphAt: number
  domainId: number
  resources: MonitorResource[]
  detail: MonitorDetail | null
  sample: MonitorSample | null
  truncated: boolean
  error: string
}
