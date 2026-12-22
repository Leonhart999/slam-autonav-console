import { join } from 'node:path'
import type { FleetMap, FleetRuntime, FleetStation, FleetVehicle } from '../../shared/fleet'
import type { ParkingPose } from '../../shared/regions'
import { terminalTaskStatuses } from '../../shared/navigation'
import { RobotService } from '../robot-service'

export interface FleetTask {
  id: string
  status: 'running' | 'succeeded' | 'cancelled' | 'failed'
  message: string
}
export interface FleetAdapter {
  snapshot(): FleetRuntime
  connect(): Promise<void>
  disconnect(): Promise<void>
  prepare(map: FleetMap, pose: ParkingPose): Promise<void>
  confirm(): Promise<void>
  stopNavigation(): Promise<void>
  navigate(station: FleetStation, map: FleetMap, token: string): Promise<string>
  task(id: string): FleetTask | null
  cancel(): Promise<void>
  tick(now: number): void
  shutdown(): Promise<void>
}
export class SimulatedVehicle implements FleetAdapter {
  private connected = false
  private pose: ParkingPose
  private current:
    (FleetTask & { target: ParkingPose; from: ParkingPose; at: number; duration: number }) | null =
    null
  private now = 0
  constructor(
    private vehicle: FleetVehicle,
    index: number,
  ) {
    this.pose = { x: 1 + index * 2, y: 7.2, yaw: 0 }
  }
  snapshot(): FleetRuntime {
    return {
      id: this.vehicle.id,
      connected: this.connected,
      ready: this.connected,
      pose: this.connected ? { ...this.pose } : null,
      battery: 85,
      message: this.connected ? '模拟车辆已就绪' : '模拟车辆未连接',
    }
  }
  async connect() {
    this.connected = true
  }
  async disconnect() {
    await this.cancel()
    this.connected = false
  }
  async prepare(_map: FleetMap, pose: ParkingPose) {
    this.pose = { ...pose }
  }
  async confirm() {}
  async stopNavigation() {
    await this.cancel()
  }
  async navigate(station: FleetStation, _map: FleetMap, token: string) {
    if (!this.connected || this.current?.status === 'running')
      throw Error('模拟车辆未连接或已有任务')
    const distance = Math.hypot(this.pose.x - station.pose.x, this.pose.y - station.pose.y)
    this.current = {
      id: token,
      status: 'running',
      message: '',
      target: station.pose,
      from: { ...this.pose },
      at: this.now,
      duration: Math.max(800, distance * 700),
    }
    return token
  }
  task(id: string) {
    return this.current?.id === id ? this.current : null
  }
  async cancel() {
    if (this.current?.status === 'running') this.current.status = 'cancelled'
  }
  tick(now: number) {
    this.now = now
    const t = this.current
    if (!this.connected || !t || t.status !== 'running') return
    const progress = Math.max(0, Math.min(1, (now - t.at) / t.duration))
    this.pose = {
      x: t.from.x + (t.target.x - t.from.x) * progress,
      y: t.from.y + (t.target.y - t.from.y) * progress,
      yaw: t.target.yaw,
    }
    if (progress === 1) t.status = 'succeeded'
  }
  async shutdown() {
    await this.disconnect()
  }
}
export class RealVehicle implements FleetAdapter {
  readonly robot: RobotService
  private ownedTask: string | null = null
  constructor(
    root: string,
    profile: string,
    private vehicle: FleetVehicle,
  ) {
    const data = join(profile, 'fleet-vehicles', vehicle.id)
    this.robot = new RobotService(
      root,
      () => {},
      () => {},
      {
        launcher: 'tools/run-fleet-backend.sh',
        environment: {
          FANMAO_FLEET_ID: vehicle.id,
          FISHBOT_DESKTOP_WS: vehicle.workspace,
          FANMAO_FLEET_DOMAIN: String(vehicle.domainId),
          FANMAO_FLEET_AGENT_PORT: String(vehicle.agentPort),
          FANMAO_FLEET_LIDAR_PORT: String(vehicle.lidarPort),
          FANMAO_FLEET_ROBOT_IP: vehicle.robotIp,
          FANMAO_FLEET_LIDAR_IP: vehicle.lidarIp,
          FANMAO_CAMERA_SOCKET: join(data, 'camera.sock'),
          FANMAO_TASKS_FILE: join(data, 'navigation.json'),
          FANMAO_INCIDENTS_FILE: join(data, 'incidents.json'),
          FANMAO_LIDAR_DEVICE: join(data, 'tty_laser'),
        },
      },
    )
  }
  snapshot(): FleetRuntime {
    const s = this.robot.state
    const nav = s.navigation
    const connected = s.bridge === 'ready' && s.connected
    const failedServices = [
      s.services.agent === 'failed' ? '底盘 Agent' : '',
      s.services.lidar === 'failed' ? '雷达驱动' : '',
    ].filter(Boolean)
    let failure = ''
    if (s.bridge === 'error') failure = s.blockReason || '设备服务异常'
    else if (connected && failedServices.length)
      failure = `${failedServices.join('、')}已退出，请断开后重新连接`
    const identity =
      s.config?.robotIpSource === 'discovery' &&
      s.config.robotIp === this.vehicle.robotIp &&
      s.config.lidarIpSource === 'connection' &&
      s.config.lidarIp === this.vehicle.lidarIp &&
      s.config.domainId === this.vehicle.domainId
    const active = nav.task && !terminalTaskStatuses.includes(nav.task.status)
    const healthy = connected && !failure && identity && s.odom.fresh && s.scan.fresh
    const deviceStatus = failure ? 'failed' : healthy ? 'online' : connected ? 'waiting' : undefined
    const ready = !!(
      healthy &&
      nav.confirmed &&
      nav.status === 'ready' &&
      !s.armed &&
      !nav.blockReason &&
      (active ? nav.task?.id === this.ownedTask : nav.canNavigate)
    )
    let message = nav.blockReason || '导航环境尚未就绪'
    if (failure) message = failure
    else if (!connected) message = s.bridge === 'starting' ? s.blockReason : '尚未连接'
    else if (!identity) message = '等待核对底盘与雷达实际连接身份'
    else if (!healthy) {
      const missing: string[] = []
      const details: string[] = []
      for (const [name, sensor] of [
        ['里程计', s.odom],
        ['雷达', s.scan],
      ] as const) {
        if (sensor.fresh) continue
        const skew = sensor.stampSkewMs
        if (skew === undefined) missing.push(name)
        else {
          const direction = skew > 0 ? '超前' : '滞后'
          details.push(
            `${name}时间戳${direction} ROS 时钟 ${(Math.abs(skew) / 1000).toFixed(2)} 秒`,
          )
        }
      }
      if (missing.length) details.push(`等待有效的${missing.join('和')}数据`)
      message = details.join('；')
    } else if (!nav.confirmed) message = '请设置初始位姿并确认定位'
    else if (active && nav.task?.id !== this.ownedTask) message = '车辆已有外部导航任务'
    else if (ready) message = active ? '正在执行车队导航任务' : '实车导航已就绪'

    return {
      id: this.vehicle.id,
      connected,
      deviceStatus,
      ready,
      pose: healthy ? nav.pose : null,
      battery: s.battery?.status === 'live' ? s.battery.percentage : null,
      canConfirm: !!(healthy && nav.canConfirm),
      scanPoints: healthy ? nav.scanPoints.slice(0, 1200) : [],
      message,
    }
  }
  async connect() {
    await this.robot.connect()
  }
  async disconnect() {
    await this.robot.disconnect()
  }
  async prepare(map: FleetMap, pose: ParkingPose) {
    const connection = this.snapshot()
    if (connection.deviceStatus !== 'online') throw Error(connection.message)
    const nav = this.robot.state.navigation
    if (nav.status === 'idle') await this.robot.startNavigation(map.path, map.mapRevision)
    else if (nav.mapPath && (nav.mapPath !== map.path || nav.mapRevision !== map.mapRevision))
      throw Error('请先关闭该车当前导航环境，再切换地图')
    const deadline = Date.now() + 45000
    while (Date.now() < deadline) {
      const state = this.robot.state.navigation
      const connection = this.snapshot()
      if (connection.deviceStatus === 'failed') throw Error(connection.message)
      if (!connection.connected) throw Error('等待定位期间设备断开')
      if (state.status === 'error') throw Error(state.error || '定位启动失败，请先关闭导航环境')
      if (state.status === 'localizing' || state.status === 'ready') {
        try {
          await this.robot.setInitialPose(pose)
          return
        } catch (e) {
          if (!String(e).includes('尚未接收初始位置')) throw e
        }
      }
      await new Promise((resolve) => setTimeout(resolve, 250))
    }
    throw Error('定位启动超时，可稍后重新设置位姿或关闭导航环境')
  }
  async confirm() {
    await this.robot.confirmLocalization()
  }
  async stopNavigation() {
    await this.robot.stopNavigation()
  }
  async navigate(station: FleetStation, map: FleetMap) {
    const runtime = this.snapshot()
    if (!runtime.ready || !this.robot.state.navigation.canNavigate) throw Error(runtime.message)
    this.ownedTask = await this.robot.sendNavigationGoal({
      path: map.path,
      mapRevision: map.mapRevision,
      revision: map.revision,
      regionName: station.name,
      target: station.pose,
      timeout: 180,
    })
    return this.ownedTask
  }
  task(id: string): FleetTask | null {
    const nav = this.robot.state.navigation
    const t = nav.task?.id === id ? nav.task : nav.history.find((t) => t.id === id)
    return t
      ? {
          id,
          status:
            t.status === 'succeeded'
              ? 'succeeded'
              : t.status === 'cancelled'
                ? 'cancelled'
                : terminalTaskStatuses.includes(t.status)
                  ? 'failed'
                  : 'running',
          message: t.message,
        }
      : null
  }
  async cancel() {
    this.robot.halt()
    await this.robot.cancelNavigation()
  }
  tick() {}
  async shutdown() {
    await this.robot.shutdown()
  }
}
