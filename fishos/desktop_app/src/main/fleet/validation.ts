import { isIP } from 'node:net'
import { isAbsolute } from 'node:path'
import type { FleetPlan, FleetState, FleetVehicle, FleetResource } from '../../shared/fleet'
import type { ParkingPose } from '../../shared/regions'

export function text(value: unknown, label: string, max = 80): asserts value is string {
  if (typeof value !== 'string' || !value.trim() || value.length > max) throw Error(`${label}无效`)
}
export function validPose(pose: ParkingPose) {
  if (
    !pose ||
    ![pose.x, pose.y, pose.yaw].every(Number.isFinite) ||
    Math.abs(pose.x) > 100000 ||
    Math.abs(pose.y) > 100000 ||
    Math.abs(pose.yaw) > Math.PI * 2
  )
    throw Error('位置或朝向无效')
}
export function validateVehicle(v: FleetVehicle, all: FleetVehicle[]) {
  if (!v || !/^[a-zA-Z0-9_-]{1,40}$/.test(v.id))
    throw Error('车辆编号仅支持字母、数字、下划线和短横线')
  text(v.name, '车辆名称', 40)
  if (!['real', 'simulated'].includes(v.mode)) throw Error('车辆类型无效')
  if (!Number.isInteger(v.domainId) || v.domainId < 1 || v.domainId > 101)
    throw Error('车队 Domain 请选择 1～101')
  if (![v.agentPort, v.lidarPort].every((n) => Number.isInteger(n) && n >= 1024 && n <= 65535))
    throw Error('设备端口请选择 1024～65535')
  if (v.mode === 'real') {
    if ([v.robotIp, v.lidarIp].some((ip) => isIP(ip) !== 4 || /^(127\.|0\.|224\.|255\.)/.test(ip)))
      throw Error('请填写底盘和雷达的有效局域网 IPv4 地址')
    if (!isAbsolute(v.workspace) || v.workspace.length > 500 || /[\r\n\0]/.test(v.workspace))
      throw Error('底盘工作区必须是绝对路径')
    for (const other of all.filter((o) => o.id !== v.id && o.mode === 'real')) {
      if (
        other.domainId === v.domainId ||
        other.agentPort === v.agentPort ||
        other.lidarPort === v.lidarPort ||
        other.robotIp === v.robotIp ||
        other.lidarIp === v.lidarIp
      )
        throw Error('实车 Domain、端口和设备 IP 不能与已有车辆重复')
    }
  }
  if (all.length >= 20 && !all.some((o) => o.id === v.id))
    throw Error('最多登记 20 台，首期按约 5 台验收')
}
export function validatePlan(p: FleetPlan, state: FleetState) {
  if (!p || !['real', 'simulated'].includes(p.mode)) throw Error('流程类型无效')
  text(p.name, '流程名称')
  if (!Number.isInteger(p.timeout) || p.timeout < 30 || p.timeout > 86400)
    throw Error('流程超时应为 30～86400 秒')
  if (!Array.isArray(p.lanes) || !p.lanes.length || p.lanes.length > 5)
    throw Error('流程需要 1～5 个车辆角色')
  const ids = new Set<string>(),
    emitted = new Set<string>(),
    awaited = new Set<string>()
  for (const lane of p.lanes) {
    text(lane.id, '角色编号')
    text(lane.name, '角色名称', 40)
    if (ids.has(lane.id)) throw Error('角色编号重复')
    ids.add(lane.id)
    if (
      lane.vehicleId !== 'auto' &&
      !state.vehicles.some((v) => v.id === lane.vehicleId && v.mode === p.mode)
    )
      throw Error('角色车辆不存在或模式不同')
    if (!Array.isArray(lane.steps) || !lane.steps.length || lane.steps.length > 50)
      throw Error('每个角色需要 1～50 个步骤')
    const steps = new Set<string>(),
      held = new Set<string>()
    for (const s of lane.steps) {
      text(s.id, '步骤编号')
      text(s.name, '步骤名称')
      if (steps.has(s.id)) throw Error('步骤编号重复')
      steps.add(s.id)
      if (s.kind === 'navigate') {
        if (!state.stations.some((t) => t.id === s.stationId)) throw Error('导航站点不存在')
      } else if (s.kind === 'wait') {
        if (!Number.isFinite(s.seconds) || s.seconds < 0.1 || s.seconds > 3600)
          throw Error('等待时间应为 0.1～3600 秒')
      } else if (s.kind === 'emit' || s.kind === 'await') {
        text(s.signal, '事件名称', 60)
        ;(s.kind === 'emit' ? emitted : awaited).add(s.signal)
      } else if (s.kind === 'acquire' || s.kind === 'release') {
        if (!state.resources.some((r) => r.id === s.resourceId)) throw Error('共享区域不存在')
        if (s.kind === 'acquire') {
          if (held.has(s.resourceId) || held.size) throw Error('同一角色一次只允许占用一个共享区域')
          held.add(s.resourceId)
        } else if (!held.delete(s.resourceId)) throw Error('释放区域前必须先申请')
      } else if (s.kind !== 'confirm') throw Error('步骤类型无效')
    }
    if (held.size) throw Error('流程结束前必须安排释放区域')
  }
  for (const signal of awaited)
    if (!emitted.has(signal)) throw Error(`事件「${signal}」缺少发送步骤`)
  const assigned = p.lanes.map((l) => l.vehicleId).filter((id) => id !== 'auto')
  if (new Set(assigned).size !== assigned.length) throw Error('同一流程的角色必须分配不同车辆')
  if (p.mode === 'real' && (!state.map || state.map.path === 'demo'))
    throw Error('请先载入实际场地地图')
  if (p.mode === 'simulated' && !state.map) throw Error('请先载入模拟场地地图')
}
// Conservative release: the robot centre must be outside the polygon with a
// 30 cm margin. Stale/unknown positions are never evidence of an empty region.
export function clearOf(p: ParkingPose | null, resource: FleetResource, margin = 0.3) {
  if (!p) return false
  let inside = false
  const pts = resource.polygon
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [x, y] = pts[i],
      [u, v] = pts[j]
    if (y > p.y !== v > p.y && p.x < ((u - x) * (p.y - y)) / (v - y) + x) inside = !inside
    const dx = u - x,
      dy = v - y
    const t = Math.max(0, Math.min(1, ((p.x - x) * dx + (p.y - y) * dy) / (dx * dx + dy * dy || 1)))
    if (Math.hypot(p.x - x - t * dx, p.y - y - t * dy) <= margin) return false
  }
  return !inside
}
