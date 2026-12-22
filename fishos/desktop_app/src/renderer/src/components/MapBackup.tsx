import { useEffect, useState } from 'react'
import { Archive, Download, FolderOpen, Map, RotateCcw, Upload } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import type { MapEntry } from '../../../shared/regions'
import {
  routeStorageKey,
  type BackupPreview,
  type BackupRestore,
  type BackupRoute,
} from '../../../shared/backup'

function storedRoutes(): BackupRoute[] {
  const raw = localStorage.getItem(routeStorageKey)
  if (!raw) return []
  const routes = JSON.parse(raw)
  if (
    !Array.isArray(routes) ||
    routes.some((r) => !r || typeof r.id !== 'string' || typeof r.mapPath !== 'string')
  )
    throw new Error('本机路线存储格式无效，已保留原数据，请先检查任务中心')
  return routes
}

function importRoutes(result: BackupRestore): void {
  if (!result.routes.length) return
  const existing = storedRoutes()
  const ids = new Set(existing.map((route) => route.id))
  const added = result.routes.filter((route) => !ids.has(route.id))
  if (existing.length + added.length > 500)
    throw new Error('路线库超过 500 条，请清理不再使用的模板后重试')
  // One localStorage write either commits the complete library or preserves the old value.
  localStorage.setItem(routeStorageKey, JSON.stringify([...existing, ...added]))
}

export default function MapBackup({ robot }: { robot: RobotState }) {
  const [maps, setMaps] = useState<MapEntry[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [preview, setPreview] = useState<BackupPreview | null>(null)
  const [pending, setPending] = useState<BackupRestore | null>(null)
  const blocked =
    robot.armed ||
    robot.mapping.unsaved ||
    robot.mapping.saving ||
    ['starting', 'running', 'stopping'].includes(robot.mapping.status) ||
    !!robot.navigation.mapPath ||
    !['idle', 'error'].includes(robot.navigation.status)

  useEffect(() => {
    let active = true
    window.desktop
      .listRegionMaps()
      .then((items) => {
        if (!active) return
        setMaps(items)
        setSelected(items.slice(0, 100).map((map) => map.path))
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : String(reason))
      })
    return () => {
      active = false
    }
  }, [])

  const run = async (action: () => Promise<void>) => {
    setBusy(true)
    setError('')
    setMessage('')
    try {
      await action()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason))
    } finally {
      setBusy(false)
    }
  }
  const refresh = async () => {
    const items = await window.desktop.listRegionMaps()
    setMaps(items)
    setSelected((paths) => paths.filter((path) => items.some((item) => item.path === path)))
  }
  const finishRestore = (result: BackupRestore) => {
    try {
      importRoutes(result)
      setPending(null)
      setMessage(
        `已恢复 ${result.maps.length} 张地图、${result.routes.length} 条路线。目录：${result.directory}。请在任务中心选择恢复的地图并重新定位。${result.warnings.join('；')}`,
      )
    } catch (reason) {
      setPending(result)
      throw new Error(
        `地图已恢复，但路线尚未写入本机存储：${reason instanceof Error ? reason.message : String(reason)}。可点击“重试保存路线”；路线副本保留在 ${result.directory}/restored-routes.json。`,
        { cause: reason },
      )
    }
  }

  return (
    <section className="map-backup" aria-label="地图与路线备份">
      <div className="backup-heading">
        <div>
          <h2>
            <Archive size={17} /> 地图与路线备份
          </h2>
          <p className="muted-text">保存地图、区域与巡航路线，便于迁移设备或恢复场地数据。</p>
        </div>
        <span className="backup-format">ZIP 归档</span>
      </div>
      {blocked && (
        <p className="inline-message warning">
          请先保存地图和区域、停止遥控，并关闭建图与导航环境。
        </p>
      )}
      <fieldset disabled={busy || blocked}>
        <legend className="sr-only">地图备份与恢复操作</legend>
        <div className="backup-workspace">
          <section className="backup-pane" aria-label="导出地图备份">
            <div className="backup-pane-heading">
              <h3>选择要备份的地图</h3>
              <span>
                已选 {selected.length} / {maps.length}
              </span>
            </div>
            <div className="backup-map-actions backup-toolbar">
              <button
                className="secondary-button"
                onClick={() => setSelected(maps.slice(0, 100).map((m) => m.path))}
              >
                全选（最多 100 张）
              </button>
              <button className="secondary-button" onClick={() => setSelected([])}>
                清空选择
              </button>
              <button className="secondary-button" onClick={() => void run(refresh)}>
                <RotateCcw size={14} />
                刷新地图
              </button>
              <button
                className="secondary-button"
                onClick={() =>
                  void run(async () => {
                    const path = await window.desktop.chooseRegionMap()
                    if (!path) return
                    const document = await window.desktop.loadRegions(path)
                    if (!maps.some((map) => map.path === document.path))
                      setMaps((items) => [
                        ...items,
                        { path: document.path, name: document.path, modified: 0 },
                      ])
                    setSelected((items) => [...new Set([...items, document.path])].slice(0, 100))
                  })
                }
              >
                <FolderOpen size={14} />
                添加其他地图
              </button>
            </div>
            <div className="backup-map-list">
              {!maps.length && (
                <p className="muted-text">暂无已保存地图，可添加其他目录中的地图 YAML。</p>
              )}
              {maps.map((map) => (
                <label
                  key={map.path}
                  title={map.path}
                  className={selected.includes(map.path) ? 'is-selected' : ''}
                >
                  <input
                    type="checkbox"
                    aria-label={map.name}
                    checked={selected.includes(map.path)}
                    disabled={!selected.includes(map.path) && selected.length >= 100}
                    onChange={(event) =>
                      setSelected((items) =>
                        event.target.checked
                          ? [...items, map.path]
                          : items.filter((path) => path !== map.path),
                      )
                    }
                  />
                  <Map size={17} aria-hidden="true" />
                  <span className="backup-map-name">{map.name}</span>
                  <span className="backup-map-type">地图 YAML</span>
                </label>
              ))}
            </div>
            <div className="backup-map-actions">
              <button
                className="primary-button"
                disabled={!selected.length || !!pending}
                onClick={() =>
                  void run(async () => {
                    const routes = storedRoutes()
                    if (
                      !localStorage.getItem(routeStorageKey) &&
                      localStorage.getItem('fanmao.navigation.routes.v1')
                    )
                      throw new Error(
                        '存在旧版未绑定路线，请先在任务中心确认地图并保存路线，再备份',
                      )
                    const result = await window.desktop.exportMapBackup(selected, routes)
                    if (result)
                      setMessage(
                        `已备份 ${result.maps.length} 张地图、${result.routeCount} 条关联路线。文件：${result.path}。${result.warnings.join('；')}`,
                      )
                  })
                }
              >
                <Download size={15} />
                导出备份 ZIP
              </button>
              <span className="backup-selection-summary">最多选择 100 张地图 · 包含关联路线</span>
            </div>
          </section>
          <section className="backup-pane backup-import-pane" aria-label="导入地图备份">
            <div className="backup-pane-heading">
              <h3>导入备份与恢复</h3>
            </div>
            <div className="backup-import-description">
              <Upload size={26} aria-hidden="true" />
              <strong>从备份恢复场地数据</strong>
              <p className="muted-text">选择 ZIP 文件，先预览地图与路线，再恢复为新副本。</p>
            </div>
            <div className="backup-map-actions">
              <button
                className="secondary-button"
                disabled={!!pending}
                onClick={() =>
                  void run(async () => {
                    const result = await window.desktop.chooseMapBackup()
                    if (result) setPreview(result)
                  })
                }
              >
                <Upload size={15} />
                选择备份并预览
              </button>
            </div>
            {preview && (
              <div className="backup-preview" aria-label="备份预览">
                <h3>备份预览</h3>
                <p className="muted-text">{preview.filename}</p>
                <p>
                  创建时间：{new Date(preview.createdAt).toLocaleString('zh-CN')} ·{' '}
                  {preview.maps.length} 张地图 · {preview.routeCount} 条路线
                </p>
                <ul>
                  {preview.maps.map((map, i) => (
                    <li key={i}>
                      {map.name} · {map.regions} 个区域 · {map.routes} 条路线
                    </li>
                  ))}
                </ul>
                {preview.warnings.map((warning, i) => (
                  <p key={i} className="inline-message warning">
                    {warning}
                  </p>
                ))}
                <p className="muted-text">
                  导入到地图目录下的新文件夹；同名地图和路线保留为副本。恢复后仍需核对地图、停车点及现场位置。
                </p>
                <div className="backup-map-actions">
                  <button
                    className="primary-button"
                    onClick={() =>
                      void run(async () => {
                        if (storedRoutes().length + preview.routeCount > 500)
                          throw new Error('恢复后路线将超过 500 条，请先清理不再使用的模板')
                        const result = await window.desktop.restoreMapBackup(preview.token)
                        setPreview(null)
                        // Refresh even if browser route persistence fails.
                        try {
                          finishRestore(result)
                        } finally {
                          await refresh()
                        }
                      })
                    }
                  >
                    确认恢复为新副本
                  </button>
                  <button className="secondary-button" onClick={() => setPreview(null)}>
                    取消恢复
                  </button>
                </div>
              </div>
            )}
            {pending && (
              <button
                className="primary-button"
                onClick={() => void run(async () => finishRestore(pending))}
              >
                重试保存路线
              </button>
            )}
            <p className="backup-restore-note">
              恢复不会覆盖现有数据，也不会启动导航。恢复后请重新定位。
            </p>
          </section>
        </div>
      </fieldset>
      {busy && <p role="status">正在处理地图与路线，请稍候…</p>}
      {message && (
        <p role="status" className="inline-message success">
          {message}
        </p>
      )}
      {error && (
        <p role="alert" className="inline-message error">
          {error}
        </p>
      )}
      <p className="muted-text backup-scope-note">
        仅包含所选地图的已保存内容；未保存编辑、任务历史、巡检照片、网络配置和凭据不在此备份中。ZIP
        内容可读取，请妥善保存。
      </p>
    </section>
  )
}
