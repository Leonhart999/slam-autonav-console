import { Battery, BatteryCharging, BatteryLow } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'

export default function BatteryIndicator({ robot }: { robot: RobotState }) {
  const data = robot.battery
  const connected = robot.connected && robot.bridge === 'ready'
  const live = connected && data?.status === 'live'
  const percent = live && data.percentage !== null ? Math.round(data.percentage * 100) : null
  const voltage = live && data.voltage !== null ? `${data.voltage.toFixed(2)} V` : null
  const charging = live && data.powerStatus === 1
  const low = live && percent !== null && data.low === true && !charging
  const Icon = charging ? BatteryCharging : low ? BatteryLow : Battery
  const descriptions = {
    waiting: '底盘尚未上报电池数据，需要固件发布 BatteryState；不会由电压推算百分比。',
    stale: '超过 300 秒未收到有效更新或消息时间异常，已隐藏旧读数。',
    invalid: '底盘上报的电压和电量均无效。',
    absent: '底盘上报电池未安装或未检测到。',
    ambiguous: '发现多个电池数据源，请通过 FISHBOT_BATTERY_TOPIC 指定小车电池话题。',
    live: '显示底盘上报值；百分比按估算值展示，受电池参数、负载和温度影响，客户端不自行换算电量。',
  }
  const labels = {
    waiting: '电池未上报',
    stale: '电池数据过期',
    invalid: '电池数据无效',
    absent: '未检测到电池',
    ambiguous: '电池来源待确认',
    live: '',
  }
  const text = !connected
    ? '电池 —'
    : live
      ? `电池 ${[percent === null ? null : `约${percent}%`, voltage].filter(Boolean).join(' · ')}${charging ? ' · 充电中' : low ? ' · 电量偏低' : ''}`
      : labels[data?.status ?? 'waiting']
  const detail = !connected
    ? '连接设备后显示小车上报的电池信息。'
    : `${descriptions[data?.status ?? 'waiting']}${live && percent === null ? ' 当前仅上报电压，百分比未知。' : ''}${low ? ' 电量持续不高于 20%，请留意补充电量；恢复至 25% 并持续 5 秒后解除提示。提示不限制遥控或导航。' : ''}${data?.topic ? ` 数据源：${data.topic}` : ''}`

  return (
    <span
      className={`battery-indicator ${low ? 'is-low' : live ? 'is-live' : ''}`}
      title={detail}
      tabIndex={0}
      aria-label={`${text}。${detail}`}
    >
      <Icon size={18} aria-hidden="true" />
      {text}
    </span>
  )
}
