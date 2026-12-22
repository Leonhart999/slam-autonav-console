import type { NavigationState, TaskStatus } from '../../../shared/navigation'
import type { RobotState } from '../../../shared/robot'

const phases: Record<TaskStatus, string> = {
  preparing: '校验目标',
  enabling: '启用输出',
  sending: '等待接收',
  running: '跟踪路径',
  dwell: '到站停留 / 拍照',
  pausing: '正在暂停',
  paused: '已暂停',
  route_blocked: '本站待处理',
  cancelling: '正在停止',
  succeeded: '已到达',
  cancelled: '已取消',
  failed: '失败',
  timed_out: '超时',
  interrupted: '已中断',
}
export type NavigationLayers = { plan: boolean; trail: boolean; local: boolean; scan: boolean }

export default function NavigationProcess({
  nav,
  robot,
  layers,
  onLayers,
}: {
  nav: NavigationState
  robot: RobotState
  layers: NavigationLayers
  onLayers: (layers: NavigationLayers) => void
}) {
  const task = nav.task
  const view = nav.visualization?.taskId === task?.id ? nav.visualization : undefined
  const live = robot.bridge === 'ready' && robot.connected
  const localLive =
    live && nav.status === 'ready' && task?.status === 'running' && !!nav.pose && view?.localFresh
  return (
    <section className="panel navigation-process" aria-label="导航过程可视化">
      <div className="navigation-process-heading">
        <strong>导航过程</strong>
        <span className={`navigation-phase ${!live ? 'is-muted' : ''}`}>
          {!live
            ? '数据已中断'
            : nav.status === 'error'
              ? '导航环境异常'
              : task?.status === 'running' && !nav.pose
                ? '定位数据不可用'
                : task
                  ? phases[task.status]
                  : '等待任务'}
        </span>
        <div className="navigation-layers" aria-label="导航地图图层">
          {(['plan', 'trail', 'local', 'scan'] as const).map((key) => (
            <label key={key}>
              <input
                type="checkbox"
                checked={layers[key]}
                onChange={(event) => onLayers({ ...layers, [key]: event.target.checked })}
              />
              <i className={`navigation-layer-dot ${key}`} />
              {{ plan: '规划路径', trail: '实际轨迹', local: '局部预测', scan: '激光点' }[key]}
            </label>
          ))}
        </div>
      </div>
      <div className="navigation-process-metrics">
        <span>
          定位轨迹长度 <b>{view ? `≈ ${view.travelled.toFixed(2)} m` : '—'}</b>
        </span>
        <span>
          路径更新 <b>{view?.planUpdates ?? '—'}</b>
        </span>
        <span>
          当前规划长度{' '}
          <b>
            {view?.planLength != null && nav.path.length ? `${view.planLength.toFixed(2)} m` : '—'}
          </b>
        </span>
        <span>
          实测速度{' '}
          <b>
            {live && robot.odom.fresh && robot.odom.valid && robot.pose
              ? `${robot.pose.linear.toFixed(2)} m/s · ${robot.pose.angular.toFixed(2)} rad/s`
              : '—'}
          </b>
        </span>
        <span>
          局部预测 <b>{localLive ? '实时' : '无新鲜数据'}</b>
        </span>
      </div>
      {task && (
        <p className="navigation-process-message">
          {live ? task.message : '当前显示最后收到的任务状态与轨迹；请检查设备连接。'}
          {view?.trailTruncated ? ' · 轨迹仅显示最近 2000 个采样点' : ''}
        </p>
      )}
      {!!view?.events.length && (
        <details className="navigation-events">
          <summary>过程记录 · 最近 {view.events.length} 条</summary>
          <ol>
            {view.events
              .slice()
              .reverse()
              .map((event) => (
                <li key={event.id}>
                  <time>{new Date(event.time).toLocaleTimeString('zh-CN', { hour12: false })}</time>
                  <span>{event.message}</span>
                </li>
              ))}
          </ol>
        </details>
      )}
    </section>
  )
}
