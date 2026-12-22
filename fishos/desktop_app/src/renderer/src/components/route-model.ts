import type { RegionDocument } from '../../../shared/regions'

export interface RouteStop {
  regionId: string
  name: string
  dwell: number
  capture?: boolean
  yaw?: number
}
export interface RouteDraft {
  id: string
  name: string
  mapPath: string
  mapRevision: string
  revision: string
  waypoints: RouteStop[]
  repeat: number
  timeout: number
  totalTimeout: number
}
export const emptyRoute = (): RouteDraft => ({
  id: '',
  name: '巡航路线',
  mapPath: '',
  mapRevision: '',
  revision: '',
  waypoints: [],
  repeat: 1,
  timeout: 180,
  totalTimeout: 3600,
})
export function routeMatches(route: RouteDraft, document: RegionDocument): boolean {
  return (
    route.mapPath === document.path &&
    route.mapRevision === document.mapRevision &&
    route.revision === document.revision
  )
}
export function validRoute(route: RouteDraft, document: RegionDocument | null): boolean {
  return (
    !!document &&
    routeMatches(route, document) &&
    !!route.name.trim() &&
    route.name.length <= 48 &&
    route.waypoints.length >= 2 &&
    route.waypoints.length <= 20 &&
    route.waypoints.every(
      (stop) =>
        (stop.capture === undefined || typeof stop.capture === 'boolean') &&
        Number.isFinite(stop.dwell) &&
        stop.dwell >= 0 &&
        stop.dwell <= 300 &&
        (stop.yaw === undefined || (Number.isFinite(stop.yaw) && Math.abs(stop.yaw) <= Math.PI)) &&
        document.regions.some(
          (r) => r.id === stop.regionId && r.target && (!r.kind || r.kind === 'work'),
        ),
    ) &&
    Number.isInteger(route.repeat) &&
    route.repeat >= 1 &&
    route.repeat <= 100 &&
    Number.isFinite(route.timeout) &&
    route.timeout >= 10 &&
    route.timeout <= 1800 &&
    Number.isFinite(route.totalTimeout) &&
    route.totalTimeout >= 10 &&
    route.totalTimeout <= 86400
  )
}
