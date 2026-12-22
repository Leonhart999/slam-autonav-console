import { useState } from 'react'
import type { RegionDocument } from '../../../shared/regions'
import type { NavigationTask } from '../../../shared/navigation'
import { routeStorageKey as storageKey } from '../../../shared/backup'

import {
  emptyRoute,
  routeMatches,
  validRoute,
  type RouteDraft,
  type RouteStop,
} from './route-model'
function readRoutes(): RouteDraft[] {
  const raw = localStorage.getItem(storageKey)
  if (raw) {
    const items: unknown = JSON.parse(raw)
    if (!Array.isArray(items)) throw new Error('路线文件格式无效')
    return items.filter(
      (item): item is RouteDraft =>
        item &&
        typeof item.id === 'string' &&
        typeof item.name === 'string' &&
        typeof item.mapPath === 'string' &&
        typeof item.mapRevision === 'string' &&
        typeof item.revision === 'string' &&
        Array.isArray(item.waypoints) &&
        item.waypoints.length <= 20 &&
        item.waypoints.every(
          (p: RouteStop) =>
            p &&
            typeof p.regionId === 'string' &&
            typeof p.name === 'string' &&
            Number.isFinite(p.dwell),
        ) &&
        [item.repeat, item.timeout, item.totalTimeout].every(Number.isFinite),
    )
  }
  const legacy: unknown = JSON.parse(localStorage.getItem('fanmao.navigation.routes.v1') || '[]')
  if (!Array.isArray(legacy)) return []
  return legacy
    .filter(
      (v) =>
        v &&
        typeof v.name === 'string' &&
        Array.isArray(v.waypoints) &&
        v.waypoints.every((n: unknown) => typeof n === 'string'),
    )
    .map((v) => ({
      ...emptyRoute(),
      id: crypto.randomUUID(),
      name: v.name,
      repeat: Number.isInteger(v.repeat) ? v.repeat : 1,
      waypoints: v.waypoints.map((name: string) => ({
        regionId: '',
        name,
        dwell: Number.isFinite(v.dwell) ? v.dwell : 0,
      })),
    }))
}
export default function RoutePlanner({
  document,
  draft,
  history,
  onChange,
  selected,
  onSelect,
}: {
  document: RegionDocument | null
  history: NavigationTask[]
  draft: RouteDraft
  onChange: (draft: RouteDraft) => void
  selected: number
  onSelect: (index: number) => void
}) {
  const [loaded] = useState(() => {
    try {
      return { items: readRoutes(), error: '' }
    } catch {
      return {
        items: [] as RouteDraft[],
        error: '本机路线无法读取，已保留原始数据。请检查本机存储后重新打开页面。',
      }
    }
  })
  const [library, setLibrary] = useState<RouteDraft[]>(loaded.items)
  const [message, setMessage] = useState(loaded.error)
  const [libraryOpen, setLibraryOpen] = useState(false)
  const [editing, setEditing] = useState<number | null>(null)
  const [deleteId, setDeleteId] = useState('')
  const patch = (value: Partial<RouteDraft>) => onChange({ ...draft, ...value })
  const persist = (items: RouteDraft[]) => {
    if (loaded.error) {
      setMessage(loaded.error)
      return false
    }
    try {
      localStorage.setItem(storageKey, JSON.stringify(items))
      setLibrary(items)
      return true
    } catch {
      setMessage('路线保存失败：本机存储不可用或空间不足')
      return false
    }
  }
  const fresh = document && routeMatches(draft, document)
  const stops = document?.regions.filter((r) => r.target && (!r.kind || r.kind === 'work')) ?? []
  const bind = {
    mapPath: document?.path ?? '',
    mapRevision: document?.mapRevision ?? '',
    revision: document?.revision ?? '',
  }
  const reorder = (index: number, next: number) => {
    const waypoints = [...draft.waypoints]
    ;[waypoints[index], waypoints[next]] = [waypoints[next], waypoints[index]]
    patch({ waypoints })
    onSelect(next)
  }
  return (
    <div className="route-planner">
      <h3 className="route-step-heading">选择路线</h3>
      <div className="route-actions">
        <button
          className="secondary-button"
          type="button"
          onClick={() => {
            onChange({ ...emptyRoute(), ...bind })
            onSelect(-1)
            setMessage('已新建路线草稿')
          }}
        >
          新建路线
        </button>
        <button
          className="secondary-button"
          type="button"
          aria-expanded={libraryOpen}
          onClick={() => setLibraryOpen(!libraryOpen)}
        >
          我的路线 ({library.length})
        </button>
      </div>
      {libraryOpen && (
        <div className="route-library">
          <p>路线保存在本机 · 加载后可重命名并保存</p>
          {!library.length && <p>尚无保存的路线</p>}
          {library.map((item) => (
            <div key={item.id}>
              <button
                className="route-library-item"
                type="button"
                onClick={() => {
                  const waypoints = item.waypoints.map((p) =>
                    p.regionId
                      ? p
                      : { ...p, regionId: stops.find((r) => r.name === p.name)?.id ?? '' },
                  )
                  onChange({ ...item, waypoints })
                  onSelect(-1)
                  setLibraryOpen(false)
                  setMessage('路线已加载，请核对站点与地图')
                }}
              >
                <strong>{item.name}</strong>
                <span>
                  {item.waypoints.length} 站 · {item.repeat} 轮 ·{' '}
                  {item.mapPath.split('/').slice(-2).join('/') || '旧模板未绑定地图'}
                </span>
                <span>
                  {document && routeMatches(item, document) ? '配置有效' : '需要重新确认'}
                </span>
              </button>
              <p className="inspector-help">
                最近执行：{history.find((t) => t.routeId === item.id)?.message ?? '暂无记录'}
              </p>
              <button className="text-button" type="button" onClick={() => setDeleteId(item.id)}>
                删除
              </button>
              {deleteId === item.id && (
                <div className="route-actions">
                  <span>删除此路线？</span>
                  <button
                    className="stop-button"
                    type="button"
                    onClick={() => {
                      if (persist(library.filter((r) => r.id !== item.id))) setDeleteId('')
                    }}
                  >
                    确认删除
                  </button>
                  <button type="button" onClick={() => setDeleteId('')}>
                    保留
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
      <label className="property-field">
        <span>路线名称</span>
        <input
          aria-label="巡航路线名称"
          maxLength={48}
          value={draft.name}
          onChange={(e) => patch({ name: e.target.value })}
        />
      </label>
      {!!draft.waypoints.length && !fresh && (
        <div className="inline-message warning">
          地图或停车点版本需要重新确认。请核对地图中的每个站点。
          <button
            className="text-button"
            type="button"
            disabled={
              !document ||
              (!!draft.mapPath && draft.mapPath !== document.path) ||
              draft.waypoints.some((p) => !stops.some((r) => r.id === p.regionId))
            }
            onClick={() => {
              patch({
                ...bind,
                waypoints: draft.waypoints.map((p) => ({
                  ...p,
                  name: stops.find((r) => r.id === p.regionId)!.name,
                })),
              })
              setMessage('已确认当前地图与停车点，请保存更新后的路线')
            }}
          >
            已核对，使用当前版本
          </button>
        </div>
      )}
      <h3 className="route-step-heading">核对站点 · {draft.waypoints.length} 站</h3>
      <select
        aria-label="添加巡航目标"
        className="route-add"
        value=""
        disabled={
          !document ||
          draft.waypoints.length >= 20 ||
          (!!draft.mapPath && draft.mapPath !== document.path)
        }
        onChange={(e) => {
          const region = stops.find((r) => r.id === e.target.value)
          if (region) {
            patch({
              ...(!draft.waypoints.length ? bind : {}),
              waypoints: [...draft.waypoints, { regionId: region.id, name: region.name, dwell: 0 }],
            })
            onSelect(draft.waypoints.length)
          }
        }}
      >
        <option value="">＋ 添加停车点（最多 20 站）</option>
        {stops.map((r) => (
          <option key={r.id} value={r.id}>
            {r.name}
          </option>
        ))}
      </select>
      {!draft.waypoints.length && (
        <p className="inspector-help">
          从已保存的停车点添加至少两站。到站后按停车点朝向停靠，再执行停留。
        </p>
      )}
      <ol className="route-stops">
        {draft.waypoints.map((stop, index) => {
          const region = stops.find((r) => r.id === stop.regionId)
          return (
            <li
              key={index}
              className={selected === index ? 'is-selected' : ''}
              data-route-index={index}
            >
              <div className="route-stop-row">
                <button
                  className="route-stop-label"
                  type="button"
                  aria-pressed={selected === index}
                  onClick={() => onSelect(index)}
                >
                  <b>{index + 1}</b>
                  <span>
                    <strong>{stop.name}</strong>
                    <small>
                      {region
                        ? `停留 ${stop.dwell} 秒 · 朝向 ${(((stop.yaw ?? region.target!.yaw) * 180) / Math.PI).toFixed(0)}°`
                        : '停车点已失效，请移除后重新添加'}
                    </small>
                  </span>
                </button>
                <button
                  type="button"
                  aria-label={`编辑第 ${index + 1} 站`}
                  onClick={() => setEditing(editing === index ? null : index)}
                >
                  编辑
                </button>
              </div>
              {editing === index && (
                <div className="route-stop-edit">
                  <label>
                    本站停留（秒）
                    <input
                      aria-label={`第 ${index + 1} 站停留秒数`}
                      type="number"
                      min={0}
                      max={300}
                      value={stop.dwell}
                      onChange={(e) =>
                        patch({
                          waypoints: draft.waypoints.map((p, i) =>
                            i === index ? { ...p, dwell: e.target.valueAsNumber || 0 } : p,
                          ),
                        })
                      }
                    />
                  </label>
                  <label>
                    到达朝向（°）
                    <input
                      aria-label={`第 ${index + 1} 站到达朝向`}
                      type="number"
                      min={-180}
                      max={180}
                      value={Number(
                        (((stop.yaw ?? region?.target?.yaw ?? 0) * 180) / Math.PI).toFixed(1),
                      )}
                      onChange={(e) =>
                        patch({
                          waypoints: draft.waypoints.map((p, i) =>
                            i === index
                              ? { ...p, yaw: ((e.target.valueAsNumber || 0) * Math.PI) / 180 }
                              : p,
                          ),
                        })
                      }
                    />
                  </label>
                  <label className="route-photo-option">
                    <input
                      type="checkbox"
                      checked={stop.capture ?? false}
                      onChange={(e) =>
                        patch({
                          waypoints: draft.waypoints.map((p, i) =>
                            i === index ? { ...p, capture: e.target.checked } : p,
                          ),
                        })
                      }
                    />{' '}
                    到点停稳后拍照
                  </label>
                  <div className="route-actions">
                    <button
                      type="button"
                      aria-label={`上移第 ${index + 1} 个目标`}
                      disabled={index === 0}
                      onClick={() => reorder(index, index - 1)}
                    >
                      ↑ 上移
                    </button>
                    <button
                      type="button"
                      aria-label={`下移第 ${index + 1} 个目标`}
                      disabled={index === draft.waypoints.length - 1}
                      onClick={() => reorder(index, index + 1)}
                    >
                      ↓ 下移
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        patch({ waypoints: draft.waypoints.filter((_, i) => i !== index) })
                        onSelect(-1)
                        setEditing(null)
                      }}
                    >
                      移除
                    </button>
                  </div>
                  <small>默认沿用停车点朝向；在此调整只影响本条巡航。</small>
                </div>
              )}
            </li>
          )
        })}
      </ol>
      <details className="route-execution-settings">
        <summary>
          执行设置 · {draft.repeat} 轮 · 单站 {draft.timeout} 秒
        </summary>
        <div className="route-settings">
          {(
            [
              ['repeat', '循环次数', 1, 100],
              ['timeout', '单站超时（秒）', 10, 1800],
              ['totalTimeout', '巡航总时限（秒）', 10, 86400],
            ] as const
          ).map(([key, label, min, max]) => (
            <label key={key}>
              {label}
              <input
                aria-label={label}
                type="number"
                min={min}
                max={max}
                value={draft[key]}
                onChange={(e) => patch({ [key]: e.target.valueAsNumber || 0 })}
              />
            </label>
          ))}
        </div>
        <p className="inspector-help">
          总时限包含行驶与停留，暂停和等待人工处理不计时。最后一站停留结束后完成；需要返回时，请添加返回停车点。
        </p>
      </details>
      <div className="route-actions">
        <button
          className="primary-button"
          type="button"
          disabled={!validRoute(draft, document)}
          onClick={() => {
            const item = { ...draft, name: draft.name.trim(), id: draft.id || crypto.randomUUID() }
            if (persist([...library.filter((r) => r.id !== item.id), item])) {
              onChange(item)
              setMessage('路线已保存')
            }
          }}
        >
          保存路线
        </button>
        <button
          className="secondary-button"
          type="button"
          disabled={!draft.waypoints.length}
          onClick={() => {
            patch({ id: '', name: `${draft.name.slice(0, 43)} 副本` })
            setMessage('已复制为新草稿，保存后出现在我的路线')
          }}
        >
          复制路线
        </button>
      </div>
      {message && (
        <p role="status" className="inspector-help">
          {message}
        </p>
      )}
    </div>
  )
}

export function RouteMonitor({
  task,
  selected,
  onSelect,
}: {
  task: NavigationTask
  selected: number
  onSelect: (index: number) => void
}) {
  const current = (task.waypointIndex ?? 1) - 1
  return (
    <section className="panel inspector-section route-monitor">
      <h2>{task.routeName || task.name}</h2>
      <p className="route-progress">
        第 {task.routeCycle}/{task.routeRepeat} 轮 · 第 {task.waypointIndex}/{task.routeLength} 站
      </p>
      <p className="inspector-help">
        下一站：
        {task.stations?.[current + 1]?.name ??
          ((task.routeCycle ?? 1) < (task.routeRepeat ?? 1)
            ? task.stations?.[0]?.name
            : '本轮结束后完成')}
      </p>
      <ol className="route-stops">
        {task.stations?.map((station, index) => {
          const result = task.stationResults
            ?.filter((r) => r.cycle === task.routeCycle && r.index === index + 1)
            .at(-1)
          const status =
            index === current && task.status === 'route_blocked'
              ? '待处理'
              : result?.outcome === 'skipped'
                ? '已跳过'
                : result?.outcome === 'succeeded'
                  ? '已到达'
                  : index === current
                    ? '当前站'
                    : '待执行'
          return (
            <li
              key={index}
              className={`${selected === index ? 'is-selected' : ''} ${status === '已到达' ? 'is-complete' : ''}`}
              data-route-index={index}
            >
              <button
                type="button"
                className="route-stop-label"
                onClick={() => onSelect(index)}
                aria-pressed={selected === index}
              >
                <b>{index + 1}</b>
                <span>
                  <strong>{station.name}</strong>
                  <small>停留 {station.dwell} 秒</small>
                </span>
                <span>{status}</span>
              </button>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
