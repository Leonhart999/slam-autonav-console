import { useEffect, useRef, useState } from 'react'
import { Download, Upload, Play, Pause, Square, Trash2, RefreshCw, CircleDot } from 'lucide-react'
import type { BagState, BagReplay, BagRecord } from '../../../shared/bag'
import BagVideo from './BagVideo'
import MapCanvas from './MapCanvas'

const labels = {
  recording: '录制中',
  finalizing: '正在保存',
  complete: '已保存',
  interrupted: '待检查',
  error: '录制异常',
}
function clock(value: number) {
  const seconds = Math.max(0, Math.floor(value))
  return `${Math.floor(seconds / 60)
    .toString()
    .padStart(2, '0')}:${(seconds % 60).toString().padStart(2, '0')}`
}
export function BagToolbar({
  onView,
  onStateChange,
}: {
  onView?: () => void
  onStateChange?: (state: BagState) => void
}) {
  const [state, setState] = useState<BagState | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    let alive = true,
      busy = false
    const poll = async () => {
      if (busy) return
      busy = true
      try {
        const value = await window.desktop.getBagState()
        if (alive) {
          setState(value)
          onStateChange?.(value)
        }
      } catch (e) {
        if (alive) setError(String(e))
      } finally {
        busy = false
      }
    }
    void poll()
    const timer = setInterval(() => void poll(), 1000)
    return () => {
      alive = false
      clearInterval(timer)
    }
  }, [onStateChange])
  async function configure(enabled: boolean, videoEnabled = state?.videoEnabled ?? false) {
    try {
      await window.desktop.configureBag(enabled, videoEnabled)
      const value = await window.desktop.getBagState()
      setState(value)
      onStateChange?.(value)
      setError('')
    } catch (e) {
      setError(String(e))
    }
  }
  return (
    <section className="bag-toolbar panel">
      <strong>
        <CircleDot size={16} /> 导航任务录制
      </strong>
      <label>
        <input
          type="checkbox"
          checked={state?.enabled ?? false}
          disabled={!state || !!state.active}
          onChange={(e) => void configure(e.target.checked)}
        />{' '}
        下次任务自动录制
      </label>
      <label>
        <input
          type="checkbox"
          checked={state?.videoEnabled ?? false}
          disabled={!state || !!state.active || !state.enabled}
          onChange={(e) => void configure(state?.enabled ?? false, e.target.checked)}
        />{' '}
        同时录制视频
      </label>
      <span>导航排查 · 单点 / 多点巡航</span>
      {state?.active && (
        <>
          <span role="status">
            {labels[state.active.status]} · {clock(state.active.duration)} ·{' '}
            {((state.active.size + (state.active.video?.size ?? 0)) / 1048576).toFixed(1)} MB
            {state.active.video &&
              ` · 视频${state.active.video.status === 'recording' ? '录制中' : state.active.video.status === 'connecting' ? '连接中' : '中断或异常'}`}
          </span>
          <button
            className="btn"
            onClick={() => void window.desktop.stopBag().catch((e) => setError(String(e)))}
          >
            结束录制
          </button>
        </>
      )}
      {state?.active?.video?.message && <span role="status">{state.active.video.message}</span>}
      {onView && (
        <button className="btn" onClick={onView}>
          录制与回放
        </button>
      )}
      {error && <span role="alert">{error}</span>}
    </section>
  )
}
export default function BagPage({ taskId }: { taskId?: string }) {
  const [state, setState] = useState<BagState | null>(null)
  const [record, setRecord] = useState<BagRecord | null>(null)
  const [replay, setReplay] = useState<BagReplay | null>(null)
  const [time, setTime] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [rate, setRate] = useState(1)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const alive = useRef(true)
  useEffect(() => {
    alive.current = true
    let active = true
    void (async () => {
      try {
        const value = await window.desktop.getBagState()
        if (!active) return
        setState(value)
        const selected = value.records.find((r) => r.taskId === taskId)
        if (selected && !['recording', 'finalizing'].includes(selected.status)) {
          setRecord(selected)
          setBusy(true)
          const preview = await window.desktop.readBag(selected.id)
          if (active) {
            setReplay(preview)
            setTime(0)
            setPlaying(false)
          }
        }
      } catch (e) {
        if (active) setError(String(e))
      } finally {
        if (active) setBusy(false)
      }
    })()
    return () => {
      active = false
      alive.current = false
      void window.desktop.cancelBagReplay().catch(() => {})
    }
  }, [taskId])
  useEffect(() => {
    if (!playing || !replay) return
    let last = performance.now()
    const timer = setInterval(() => {
      const now = performance.now(),
        delta = ((now - last) / 1000) * rate
      last = now
      setTime((t) => Math.min(replay.duration, t + delta))
    }, 100)
    return () => clearInterval(timer)
  }, [playing, rate, replay])
  const isPlaying = playing && time < (replay?.duration ?? 0)
  const frames = replay?.frames ?? []
  let low = 0,
    high = frames.length - 1
  while (low < high) {
    const mid = Math.ceil((low + high) / 2)
    if (frames[mid].time <= time) low = mid
    else high = mid - 1
  }
  const frame = frames[low]
  const scanFresh =
    frame && (frame.scanAt === undefined || (frame.scanAt !== null && time - frame.scanAt <= 2))
  const poseFresh =
    frame && (frame.poseAt === undefined || (frame.poseAt !== null && time - frame.poseAt <= 2))
  const odomFresh =
    frame && (frame.odomAt === undefined || (frame.odomAt !== null && time - frame.odomAt <= 2))
  const events = (record?.events ?? []).map((e) => ({
    ...e,
    time: Math.max(
      0,
      e.time + ((record?.createdAt ?? 0) - (replay?.startedAt ?? record?.createdAt ?? 0)) / 1000,
    ),
  }))
  const currentEvent = [...events].reverse().find((e) => e.time <= time)
  const trail = frames
    .slice(0, low + 1)
    .filter((f) => f.pose)
    .map((f) => ({ ...f.pose!, breakBefore: false }))
  async function refresh() {
    setState(await window.desktop.getBagState())
  }
  async function action(operation: () => Promise<void>) {
    setBusy(true)
    setError('')
    try {
      await operation()
      if (alive.current) await refresh()
    } catch (e) {
      if (alive.current) setError(String(e))
    } finally {
      if (alive.current) setBusy(false)
    }
  }
  async function load(item: BagRecord) {
    setPlaying(false)
    setReplay(null)
    setRecord(item)
    setTime(0)
    await action(async () => {
      const value = await window.desktop.readBag(item.id)
      if (alive.current) setReplay(value)
    })
  }
  return (
    <div className="bag-workspace">
      <BagToolbar />
      <div className="bag-actions">
        <span className="bag-offline">离线回放 · 不发送控制指令</span>
        <button
          className="btn"
          disabled={busy}
          onClick={() =>
            void action(async () => {
              const id = await window.desktop.importBag()
              if (id) setNotice('已导入录制，选择记录后读取回放')
            })
          }
        >
          <Upload size={15} />
          导入录制
        </button>
        <button
          className="btn"
          disabled={!record || busy}
          onClick={() =>
            void action(async () => {
              const path = await window.desktop.exportBag(record!.id)
              if (path) setNotice(`录制已导出：${path}`)
            })
          }
        >
          <Download size={15} />
          导出录制
        </button>
        <button className="btn" disabled={busy} onClick={() => void action(refresh)}>
          <RefreshCw size={15} />
          刷新
        </button>
      </div>
      {error && (
        <p role="alert" className="inline-message error">
          {error}
        </p>
      )}
      {notice && (
        <p role="status" className="inline-message info">
          {notice}
        </p>
      )}
      <div className="bag-columns">
        <aside className="panel bag-list">
          <h2>录制记录</h2>
          {!state?.records.length && <p>暂无录制。在任务中心启用录制后开始导航。</p>}
          {state?.records.map((item) => (
            <button
              key={item.id}
              className={`bag-record ${record?.id === item.id ? 'selected' : ''}`}
              disabled={busy || ['recording', 'finalizing'].includes(item.status)}
              onClick={() => void load(item)}
            >
              <strong>{item.name}</strong>
              <span>{new Date(item.createdAt).toLocaleString('zh-CN')}</span>
              <span className="bag-record-stats">
                <span>{clock(item.duration)}</span>
                <span>{(item.size / 1048576).toFixed(1)} MB</span>
                <span>{labels[item.status]}</span>
                <span>
                  {item.taskStatus === 'succeeded'
                    ? '任务完成'
                    : item.taskStatus === 'failed'
                      ? '任务失败'
                      : item.taskStatus === 'cancelled'
                        ? '已取消'
                        : ''}
                </span>
              </span>
              <span className="bag-record-media">
                ROS bag · {item.video?.frames ? '含视频' : '无视频'}
              </span>
            </button>
          ))}
        </aside>
        <main className="bag-main">
          <section className="panel bag-map">
            <h2>任务回放 · {record?.name || '请选择录制'}</h2>
            {busy && <p role="status">正在读取录制，请稍候…</p>}
            {replay?.map ? (
              <MapCanvas
                route={
                  record?.goal?.waypoints
                    ? {
                        marks: record.goal.waypoints.map((point, index) => ({
                          target:
                            record.regions?.find((region) => region.id === point.regionId)
                              ?.target ?? null,
                          label: `${index + 1}`,
                          status: 'idle',
                        })),
                        selected: -1,
                        onSelect: () => {},
                      }
                    : undefined
                }
                frame={replay.map}
                pose={poseFresh ? (frame?.pose ?? null) : null}
                overlay={{
                  scan: [],
                  path: frame?.path ?? [],
                  goal: record?.goal?.target ?? null,
                  initial: null,
                  trail,
                }}
                label="历史数据 · 蓝色规划路径 · 实际轨迹"
              />
            ) : (
              <div className="bag-empty">
                {replay
                  ? '录制未包含可显示的地图；仍可查看雷达与数据。'
                  : busy
                    ? '正在读取录制地图…'
                    : error && record
                      ? '录制读取失败，请重新选择记录或刷新。'
                      : '选择一份录制查看地图、路径与事件。'}
              </div>
            )}
          </section>
          <section className="panel bag-playback">
            <h2>
              同步回放控制{' '}
              <span>
                {clock(time)} / {clock(replay?.duration ?? 0)}
              </span>
            </h2>
            <input
              aria-label="回放时间"
              type="range"
              min="0"
              max={replay?.duration || 1}
              step="0.1"
              value={time}
              disabled={!replay}
              onChange={(e) => {
                setTime(Number(e.target.value))
                setPlaying(false)
              }}
            />
            <div className="bag-actions">
              <button
                className="btn btn-primary"
                disabled={!frames.length}
                onClick={() => {
                  if (time >= replay!.duration) setTime(0)
                  setPlaying(true)
                }}
              >
                <Play size={15} />
                播放
              </button>
              <button className="btn" disabled={!isPlaying} onClick={() => setPlaying(false)}>
                <Pause size={15} />
                暂停
              </button>
              <button
                className="btn"
                disabled={!replay}
                onClick={() => {
                  setPlaying(false)
                  setTime(0)
                }}
              >
                <Square size={15} />
                停止
              </button>
              <label>
                播放倍率{' '}
                <select value={rate} onChange={(e) => setRate(Number(e.target.value))}>
                  {[0.5, 1, 2].map((v) => (
                    <option key={v} value={v}>
                      {v}×
                    </option>
                  ))}
                </select>
              </label>
              <label>
                跳转（秒）
                <input
                  aria-label="跳转秒数"
                  type="number"
                  min="0"
                  max={replay?.duration ?? 0}
                  value={Number(time.toFixed(1))}
                  disabled={!replay}
                  onChange={(e) => {
                    if (Number.isFinite(e.target.valueAsNumber)) {
                      setTime(Math.max(0, Math.min(replay!.duration, e.target.valueAsNumber)))
                      setPlaying(false)
                    }
                  }}
                />
              </label>
            </div>
            <details className="bag-track-disclosure">
              <summary>录制轨道与事件 · {events.length} 条</summary>
              <div className="bag-timeline-track">
                <strong>ROS bag</strong>
                <span className="bag-track-bar" />
              </div>
              <div className="bag-timeline-track">
                <strong>视频</strong>
                <div className="bag-track-video">
                  {replay?.video?.segments.flatMap((segment) => {
                    const parts: { start: number; end: number }[] = []
                    let start = segment.times[0],
                      end = start
                    for (const at of segment.times.slice(1)) {
                      if (at - end > 500) {
                        parts.push({ start, end })
                        start = at
                      }
                      end = at
                    }
                    parts.push({ start, end })
                    return parts.map((part, i) => {
                      const origin = replay.startedAt ?? record?.createdAt ?? 0
                      const left = Math.max(0, (part.start - origin) / 1000)
                      const right = Math.min(replay.duration, (part.end + 500 - origin) / 1000)
                      return (
                        right > left && (
                          <span
                            key={`${segment.file}-${i}`}
                            style={{
                              left: `${(left / replay.duration) * 100}%`,
                              width: `${((right - left) / replay.duration) * 100}%`,
                            }}
                          />
                        )
                      )
                    })
                  })}
                </div>
                <small>灰色：无视频</small>
              </div>
              <div className="bag-events">
                {events.slice(-100).map((e, i) => (
                  <button
                    key={i}
                    title={e.message}
                    disabled={!replay}
                    onClick={() => {
                      setTime(Math.min(e.time, replay!.duration))
                      setPlaying(false)
                    }}
                  >
                    {clock(e.time)} · {e.message.split(' · ')[0]}
                  </button>
                ))}
              </div>
            </details>
          </section>
        </main>
        <aside className="panel bag-detail">
          <BagVideo
            video={replay?.video}
            epochMs={(replay?.startedAt ?? record?.createdAt ?? 0) + time * 1000}
            selected={!!record}
            loading={busy}
            loadError={!!error && !!record && !replay}
          />
          <h2>雷达回放</h2>
          <svg viewBox="-4 -4 8 8" role="img" aria-label="历史雷达扫描">
            <rect x="-4" y="-4" width="8" height="8" fill="#17232d" />
            {[1, 2, 3].map((r) => (
              <circle key={r} r={r} fill="none" stroke="#3b5262" strokeWidth="0.02" />
            ))}
            <path d="M-4 0H4 M0-4V4" stroke="#3b5262" strokeWidth="0.02" />
            {scanFresh &&
              frame?.scan.map(([x, y], i) => (
                <circle key={i} cx={-y} cy={-x} r="0.035" fill="#46d5d8" />
              ))}
            <path d="M0-.14 L-.1 .1 L.1 .1Z" fill="#fff" />
          </svg>
          <small>
            前方朝上 · 雷达扫描坐标系 · 半径4 m{replay && !scanFresh ? ' · 当前时刻无近期扫描' : ''}
          </small>
          <h2>当前事件</h2>
          <p className="bag-offline">{currentEvent?.message || '暂无事件'}</p>
          <dl>
            <dt>线速度</dt>
            <dd>{(odomFresh ? frame?.linear : null)?.toFixed(3) ?? '—'} m/s</dd>
            <dt>角速度</dt>
            <dd>{(odomFresh ? frame?.angular : null)?.toFixed(3) ?? '—'} rad/s</dd>
            <dt>位置</dt>
            <dd>
              {poseFresh && frame?.pose
                ? `${frame.pose.x.toFixed(2)}, ${frame.pose.y.toFixed(2)} m`
                : '未录到定位'}
            </dd>
          </dl>
          <h2>话题数据</h2>
          {replay?.topics.map((t) => (
            <div className="bag-topic" key={t.name}>
              <strong>{t.name}</strong>
              <small>
                {t.count} 条 · {t.type}
              </small>
            </div>
          ))}
          <details className="bag-log bag-log-disclosure">
            <summary>事件日志与录制详情</summary>
            {events.length ? (
              <table>
                <thead>
                  <tr>
                    <th>录制时间</th>
                    <th>事件</th>
                  </tr>
                </thead>
                <tbody>
                  {events.slice(-100).map((e, i) => (
                    <tr key={i}>
                      <td>{clock(e.time)}</td>
                      <td>{e.message}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p>外部导入 bag 不一定包含客户端任务事件。</p>
            )}
            {record?.error && <p className="inline-message warning">{record.error}</p>}
            {replay?.warnings.map((w) => (
              <p key={w} className="text-xs">
                {w}
              </p>
            ))}
            {record && (
              <button
                className="btn"
                disabled={busy}
                onClick={() => {
                  if (confirm('删除此录制？此操作无法恢复。'))
                    void action(async () => {
                      await window.desktop.deleteBag(record.id)
                      setRecord(null)
                      setReplay(null)
                      setPlaying(false)
                    })
                }}
              >
                <Trash2 size={15} />
                删除录制
              </button>
            )}
          </details>
        </aside>
      </div>
    </div>
  )
}
