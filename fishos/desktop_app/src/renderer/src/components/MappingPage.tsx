import { useState } from 'react'
import { FolderOpen, Map, Play, Save, Square } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import { useMap } from '../hooks/useMap'
import MapCanvas from './MapCanvas'
import MappingTeleop from './MappingTeleop'

const labels = {
  idle: '尚未开始',
  starting: '正在启动',
  running: '建图中',
  stopping: '正在结束',
  stopped: '已结束 · 保留快照',
  error: '建图异常',
}

export default function MappingPage({ robot }: { robot: RobotState }) {
  const map = useMap()
  const mapping = robot.mapping
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [name, setName] = useState(() => {
    const now = new Date()
    const pad = (value: number) => String(value).padStart(2, '0')
    return `场地地图-${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`
  })
  const [discard, setDiscard] = useState(false)
  const run = async (operation: () => Promise<unknown>) => {
    setBusy(true)
    setError('')
    try {
      await operation()
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }
  const active = ['starting', 'running', 'stopping'].includes(mapping.status)
  const start = (discardUnsaved = false) => {
    setDiscard(false)
    void run(() => window.desktop.startMapping(discardUnsaved))
  }
  const canSave =
    robot.bridge === 'ready' &&
    mapping.hasMap &&
    !['starting', 'stopping'].includes(mapping.status) &&
    (!active || mapping.mapFresh)

  return (
    <div className="mapping-workspace">
      <section className="mapping-session panel">
        <div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-medium ${mapping.status === 'running' ? 'bg-emerald-50 text-emerald-700' : mapping.status === 'error' ? 'bg-red-50 text-red-700' : 'bg-slate-100 text-slate-600'}`}
          >
            {labels[mapping.status]}
          </span>
          <p className="mapping-next-step">
            {active
              ? '遥控探索后保存地图；结束建图后仍可保存最后快照。'
              : mapping.unsaved
                ? '地图尚未保存，请填写名称并保存。'
                : mapping.hasMap
                  ? '地图已保存，可前往区域管理或任务中心。'
                  : '连接设备 → 开始建图 → 遥控探索 → 保存地图'}
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="primary-button"
            disabled={busy || active || !!mapping.startBlockReason || robot.bridge !== 'ready'}
            onClick={() => (mapping.unsaved ? setDiscard(true) : start())}
          >
            <Play size={16} />
            {mapping.hasMap ? '新建地图' : '开始建图'}
          </button>
          <button
            className="secondary-button"
            disabled={
              busy || (!active && mapping.status !== 'error') || mapping.status === 'stopping'
            }
            onClick={() => void run(() => window.desktop.stopMapping())}
          >
            <Square size={15} />
            结束建图
          </button>
        </div>
      </section>
      {discard && (
        <div
          role="alertdialog"
          aria-label="放弃未保存地图"
          className="rounded-xl border border-amber-300 bg-amber-50 p-4"
        >
          <p className="text-sm text-amber-900">当前地图尚未保存。开始新地图会清除这份快照。</p>
          <div className="mt-3 flex gap-3">
            <button className="secondary-button" onClick={() => setDiscard(false)}>
              返回保存
            </button>
            <button className="secondary-button" onClick={() => start(true)}>
              放弃并新建
            </button>
          </div>
        </div>
      )}
      {(error || mapping.error || (!active && mapping.startBlockReason)) && (
        <p
          role="alert"
          className="rounded-xl border border-amber-200 bg-amber-50 px-5 py-3 text-sm text-amber-900"
        >
          {error || mapping.error || mapping.startBlockReason}
        </p>
      )}
      <div className="mapping-workarea">
        <section className="mapping-map-panel panel">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold">实时地图</h2>
            <span className="text-xs text-slate-500">
              {mapping.unsaved ? '有未保存内容' : mapping.hasMap ? '已保存' : '等待地图'}
            </span>
          </div>
          {map ? (
            <MapCanvas frame={map} pose={mapping.mapFresh ? mapping.pose : null} fill />
          ) : (
            <div className="mapping-empty-map">
              <Map size={44} strokeWidth={1.3} className="mb-5 text-slate-300" />
              <h3 className="font-medium">
                {mapping.status === 'starting' ? '正在等待第一帧地图' : '从一张新地图开始'}
              </h3>
              <p className="mt-3 max-w-sm text-sm leading-6 text-slate-500">
                {mapping.status === 'starting'
                  ? 'Cartographer 正在接收传感器数据，首帧地图和坐标变换就绪后即可遥控。'
                  : '先连接底盘和雷达，保持小车静止，再点击“开始建图”。'}
              </p>
            </div>
          )}
          <div className="mapping-map-legend">
            <span>白色空闲 · 黑色障碍 · 灰度表示占据概率或未知</span>
            <span>绿色底盘：小车位置与朝向</span>
            {map && (
              <span>
                {map.width} × {map.height} 格 · {map.resolution.toFixed(3)} m / 格
              </span>
            )}
          </div>
          <p className="mapping-map-hint">
            {!mapping.mapFresh && map
              ? '当前显示最后快照，非实时地图。'
              : map && !mapping.pose
                ? '坐标变换尚未就绪，小车位置暂不显示。'
                : '滚轮缩放 · 拖动平移 · 右上角可适应地图或居中小车。'}
          </p>
        </section>
        <MappingTeleop robot={robot} />
      </div>
      <section className="mapping-save-panel panel" aria-label="保存地图">
        <div className="flex flex-wrap items-end gap-3">
          <label className="min-w-56 flex-1 text-sm font-medium">
            地图名称
            <input
              value={name}
              onChange={(event) => setName(event.target.value)}
              maxLength={64}
              placeholder="例如：办公室地图"
              className="mt-2 block w-full rounded-lg border border-slate-200 px-3 py-2.5 font-normal outline-sky-600"
            />
          </label>
          <button
            className="primary-button"
            disabled={busy || mapping.saving || !canSave || !name.trim()}
            onClick={() => void run(() => window.desktop.saveMap(name.trim()))}
          >
            <Save size={16} />
            {mapping.saving ? '正在保存…' : '保存地图'}
          </button>
          <button
            className="secondary-button"
            disabled={!mapping.mapsDirectory}
            onClick={() => void run(() => window.desktop.openMapsFolder())}
          >
            <FolderOpen size={16} />
            地图目录
          </button>
        </div>
        <details className="mapping-save-help">
          <summary>保存说明与目录 · 同名地图不会覆盖</summary>
          <p>
            保存到 {mapping.mapsDirectory || '本机地图目录'}/{name.trim() || '地图名称'}/map.yaml 和
            map.pgm。
            保存当前地图快照，用于后续定位与导航；结束建图后仍可保存最后快照，不能用于继续同一次建图。
          </p>
        </details>
        {mapping.lastSaved && (
          <p
            role="status"
            className="mt-3 break-all rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
          >
            已保存「{mapping.lastSaved.name}」 · {mapping.lastSaved.savedAt}
            <br />
            <span className="text-xs">{mapping.lastSaved.path}</span>
          </p>
        )}
      </section>
      <details className="mapping-logs panel">
        <summary className="cursor-pointer text-sm font-medium">建图运行日志</summary>
        <div className="mt-3 max-h-48 overflow-auto rounded-lg bg-slate-950 p-4 font-mono text-xs leading-6 text-slate-300">
          {robot.logs.map((entry, i) => (
            <p key={`${i}-${entry.time}`} className="break-all">
              {entry.time} {entry.message}
            </p>
          ))}
        </div>
      </details>
    </div>
  )
}
