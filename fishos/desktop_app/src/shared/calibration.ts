import type { RobotState } from './robot'

export type CalibrationKind = 'distance' | 'rotation' | 'drift'
export interface ChassisGeometry {
  wheel_diameter: number
  wheel_distance: number
}
export interface CalibrationSample {
  id: string
  kind: CalibrationKind
  startedAt: number
  endedAt: number | null
  status: 'collecting' | 'complete' | 'interrupted'
  reason: string
  geometry: ChassisGeometry
  origin: { x: number; y: number; yaw: number }
  last: { x: number; y: number; yaw: number; time: number }
  points: { x: number; y: number }[]
  distance: number
  lateral: number
  angle: number
  totalAngle: number
  travel: number
  verificationOf?: string
  measured: number | null
  write?: {
    key: 'wheel_diameter' | 'wheel_distance'
    original: number
    value: number
    state: 'pending' | 'restart' | 'checked' | 'restored'
    message: string
  }
}
export const calibrationHistoryKey = 'fanmao.calibration.history.v1'
export const calibrationLabels: Record<CalibrationKind, string> = {
  distance: '直线距离',
  rotation: '旋转角度',
  drift: '直线偏移',
}
export function calibrationBlock(robot: RobotState): string {
  if (robot.bridge !== 'ready' || !robot.connected) return '请先连接底盘'
  if (
    !robot.odom.fresh ||
    !robot.odom.valid ||
    !robot.pose ||
    !Object.values(robot.pose).every(Number.isFinite)
  )
    return '需要新鲜且有效的里程计'
  if (robot.navigation.mapPath || !['idle', 'error'].includes(robot.navigation.status))
    return '请关闭导航环境'
  if (
    robot.mapping.unsaved ||
    robot.mapping.saving ||
    !['idle', 'error', 'stopped'].includes(robot.mapping.status)
  )
    return '请保存地图并关闭建图环境'
  return ''
}
export function stationary(robot: RobotState): boolean {
  return (
    !calibrationBlock(robot) &&
    !robot.armed &&
    !!robot.pose &&
    Math.abs(robot.pose.linear) < 0.01 &&
    Math.abs(robot.pose.angular) < 0.03
  )
}
export function createSample(
  kind: CalibrationKind,
  geometry: ChassisGeometry,
  pose: NonNullable<RobotState['pose']>,
  time: number,
  id: string,
): CalibrationSample {
  return {
    id,
    kind,
    startedAt: time,
    endedAt: null,
    status: 'collecting',
    reason: '',
    geometry: { ...geometry },
    origin: { x: pose.x, y: pose.y, yaw: pose.yaw },
    last: { x: pose.x, y: pose.y, yaw: pose.yaw, time },
    points: [{ x: 0, y: 0 }],
    distance: 0,
    lateral: 0,
    angle: 0,
    totalAngle: 0,
    travel: 0,
    measured: null,
  }
}
export function appendSample(
  sample: CalibrationSample,
  pose: NonNullable<RobotState['pose']>,
  time: number,
): CalibrationSample {
  const delta = Math.atan2(
    Math.sin(pose.yaw - sample.last.yaw),
    Math.cos(pose.yaw - sample.last.yaw),
  )
  const step = Math.hypot(pose.x - sample.last.x, pose.y - sample.last.y)
  if (
    time - sample.last.time > 1500 ||
    time < sample.last.time ||
    step > 0.3 ||
    Math.abs(delta) > 0.5 ||
    !Object.values(pose).every(Number.isFinite)
  )
    throw new Error('里程计中断或发生跳变，本次采集无效')
  if (time - sample.startedAt > 180000) throw new Error('采集已超过 180 秒，请重新测试')
  const dx = pose.x - sample.origin.x,
    dy = pose.y - sample.origin.y
  const x = dx * Math.cos(sample.origin.yaw) + dy * Math.sin(sample.origin.yaw)
  const y = -dx * Math.sin(sample.origin.yaw) + dy * Math.cos(sample.origin.yaw)
  const points =
    sample.points.length >= 600
      ? sample.points.filter((_, index) => index % 2 === 0)
      : sample.points
  return {
    ...sample,
    last: { x: pose.x, y: pose.y, yaw: pose.yaw, time },
    points: [...points, { x, y }],
    distance: x,
    lateral: y,
    angle: sample.angle + delta,
    totalAngle: sample.totalAngle + Math.abs(delta),
    travel: sample.travel + step,
  }
}
export function recommendation(sample: CalibrationSample, measured: number) {
  if (sample.status !== 'complete') throw new Error('请完成有效采集后再计算')
  if (!Number.isFinite(measured)) throw new Error('请输入有效测量值')
  if (sample.kind === 'drift') {
    if (Math.abs(sample.distance) < 0.2 || Math.abs(measured) > 2)
      throw new Error('直线测试至少移动 0.20 m，偏移测量范围为 −2～2 m')
    return {
      odom: sample.lateral,
      error: sample.lateral - measured,
      key: null,
      value: null,
      original: null,
    }
  }
  const rotation = sample.kind === 'rotation'
  const odom = rotation ? (Math.abs(sample.angle) * 180) / Math.PI : Math.abs(sample.distance)
  if (
    measured < (rotation ? 30 : 0.2) ||
    measured > (rotation ? 1440 : 5) ||
    odom < (rotation ? 30 : 0.2)
  )
    throw new Error(
      rotation
        ? '旋转角度需为 30～1440°，请同向旋转并输入正的角度大小'
        : '实际距离需为 0.20～5.00 m，请完成足够长的直线测试',
    )
  if (rotation && sample.totalAngle > Math.abs(sample.angle) * 1.1 + 0.05)
    throw new Error('本次有明显反向旋转，请同向旋转后重新采集')
  if (
    !rotation &&
    (sample.travel > Math.abs(sample.distance) * 1.15 + 0.03 ||
      Math.abs(sample.lateral) > Math.max(0.03, Math.abs(sample.distance) * 0.1) ||
      Math.abs(sample.angle) > 0.15)
  )
    throw new Error('本次不是稳定直线运动，请避免折返或转弯后重新采集')
  const key: 'wheel_diameter' | 'wheel_distance' = rotation ? 'wheel_distance' : 'wheel_diameter'
  const original = sample.geometry[key]
  const raw = rotation ? (original * odom) / measured : (original * measured) / odom
  const value = rotation ? Math.round(raw * 10) / 10 : Math.round(raw)
  if (
    Math.abs(raw / original - 1) > 0.2 ||
    value < (rotation ? 120 : 40) ||
    value > (rotation ? 250 : 100)
  )
    throw new Error('建议修正超过 20% 或底盘参数范围，请先检查测量、减速比和编码器配置')
  const error = ((odom - measured) / measured) * 100
  return { odom, error: Math.abs(error) < 1e-8 ? 0 : error, key, value, original }
}
export function parseCalibrationHistory(raw: string | null): CalibrationSample[] {
  if (!raw) return []
  const records: unknown = JSON.parse(raw)
  if (!Array.isArray(records) || records.length > 100)
    throw new Error('标定记录格式无效，原始记录已保留')
  for (const record of records) {
    if (
      !record ||
      typeof record.id !== 'string' ||
      !['distance', 'rotation', 'drift'].includes(record.kind) ||
      !['complete', 'interrupted'].includes(record.status) ||
      !Array.isArray(record.points) ||
      record.points.length > 600 ||
      record.points.some(
        (point: { x: number; y: number } | null) =>
          !point || !Number.isFinite(point.x) || !Number.isFinite(point.y),
      ) ||
      !record.origin ||
      !record.last ||
      !['x', 'y', 'yaw'].every(
        (key) => Number.isFinite(record.origin[key]) && Number.isFinite(record.last[key]),
      ) ||
      !Number.isFinite(record.last.time) ||
      typeof record.reason !== 'string' ||
      (record.verificationOf !== undefined && typeof record.verificationOf !== 'string') ||
      !record.geometry ||
      !['wheel_diameter', 'wheel_distance'].every((key) => Number.isFinite(record.geometry[key])) ||
      !['startedAt', 'endedAt', 'distance', 'lateral', 'angle', 'totalAngle', 'travel'].every(
        (key) => Number.isFinite(record[key]),
      ) ||
      (record.measured !== null && !Number.isFinite(record.measured))
    )
      throw new Error('标定记录格式无效，原始记录已保留')
    if (
      record.write &&
      (!['wheel_diameter', 'wheel_distance'].includes(record.write.key) ||
        !['pending', 'restart', 'checked', 'restored'].includes(record.write.state) ||
        !Number.isFinite(record.write.original) ||
        !Number.isFinite(record.write.value) ||
        typeof record.write.message !== 'string')
    )
      throw new Error('标定参数记录无效，原始记录已保留')
  }
  return records as CalibrationSample[]
}
