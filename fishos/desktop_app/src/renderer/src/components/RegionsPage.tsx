import { useEffect, useState } from 'react'
import { FolderOpen, Plus, Save, Trash2, RefreshCw, Undo2 } from 'lucide-react'
import type { MapEntry, Region, RegionDocument, RegionMode, Point } from '../../../shared/regions'
import MapCanvas from './MapCanvas'

const hints: Record<RegionMode, string> = {
  pan: '拖动平移，滚轮缩放；点击区域或列表选择。右键拖动可在任意工具下平移。',
  draw: '按边界顺序点击添加顶点（3～100 个），最后点击“完成边界”，无需重复起点。',
  edit: '拖动蓝色顶点修改边界，也可在右侧编辑顶点坐标。右键拖动平移地图。',
  target: '在停车位置按下鼠标，拖向车头朝向后松开。虚线圆表示 10 cm 检查范围。',
}

export default function RegionsPage({
  onDirtyChange,
}: {
  onDirtyChange: (dirty: boolean) => void
}) {
  const [maps, setMaps] = useState<MapEntry[]>([])
  const [document, setDocument] = useState<RegionDocument | null>(null)
  const [regions, setRegions] = useState<Region[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [mode, setMode] = useState<RegionMode>('pan')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [pendingPath, setPendingPath] = useState<string | null>(null)
  const [pendingDelete, setPendingDelete] = useState<string | null>(null)
  const selected = regions.find((region) => region.id === selectedId)
  const dirty = document !== null && JSON.stringify(regions) !== JSON.stringify(document.regions)

  const accept = (next: RegionDocument) => {
    setDocument(next)
    setRegions(next.regions)
    setSelectedId(next.regions[0]?.id ?? null)
    setMode('pan')
    setError('')
  }

  useEffect(() => {
    let active = true
    void window.desktop
      .listRegionMaps()
      .then((next) => {
        if (active) setMaps(next)
      })
      .catch((e: Error) => {
        if (active) setError(e.message)
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    onDirtyChange(dirty)
    window.desktop.setRegionsDirty(dirty)
    if (!dirty) return
    const guard = (event: BeforeUnloadEvent) => {
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', guard)
    return () => window.removeEventListener('beforeunload', guard)
  }, [dirty, onDirtyChange])

  useEffect(
    () => () => {
      window.desktop.setRegionsDirty(false)
      onDirtyChange(false)
    },
    [onDirtyChange],
  )

  const run = async (operation: () => Promise<void>) => {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await operation()
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }
  const load = (path: string) => {
    setPendingPath(null)
    void run(async () => accept(await window.desktop.loadRegions(path)))
  }
  const open = (path: string) => {
    if (path) {
      if (dirty) setPendingPath(path)
      else load(path)
    }
  }
  const patch = (change: Partial<Region>) => {
    setRegions((old) =>
      old.map((region) => (region.id === selectedId ? { ...region, ...change } : region)),
    )
    setNotice('')
  }
  const addPoint = (point: Point) => {
    if (!selected || selected.polygon.length >= 100) return
    patch({ polygon: [...selected.polygon, point] })
  }
  const vertex = (index: number, point: Point) => {
    if (selected) patch({ polygon: selected.polygon.map((p, i) => (i === index ? point : p)) })
  }
  const add = () => {
    let index = regions.length + 1
    while (regions.some((r) => r.name === `区域 ${index}`)) index++
    const region: Region = {
      id: crypto.randomUUID(),
      name: `区域 ${index}`,
      polygon: [],
      target: null,
      kind: 'work',
    }
    setRegions([...regions, region])
    setSelectedId(region.id)
    setMode('draw')
    setNotice('')
  }
  const select = (id: string) => {
    setSelectedId(id)
    setMode((regions.find((r) => r.id === id)?.polygon.length ?? 0) < 3 ? 'draw' : 'edit')
  }

  return (
    <div className="regions-workspace">
      <section className="panel region-map-toolbar" aria-label="区域地图工具栏">
        <label className="region-map-selector">
          <span>已保存地图</span>
          <select
            aria-label="选择区域地图"
            className="region-map-select"
            value={document?.path ?? ''}
            disabled={busy}
            onChange={(event) => open(event.target.value)}
          >
            <option value="">请选择地图</option>
            {document && !maps.some((m) => m.path === document.path) && (
              <option value={document.path}>{document.path}</option>
            )}
            {maps.map((map) => (
              <option key={map.path} value={map.path}>
                {map.name}
              </option>
            ))}
          </select>
        </label>
        <div className="region-map-actions">
          <button
            className="secondary-button"
            disabled={busy}
            onClick={() =>
              void run(async () => {
                const path = await window.desktop.chooseRegionMap()
                if (path) {
                  if (dirty) setPendingPath(path)
                  else accept(await window.desktop.loadRegions(path))
                }
              })
            }
          >
            <FolderOpen size={16} />
            打开地图文件
          </button>
          <button
            className="secondary-button"
            disabled={busy}
            onClick={() => void run(async () => setMaps(await window.desktop.listRegionMaps()))}
          >
            <RefreshCw size={16} />
            刷新列表
          </button>
          <button
            className="primary-button"
            disabled={busy || !document || !dirty || mode === 'draw'}
            onClick={() =>
              void run(async () => {
                if (!document) return
                const next = await window.desktop.saveRegions({
                  path: document.path,
                  mapRevision: document.mapRevision,
                  revision: document.revision,
                  regions,
                })
                accept(next)
                setNotice(`区域已保存：${next.regionsPath}`)
              })
            }
          >
            <Save size={16} />
            {busy ? '处理中…' : '保存全部区域'}
          </button>
        </div>
      </section>
      <div className="region-intro">
        <p>离线编辑，无需连接小车。保存后重新启动导航环境，区域变更才会生效。</p>
        <details>
          <summary>区域用途与生效规则</summary>
          <p>
            作业区可设置停车目标；禁行区禁止小车进入；限速区限制导航速度。
            区域可相邻或重叠，重叠限速按更低值生效。 禁行与限速由 Nav2 的代价地图和速度过滤器执行。
          </p>
        </details>
      </div>
      {pendingPath && (
        <div
          role="alertdialog"
          aria-label="放弃区域修改"
          className="rounded-xl border border-amber-300 bg-amber-50 p-4"
        >
          <p className="text-sm">区域修改尚未保存，重新加载或切换地图会丢失这些修改。</p>
          <div className="mt-3 flex gap-3">
            <button className="secondary-button" onClick={() => setPendingPath(null)}>
              继续编辑
            </button>
            <button className="secondary-button" onClick={() => load(pendingPath)}>
              放弃并加载
            </button>
          </div>
        </div>
      )}
      {error && (
        <p
          role="alert"
          className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800"
        >
          {error}
        </p>
      )}
      {notice && (
        <p
          role="status"
          className="break-all rounded-xl bg-emerald-50 p-4 text-sm text-emerald-800"
        >
          {notice}
        </p>
      )}
      {document ? (
        <fieldset disabled={busy} className="region-editor-shell disabled:opacity-60">
          <div className="region-editor-layout">
            <section className="region-map-panel panel">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-sm font-semibold">
                  地图与区域{' '}
                  <span className="ml-2 font-normal text-slate-500">
                    {dirty ? '有未保存修改' : '已保存'}
                  </span>
                </h2>
                <div className="region-editor-tools" role="group" aria-label="地图编辑工具">
                  {(
                    [
                      ['pan', '平移'],
                      ['edit', '编辑边界'],
                      ['target', '设置停车点'],
                    ] as const
                  ).map(([id, label]) => (
                    <button
                      key={id}
                      disabled={
                        (id !== 'pan' && (!selected || selected.polygon.length < 3)) ||
                        mode === 'draw'
                      }
                      className="secondary-button"
                      aria-pressed={mode === id}
                      onClick={() => setMode(id)}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </div>
              <div className={`region-canvas ${busy ? 'pointer-events-none' : ''}`}>
                <MapCanvas
                  key={document.mapRevision + document.path}
                  frame={document.frame}
                  pose={null}
                  fill
                  editor={{
                    mode,
                    regions,
                    selectedId,
                    onPoint: addPoint,
                    onVertex: vertex,
                    onTarget: (target) => patch({ target }),
                    onSelect: select,
                  }}
                />
              </div>
              <p className="mt-3 text-xs leading-6 text-slate-500">{hints[mode]}</p>
              {mode === 'draw' && selected && (
                <div className="mt-3 flex gap-2">
                  <button
                    className="secondary-button"
                    disabled={!selected.polygon.length}
                    onClick={() => patch({ polygon: selected.polygon.slice(0, -1) })}
                  >
                    <Undo2 size={15} />
                    撤销顶点
                  </button>
                  <button
                    className="primary-button"
                    disabled={selected.polygon.length < 3}
                    onClick={() => setMode('edit')}
                  >
                    完成边界（{selected.polygon.length} 点）
                  </button>
                </div>
              )}
              <p className="mt-2 text-xs text-slate-400">
                {document.frame.width} × {document.frame.height} 格 ·{' '}
                {document.frame.resolution.toFixed(3)} m / 格 · 坐标系 map
              </p>
            </section>
            <div className="region-sidebar">
              <section className="region-list-panel panel">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold">区域列表 · {regions.length}</h2>
                  <button
                    aria-label="新增区域"
                    className="secondary-button"
                    disabled={mode === 'draw' || regions.length >= 200}
                    onClick={add}
                  >
                    <Plus size={16} />
                    新增
                  </button>
                </div>
                {!regions.length && (
                  <p className="mt-5 text-sm leading-6 text-slate-500">
                    暂无区域。点击“新增”，在地图上依次选择边界顶点。
                  </p>
                )}
                <div className="region-list">
                  {regions.map((region) => (
                    <div
                      key={region.id}
                      className={`rounded-lg border p-3 ${selectedId === region.id ? 'border-sky-400 bg-sky-50' : 'border-slate-200'}`}
                    >
                      <button
                        aria-label={`选择区域 ${region.name}`}
                        className="w-full text-left"
                        aria-pressed={selectedId === region.id}
                        onClick={() => select(region.id)}
                      >
                        <p className="break-all text-sm font-medium">{region.name || '未命名'}</p>
                        <p className="mt-1 text-xs text-slate-500">
                          {region.polygon.length} 个顶点 ·{' '}
                          {(region.kind ?? 'work') === 'keepout'
                            ? '禁行区'
                            : region.kind === 'speed'
                              ? `限速区 · ${region.speedPercent ?? 50}%`
                              : region.target
                                ? '已设停车点'
                                : '未设停车点'}
                        </p>
                      </button>
                      <button
                        aria-label={`删除区域 ${region.name}`}
                        className="mt-2 text-xs text-red-600"
                        onClick={() => setPendingDelete(region.id)}
                      >
                        <Trash2 size={13} className="mr-1 inline" />
                        删除
                      </button>
                    </div>
                  ))}
                </div>
              </section>
              {selected && (
                <section className="region-properties panel" aria-label="选中区域属性">
                  <h2>区域属性</h2>
                  <div className="region-properties-name">
                    <label className="min-w-56 flex-1 text-sm font-medium">
                      区域名称
                      <input
                        aria-label="区域名称"
                        maxLength={64}
                        className="mt-2 block w-full rounded-lg border border-slate-200 p-2.5 font-normal"
                        value={selected.name}
                        onChange={(event) => patch({ name: event.target.value })}
                      />
                    </label>
                    <button
                      className="secondary-button"
                      onClick={() => {
                        patch({ polygon: [], target: null })
                        setMode('draw')
                      }}
                    >
                      重画边界
                    </button>
                  </div>
                  <div className="region-properties-fields">
                    <label className="w-full text-sm font-medium">
                      区域用途
                      <select
                        aria-label="区域用途"
                        className="mt-2 block w-full max-w-sm rounded-lg border border-slate-200 p-2.5"
                        value={selected.kind ?? 'work'}
                        onChange={(event) => {
                          const kind = event.target.value as NonNullable<Region['kind']>
                          patch({ kind, target: kind === 'work' ? selected.target : null })
                        }}
                      >
                        <option value="work">作业区 / 停车区</option>
                        <option value="keepout">禁行区</option>
                        <option value="speed">限速区</option>
                      </select>
                    </label>
                    {selected.kind === 'speed' && (
                      <label className="text-sm">
                        限速（最大速度百分比）
                        <input
                          aria-label="区域限速百分比"
                          type="number"
                          min={1}
                          max={100}
                          step={1}
                          className="mt-2 block w-40 rounded-lg border border-slate-200 p-2"
                          value={selected.speedPercent ?? 50}
                          onChange={(event) => patch({ speedPercent: event.target.valueAsNumber })}
                        />
                        <span className="mt-1 block text-xs text-slate-500">
                          当前底盘导航最大线速度 0.10 m/s；50% 对应 0.05 m/s。
                        </span>
                      </label>
                    )}
                    {(!selected.kind || selected.kind === 'work') && (
                      <>
                        <h3 className="w-full text-sm font-medium">停车点与朝向</h3>
                        {selected.target ? (
                          <>
                            {(['x', 'y', 'yaw'] as const).map((key) => (
                              <label key={key} className="text-xs text-slate-500">
                                {key === 'yaw' ? '朝向（°）' : `${key.toUpperCase()}（m）`}
                                <input
                                  aria-label={`停车${key}`}
                                  type="number"
                                  step={key === 'yaw' ? '1' : '0.01'}
                                  className="mt-2 block w-32 rounded-lg border border-slate-200 p-2 text-sm text-slate-800"
                                  value={Number(
                                    (
                                      selected.target![key] * (key === 'yaw' ? 180 / Math.PI : 1)
                                    ).toFixed(4),
                                  )}
                                  onChange={(event) => {
                                    if (Number.isFinite(event.target.valueAsNumber))
                                      patch({
                                        target: {
                                          ...selected.target!,
                                          [key]:
                                            event.target.valueAsNumber *
                                            (key === 'yaw' ? Math.PI / 180 : 1),
                                        },
                                      })
                                  }}
                                />
                              </label>
                            ))}
                            <button
                              className="secondary-button"
                              onClick={() => patch({ target: null })}
                            >
                              清除停车点
                            </button>
                          </>
                        ) : (
                          <p className="text-sm text-slate-500">
                            尚未设置。完成边界后使用地图上方的“设置停车点”。
                          </p>
                        )}
                      </>
                    )}
                  </div>
                  <p className="mt-3 text-xs text-slate-500">
                    可先保存边界，之后补充停车点。停车点必须在区域内，周围 10 cm
                    不得有障碍或未知格；这不代表导航路径已经可达。
                  </p>
                  {selected.kind === 'keepout' || selected.kind === 'speed' ? (
                    <p className="mt-2 text-xs text-amber-700">
                      导航过滤掩码按 20 cm 方形底盘向区域边界外扩约 14.2
                      cm。保存后关闭并重新启动导航环境，过滤区才会更新。
                    </p>
                  ) : null}
                  <details className="mt-5">
                    <summary className="cursor-pointer text-sm font-medium">
                      顶点坐标（米） · {selected.polygon.length}
                    </summary>
                    <div className="mt-3 max-h-64 space-y-2 overflow-auto">
                      {selected.polygon.map((point, index) => (
                        <div key={index} className="flex items-center gap-2 text-xs">
                          <span className="w-6 text-slate-500">{index + 1}</span>
                          {([0, 1] as const).map((axis) => (
                            <input
                              key={axis}
                              aria-label={`顶点 ${index + 1} ${axis ? 'Y' : 'X'}`}
                              type="number"
                              step="0.01"
                              className="w-32 rounded border border-slate-200 p-2"
                              value={Number(point[axis].toFixed(4))}
                              onChange={(event) => {
                                if (Number.isFinite(event.target.valueAsNumber)) {
                                  const next: Point = [...point]
                                  next[axis] = event.target.valueAsNumber
                                  vertex(index, next)
                                }
                              }}
                            />
                          ))}
                          <button
                            className="text-red-600 disabled:opacity-30"
                            disabled={selected.polygon.length <= 3 && mode !== 'draw'}
                            onClick={() =>
                              patch({ polygon: selected.polygon.filter((_, i) => i !== index) })
                            }
                          >
                            移除顶点
                          </button>
                        </div>
                      ))}
                    </div>
                  </details>
                </section>
              )}
              {!selected && (
                <section className="region-properties panel">
                  <h2>区域属性</h2>
                  <p className="text-sm text-slate-500">选择一个区域查看名称、用途与停车点。</p>
                </section>
              )}
            </div>
          </div>
          {pendingDelete && (
            <div
              role="alertdialog"
              aria-label="删除区域"
              className="rounded-xl border border-red-200 bg-red-50 p-4"
            >
              <p className="text-sm">
                删除「{regions.find((r) => r.id === pendingDelete)?.name}
                」及其停车点？保存全部区域后生效。
              </p>
              <div className="mt-3 flex gap-3">
                <button className="secondary-button" onClick={() => setPendingDelete(null)}>
                  取消删除
                </button>
                <button
                  className="secondary-button"
                  onClick={() => {
                    setRegions(regions.filter((r) => r.id !== pendingDelete))
                    if (selectedId === pendingDelete) {
                      setSelectedId(null)
                      setMode('pan')
                    }
                    setPendingDelete(null)
                  }}
                >
                  确认删除
                </button>
              </div>
            </div>
          )}
          {document.issues.length > 0 && (
            <p className="rounded-xl bg-amber-50 p-4 text-sm text-amber-900">
              载入时发现需要修正的区域：{document.issues.join('；')}。修正后重新保存。
            </p>
          )}
          <div className="region-file-details">
            <p className="min-w-0 flex-1 break-all">区域文件：{document.regionsPath}</p>
            <button className="secondary-button" onClick={() => open(document.path)}>
              重新加载
            </button>
          </div>
        </fieldset>
      ) : (
        <section className="rounded-2xl border border-dashed border-slate-300 bg-white px-8 py-20 text-center">
          <h2 className="font-semibold">先选择一张已保存的地图</h2>
          <p className="mt-3 text-sm text-slate-500">
            从上方列表选择本机地图，或使用“打开地图文件”选择其他目录中的地图（YAML）。
            新建地图请先在 SLAM 建图页保存。
          </p>
        </section>
      )}
    </div>
  )
}
