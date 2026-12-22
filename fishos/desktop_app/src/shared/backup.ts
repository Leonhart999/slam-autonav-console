export interface BackupRoute {
  id: string
  name: string
  mapPath: string
  mapRevision: string
  revision: string
  waypoints: { regionId: string; name: string; dwell: number; capture?: boolean; yaw?: number }[]
  repeat: number
  timeout: number
  totalTimeout: number
}
export interface BackupSummary {
  maps: { name: string; regions: number; routes: number }[]
  routeCount: number
  warnings: string[]
  createdAt: string
}
export interface BackupPreview extends BackupSummary {
  token: string
  filename: string
}
export interface BackupExport extends BackupSummary {
  path: string
}
export interface BackupRestore {
  directory: string
  maps: string[]
  routes: BackupRoute[]
  warnings: string[]
}
export const routeStorageKey = 'fanmao.navigation.routes.v2'
