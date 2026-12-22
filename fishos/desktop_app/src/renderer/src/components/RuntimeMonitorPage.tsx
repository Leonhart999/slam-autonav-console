import { useEffect, useRef, useState } from 'react'
import { Boxes, Download, Pause, Play, RefreshCw, Search, Workflow } from 'lucide-react'
import type { MonitorKind, MonitorSnapshot, MonitorResource } from '../../../shared/monitor'
import type { RobotState } from '../../../shared/robot'

const categories = [
  { kind: 'node', label: 'Node' },
  { kind: 'topic', label: 'Topic' },
  { kind: 'service', label: 'Service' },
  { kind: 'action', label: 'Action' },
  { kind: 'device', label: '设备与进程' },
] as const
type Category = (typeof categories)[number]['kind']
type Selection = { kind: MonitorKind; name: string } | null

function MessageTree({ value, name = 'message' }: { value: unknown; name?: string }) {
  if (value && typeof value === 'object') {
    return (
      <details className="monitor-field" open={name === 'message' || name === 'header'}>
        <summary>
          {name}
          {Array.isArray(value) ? ` [${value.length}]` : ''}
        </summary>
        <div>
          {Object.entries(value).map(([key, item]) => (
            <MessageTree key={key} name={key} value={item} />
          ))}
        </div>
      </details>
    )
  }
  return (
    <div className="monitor-field-value">
      <span>{name}</span>
      <code>{String(value)}</code>
    </div>
  )
}

function FrequencyChart({ sample }: { sample: MonitorSnapshot['sample'] }) {
  const points = sample?.trend ?? []
  const maximum = Math.max(1, ...points.map((point) => point.hz)) * 1.15
  const end = points.at(-1)?.time ?? 0
  const coordinates = points
    .map(
      (point) =>
        `${40 + Math.max(0, 1 - (end - point.time) / 30000) * 570},${130 - (point.hz / maximum) * 110}`,
    )
    .join(' ')
  return (
    <svg
      className="monitor-trend"
      viewBox="0 0 640 160"
      role="img"
      aria-label="最近 30 秒的接收频率趋势"
    >
      {[0, 1, 2].map((index) => (
        <g key={index}>
          <line x1="40" y1={20 + index * 55} x2="610" y2={20 + index * 55} />
          <text x="2" y={24 + index * 55}>
            {(maximum * (1 - index / 2)).toFixed(1)}
          </text>
        </g>
      ))}
      <polyline points={coordinates} />
      <text x="40" y="152">
        −30 s
      </text>
      <text x="300" y="152">
        −15 s
      </text>
      <text x="580" y="152">
        现在
      </text>
    </svg>
  )
}

export default function RuntimeMonitorPage({ robot }: { robot: RobotState }) {
  const robotRef = useRef(robot)
  const [viewRobot, setViewRobot] = useState(robot)
  useEffect(() => {
    robotRef.current = robot
  }, [robot])
  const [snapshot, setSnapshot] = useState<MonitorSnapshot | null>(null)
  const [category, setCategory] = useState<Category>('topic')
  const [selection, setSelection] = useState<Selection>(null)
  const selectionRef = useRef<Selection>(null)
  const initialSelection = useRef(false)
  const refreshRef = useRef(true)
  const pauseRef = useRef(false)
  const [paused, setPaused] = useState(false)
  const [search, setSearch] = useState('')
  const [tab, setTab] = useState<'data' | 'relations' | 'logs'>('data')
  const [compactView, setCompactView] = useState<'data' | 'detail'>('data')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [exporting, setExporting] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    let timer: ReturnType<typeof setTimeout>
    async function poll() {
      let delay = 800
      const requested = selectionRef.current
      const refresh = refreshRef.current
      refreshRef.current = false
      try {
        const result = await window.desktop.getMonitorSnapshot(requested, refresh)
        if (!active) return
        if (
          !pauseRef.current &&
          JSON.stringify(requested) === JSON.stringify(selectionRef.current)
        ) {
          setSnapshot(result)
          setViewRobot(robotRef.current)
          setError('')
          setLoading(false)
          if (!initialSelection.current) {
            initialSelection.current = true
            const first =
              result.resources.find(
                (resource) => resource.kind === 'topic' && resource.name === '/scan',
              ) ?? result.resources.find((resource) => resource.kind === 'topic')
            if (first) {
              selectionRef.current = { kind: first.kind, name: first.name }
              setSelection(selectionRef.current)
            }
          }
        }
      } catch (reason) {
        if (!active) return
        delay = 4000
        // Worker failures remain visible even while the data view is frozen.
        setError(reason instanceof Error ? reason.message : '运行监视不可用')
        setLoading(false)
      } finally {
        if (active) timer = setTimeout(() => void poll(), delay)
      }
    }
    timer = setTimeout(() => void poll(), 0)
    return () => {
      active = false
      clearTimeout(timer)
      void window.desktop.stopMonitor().catch(() => {})
    }
  }, [])

  function choose(resource: MonitorResource) {
    initialSelection.current = true
    const next = { kind: resource.kind, name: resource.name }
    selectionRef.current = next
    setSelection(next)
    pauseRef.current = false
    setPaused(false)
    setCategory(resource.kind)
    setTab(resource.kind === 'topic' ? 'data' : 'relations')
  }
  function changeCategory(next: Category) {
    initialSelection.current = true
    setCategory(next)
    selectionRef.current = null
    setSelection(null)
    setTab(next === 'topic' ? 'data' : 'relations')
    setCompactView('data')
    pauseRef.current = false
    setPaused(false)
  }
  async function exportSnapshot() {
    setExporting(true)
    setNotice('')
    try {
      const path = await window.desktop.exportMonitorSnapshot()
      if (path) setNotice(`最新后台快照已保存：${path}`)
    } catch (reason) {
      setNotice(reason instanceof Error ? reason.message : '导出失败')
    } finally {
      setExporting(false)
    }
  }
  const resources = snapshot?.resources ?? []
  const filtered = resources.filter(
    (resource) =>
      resource.kind === category &&
      `${resource.name} ${resource.types.join(' ')}`.toLowerCase().includes(search.toLowerCase()),
  )
  const selected =
    selection &&
    resources.find(
      (resource) => resource.kind === selection.kind && resource.name === selection.name,
    )
  const detail =
    snapshot &&
    selection &&
    snapshot.detail?.resource.kind === selection.kind &&
    snapshot?.detail?.resource.name === selection?.name
      ? snapshot.detail
      : null
  const sample =
    snapshot &&
    selection &&
    snapshot.sample?.topic === selection.name &&
    selection?.kind === 'topic'
      ? snapshot.sample
      : null
  const age = sample?.ageMs
  const observed = sample?.count
    ? age !== null && age !== undefined && age <= 2000
      ? '收到数据'
      : '暂无近期数据'
    : '尚未观测到数据'
  const deviceRows = [
    {
      name: '底盘 Agent',
      value:
        viewRobot.services.agent === 'owned'
          ? '客户端已启动'
          : viewRobot.services.agent === 'external'
            ? '复用外部服务'
            : viewRobot.services.agent === 'failed'
              ? '进程已退出'
              : '未接入',
      note: `${viewRobot.config?.robotIp ?? '—'} · UDP ${viewRobot.config?.agentPort ?? '—'}`,
    },
    {
      name: '雷达驱动',
      value:
        viewRobot.services.lidar === 'owned'
          ? '客户端已启动'
          : viewRobot.services.lidar === 'external'
            ? '复用外部服务'
            : viewRobot.services.lidar === 'failed'
              ? '进程已退出'
              : '未接入',
      note: `${viewRobot.config?.lidarIp ?? '—'} · /scan`,
    },
    {
      name: '摄像头 HTTP 视频流',
      value: viewRobot.config?.cameraIp ? '已知地址' : '尚未发现地址',
      note: viewRobot.config?.cameraIp
        ? `http://${viewRobot.config.cameraIp}:81/stream`
        : '在设备与遥控中发现并预览',
    },
  ]

  return (
    <div className={`runtime-monitor compact-${compactView} category-${category}`}>
      <section className="panel monitor-toolbar" aria-label="运行监视工具栏">
        <span>
          ROS Domain <strong>{snapshot?.domainId ?? viewRobot.config?.domainId ?? '—'}</strong>
        </span>
        <span className="monitor-mode">
          {error ? '监视异常' : loading ? '加载中' : paused ? '显示已暂停' : '监视中'} · 只读
        </span>
        <label className="monitor-search">
          <Search size={16} />
          <input
            aria-label="搜索资源"
            placeholder="搜索名称或类型"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </label>
        <button
          className="secondary-button"
          onClick={() => {
            refreshRef.current = true
            pauseRef.current = false
            setPaused(false)
          }}
        >
          <RefreshCw size={15} />
          刷新目录
        </button>
        <button
          className="secondary-button"
          onClick={() => {
            pauseRef.current = !pauseRef.current
            setPaused(pauseRef.current)
          }}
        >
          {paused ? <Play size={15} /> : <Pause size={15} />}
          {paused ? '继续显示' : '暂停显示'}
        </button>
        <button
          className="secondary-button"
          disabled={!snapshot || exporting}
          title="导出最新后台快照；暂停显示不会暂停后台采样"
          onClick={() => void exportSnapshot()}
        >
          <Download size={15} />
          导出最新快照
        </button>
      </section>
      {error && (
        <p className="monitor-alert" role="alert">
          {error}。可在运行诊断 → 运行环境中检查依赖，再刷新重试。
        </p>
      )}
      {notice && (
        <p className="monitor-notice" role="status">
          {notice}
        </p>
      )}
      {snapshot?.error && (
        <p className="monitor-alert" role="alert">
          {snapshot.error} · 当前目录可能已过期
        </p>
      )}
      {snapshot?.truncated && (
        <p className="monitor-alert">
          目录较大，仅显示前 1500 项。关联查询及消息数组也有长度限制。
        </p>
      )}
      <div className="monitor-columns">
        <aside className="panel monitor-directory" aria-label="资源目录">
          <h2>
            <Boxes size={17} />
            资源目录
          </h2>
          {categories.map((item) => (
            <button
              key={item.kind}
              className={category === item.kind ? 'is-selected' : ''}
              aria-pressed={category === item.kind}
              onClick={() => changeCategory(item.kind)}
            >
              <span>{item.label}</span>
              <span>
                {item.kind === 'device'
                  ? deviceRows.length
                  : resources.filter((resource) => resource.kind === item.kind).length}
              </span>
            </button>
          ))}
          <details className="monitor-help">
            <summary>监视说明</summary>
            <p>发现资源不代表运行正常。</p>
            <p>只查看，不发送控制指令。</p>
            <p>仅选中 Topic 接收数据；其他话题的状态为“已发现”。</p>
            <p>暂停仅冻结视图，后台继续采样。</p>
            <p>ROS Domain 使用当前运行环境配置；更改后重启客户端。</p>
          </details>
        </aside>
        <div className="monitor-center">
          <section className="panel monitor-list" aria-label="资源列表">
            <div className="panel-heading">
              <h2>{categories.find((item) => item.kind === category)?.label}</h2>
              <span>
                {category === 'device'
                  ? '客户端已知服务与地址'
                  : `${filtered.length} 项 · ${snapshot ? new Date(snapshot.graphAt).toLocaleTimeString('zh-CN') : '等待目录'}`}
              </span>
              {category !== 'device' && (
                <div className="monitor-compact-switch" role="group" aria-label="资源查看方式">
                  <button
                    aria-pressed={compactView === 'data'}
                    onClick={() => setCompactView('data')}
                  >
                    监视视图
                  </button>
                  <button
                    aria-pressed={compactView === 'detail'}
                    onClick={() => setCompactView('detail')}
                  >
                    资源详情
                  </button>
                </div>
              )}
            </div>
            {category === 'device' ? (
              <div className="monitor-devices">
                {deviceRows.map((row) => (
                  <article key={row.name}>
                    <h3>{row.name}</h3>
                    <strong>{row.value}</strong>
                    <p>{row.note}</p>
                  </article>
                ))}
                <p className="muted-text">
                  摄像头通过 HTTP 获取视频，不假定存在 ROS
                  图像话题。进程来源不等于数据健康；实时状态请查看设备与遥控。
                </p>
              </div>
            ) : (
              <div className="monitor-table-scroll">
                <table className="monitor-table">
                  <thead>
                    <tr>
                      <th>名称</th>
                      <th>
                        {category === 'node'
                          ? '资源类型'
                          : category === 'topic'
                            ? '消息类型'
                            : '接口类型'}
                      </th>
                      {category === 'topic' && <th>发布 / 订阅</th>}
                      <th>观测状态</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((resource) => (
                      <tr
                        key={`${resource.kind}:${resource.name}`}
                        className={selected?.name === resource.name ? 'is-selected' : ''}
                      >
                        <td>
                          <button
                            onClick={() => choose(resource)}
                            aria-pressed={selected?.name === resource.name}
                          >
                            {resource.name}
                          </button>
                        </td>
                        <td className="monitor-type-cell" title={resource.types.join(' · ')}>
                          {resource.types.length
                            ? resource.types.map((type) => (
                                <code key={type}>
                                  {type.split('/').map((part, index) => (
                                    <span key={index}>
                                      {index > 0 && '/'}
                                      <wbr />
                                      {part}
                                    </span>
                                  ))}
                                </code>
                              ))
                            : 'ROS 节点'}
                        </td>
                        {category === 'topic' && (
                          <td>
                            {resource.publishers === null
                              ? '—'
                              : `${resource.publishers} / ${resource.subscribers}`}
                          </td>
                        )}
                        <td>
                          {resource.kind === 'topic' && sample?.topic === resource.name
                            ? observed
                            : '已发现'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {!filtered.length && (
                  <p className="monitor-empty">
                    {loading
                      ? '正在发现 ROS 资源…'
                      : '未发现匹配资源。请检查 ROS Domain、服务运行状态和搜索条件。'}
                  </p>
                )}
              </div>
            )}
          </section>
          {category !== 'device' && (
            <section className="panel monitor-data" aria-label="资源实时详情">
              <div className="monitor-tabs" role="tablist" aria-label="监视数据视图">
                {(
                  [
                    ...(category === 'topic' ? [{ id: 'data', label: '实时数据' } as const] : []),
                    { id: 'relations', label: '关联关系' },
                    { id: 'logs', label: '相关日志' },
                  ] as const
                ).map((item) => (
                  <button
                    key={item.id}
                    role="tab"
                    aria-selected={tab === item.id}
                    className={tab === item.id ? 'is-selected' : ''}
                    onClick={() => setTab(item.id)}
                  >
                    {item.label}
                  </button>
                ))}
                <span>
                  {paused
                    ? '视图已冻结'
                    : category === 'topic'
                      ? '按需订阅 · 消息摘要最多 5 次/秒'
                      : '只读关联 · 不执行调用'}
                </span>
              </div>
              {tab === 'data' ? (
                !sample ? (
                  <p className="monitor-empty">
                    选择一个 Topic 查看接收频率和消息字段。Service 和 Action
                    仅显示关联，不调用或下发任务。
                  </p>
                ) : (
                  <>
                    <div className="monitor-metrics">
                      <div>
                        <span>接收频率（近 2 秒）</span>
                        <strong>{sample.hz.toFixed(1)} Hz</strong>
                      </div>
                      <div>
                        <span>最近接收</span>
                        <strong>
                          {age === null || age === undefined
                            ? '—'
                            : age < 1000
                              ? `${age} ms 前`
                              : `${(age / 1000).toFixed(1)} s 前`}
                        </strong>
                      </div>
                      <div>
                        <span>累计接收</span>
                        <strong>{sample.count}</strong>
                      </div>
                    </div>
                    {sample.error && <p className="monitor-alert">{sample.error}</p>}
                    <h3>接收频率 · 最近 30 秒</h3>
                    <FrequencyChart sample={sample} />
                    <details className="monitor-summary">
                      <summary>最近消息摘要 · 数组最多预览 16 项</summary>
                      {sample.message === null ? (
                        <p>
                          尚未观测到数据。事件话题可能暂未发布；监视订阅使用 BEST_EFFORT /
                          VOLATILE，不读取历史缓存。
                        </p>
                      ) : (
                        <pre>{JSON.stringify(sample.message, null, 2)}</pre>
                      )}
                    </details>
                  </>
                )
              ) : tab === 'relations' ? (
                <div className="monitor-relations">
                  {detail?.endpoints.map((endpoint, index) => (
                    <p key={`${endpoint.node}-${index}`}>
                      <strong>{endpoint.role}</strong>
                      <code>{endpoint.node}</code>
                    </p>
                  ))}
                  {detail?.relations.map((relation, index) => (
                    <p key={`${relation.name}-${index}`}>
                      <strong>{relation.role}</strong>
                      <button
                        onClick={() => choose({ ...relation, publishers: null, subscribers: null })}
                      >
                        {relation.name}
                      </button>
                    </p>
                  ))}
                  {!detail?.endpoints.length && !detail?.relations.length && (
                    <p className="monitor-empty">
                      {selection
                        ? '该资源暂无关联信息，目录会持续更新。'
                        : `选择一个 ${categories.find((item) => item.kind === category)?.label} 查看关联节点与通信接口。`}
                    </p>
                  )}
                </div>
              ) : (
                <div className="monitor-log">
                  <p className="muted-text">
                    客户端已捕获的最近进程日志；不代表所有 ROS 节点日志。
                  </p>
                  {viewRobot.logs.length ? (
                    viewRobot.logs.map((entry, index) => (
                      <p key={index}>
                        <time>{entry.time}</time> {entry.message}
                      </p>
                    ))
                  ) : (
                    <p>暂无日志。可导出运行诊断包进行排查。</p>
                  )}
                </div>
              )}
            </section>
          )}
        </div>
        {category !== 'device' && (
          <aside className="panel monitor-detail" aria-label="资源详情">
            <h2>
              <Workflow size={17} />
              {selection
                ? categories.find((item) => item.kind === selection.kind)?.label
                : '资源'}{' '}
              详情
            </h2>
            {!selection ? (
              <p className="monitor-empty">选择一个资源查看详情。</p>
            ) : !selected ? (
              <p className="monitor-empty">等待更新；资源可能已退出当前目录。</p>
            ) : (
              <>
                <h3 className="monitor-resource-name">{selected.name}</h3>
                <p className="muted-text">{selected.types.join(' · ') || 'ROS 节点'}</p>
                <div className="monitor-detail-section">
                  <h3>观测状态</h3>
                  <p>
                    {selection.kind === 'topic'
                      ? observed
                      : selection.kind === 'node'
                        ? '已发现 · 节点接口只读'
                        : '已发现 · 未执行调用'}
                  </p>
                </div>
                {detail?.error && <p className="monitor-alert">{detail.error}</p>}
                <div className="monitor-detail-section">
                  <h3>关联节点</h3>
                  {detail?.endpoints.length ? (
                    detail.endpoints.map((endpoint, index) => (
                      <details key={`${endpoint.node}-${index}`} open={index === 0}>
                        <summary>
                          {endpoint.role} · {endpoint.node}
                        </summary>
                        {endpoint.qos && (
                          <dl className="monitor-qos">
                            {Object.entries(endpoint.qos).map(([key, value]) => (
                              <div key={key}>
                                <dt>{key}</dt>
                                <dd>{value}</dd>
                              </div>
                            ))}
                          </dl>
                        )}
                      </details>
                    ))
                  ) : (
                    <p className="muted-text">
                      {selection.kind === 'node'
                        ? '在关联关系页查看发布、订阅和服务接口。'
                        : '暂无关联或正在查询。'}
                    </p>
                  )}
                </div>
                {selection.kind === 'topic' && (
                  <div className="monitor-detail-section">
                    <h3>消息字段</h3>
                    {sample?.message !== null && sample?.message !== undefined ? (
                      <MessageTree value={sample.message} />
                    ) : (
                      <p className="muted-text">尚无消息；仅选中的 Topic 接收实时数据。</p>
                    )}
                  </div>
                )}
                {selection.kind === 'topic' ? (
                  <p className="muted-text">
                    大数组、文本和深层字段会截断；不显示完整视频或点云载荷。
                  </p>
                ) : (
                  <p className="muted-text">
                    {selection.kind === 'node'
                      ? '发布、订阅和服务接口可在关联关系中查看。'
                      : `${selection.kind === 'service' ? '服务' : '动作'}接口仅展示类型和关联节点，不发送请求。`}
                  </p>
                )}
              </>
            )}
          </aside>
        )}
      </div>
    </div>
  )
}
