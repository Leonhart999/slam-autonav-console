import { useEffect, useRef, useState } from 'react'
import {
  Camera,
  ChevronLeft,
  ChevronRight,
  FolderOpen,
  ImageOff,
  RefreshCw,
  X,
  ZoomIn,
} from 'lucide-react'
import type { InspectionPhoto, InspectionPhotos } from '../../../shared/inspection'

function date(at: number | null, compact = false): string {
  return at
    ? new Date(at).toLocaleString(
        'zh-CN',
        compact
          ? { hour: '2-digit', minute: '2-digit', second: '2-digit' }
          : {
              year: 'numeric',
              month: '2-digit',
              day: '2-digit',
              hour: '2-digit',
              minute: '2-digit',
              second: '2-digit',
            },
      )
    : '拍摄时间未记录'
}

function PhotoImage({ photo, lazy = false }: { photo: InspectionPhoto; lazy?: boolean }) {
  const holder = useRef<HTMLDivElement>(null)
  const [visible, setVisible] = useState(!lazy)
  const [source, setSource] = useState('')
  const [error, setError] = useState('')
  useEffect(() => {
    if (!lazy || !holder.current) return
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setVisible(true)
        observer.disconnect()
      }
    })
    observer.observe(holder.current)
    return () => observer.disconnect()
  }, [lazy])
  useEffect(() => {
    if (!visible) return
    let alive = true
    void window.desktop
      .readInspectionPhoto(photo.id)
      .then((value) => {
        if (alive) setSource(value)
      })
      .catch((e: Error) => {
        if (alive) setError(e.message)
      })
    return () => {
      alive = false
    }
  }, [photo.id, visible])
  return (
    <div ref={holder} className="inspection-photo-image">
      {source && !error ? (
        <img
          src={source}
          alt={`${photo.name}第${photo.cycle}轮站点照片`}
          onError={() => setError('照片无法解码')}
        />
      ) : (
        <div className="inspection-photo-placeholder" role={error ? 'status' : undefined}>
          {error ? <ImageOff size={24} /> : <Camera size={24} />}
          {!lazy && <span>{error || '正在加载照片…'}</span>}
        </div>
      )}
    </div>
  )
}

function UploadStatus({
  photo,
  mode,
}: {
  photo: InspectionPhoto
  mode: InspectionPhotos['uploadMode']
}) {
  const text =
    photo.uploadStatus === 'uploaded'
      ? '已上传'
      : photo.uploadStatus === 'failed'
        ? '上传失败'
        : mode === 'local_only'
          ? '上传未配置'
          : mode === 'error'
            ? '上传配置异常'
            : '等待上传'
  return (
    <span
      className={`inspection-upload ${photo.uploadStatus === 'failed' || mode === 'error' ? 'is-error' : ''}`}
      title={photo.error || undefined}
    >
      {text}
    </span>
  )
}

export default function InspectionPhotoDrawer({
  taskId,
  taskName,
  initialId,
  onClose,
}: {
  taskId: string
  taskName: string
  initialId?: string
  onClose: () => void
}) {
  const [data, setData] = useState<InspectionPhotos | null>(null)
  const [selectedId, setSelectedId] = useState(initialId ?? '')
  const [error, setError] = useState('')
  const [folderError, setFolderError] = useState('')
  const [expanded, setExpanded] = useState(false)
  const closeButton = useRef<HTMLButtonElement>(null)
  const dialog = useRef<HTMLDialogElement>(null)
  const photos = data?.photos ?? []
  const index = Math.max(
    0,
    photos.findIndex((photo) => photo.id === selectedId),
  )
  const selected = photos[index]
  const refresh = async () => {
    try {
      setData(await window.desktop.listInspectionPhotos(taskId))
      setError('')
    } catch (e) {
      setError((e as Error).message)
    }
  }
  useEffect(() => {
    let alive = true
    const load = async () => {
      try {
        const value = await window.desktop.listInspectionPhotos(taskId)
        if (alive) {
          setData(value)
          setError('')
        }
      } catch (e) {
        if (alive) setError((e as Error).message)
      }
    }
    void load()
    const timer = window.setInterval(() => void load(), 5000)
    closeButton.current?.focus()
    return () => {
      alive = false
      window.clearInterval(timer)
    }
  }, [taskId])
  useEffect(() => {
    if (expanded) dialog.current?.showModal()
    else dialog.current?.close()
  }, [expanded])
  useEffect(() => {
    const close = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && !expanded) onClose()
    }
    window.addEventListener('keydown', close)
    return () => window.removeEventListener('keydown', close)
  }, [expanded, onClose])
  const select = (id: string) => {
    setFolderError('')
    setSelectedId(id)
  }
  const move = (step: number) => {
    const next = photos[index + step]
    if (next) select(next.id)
  }
  const reveal = async () => {
    if (!selected) return
    try {
      await window.desktop.revealInspectionPhoto(selected.id)
      setFolderError('')
    } catch (e) {
      setFolderError((e as Error).message)
    }
  }
  const paging = (
    <div className="inspection-photo-paging">
      <button
        className="secondary-button icon-button"
        aria-label="上一张照片"
        disabled={!selected || index === 0}
        onClick={() => move(-1)}
      >
        <ChevronLeft size={16} />
      </button>
      <span>{photos.length ? `${index + 1} / ${photos.length}` : '0 / 0'}</span>
      <button
        className="secondary-button icon-button"
        aria-label="下一张照片"
        disabled={!selected || index >= photos.length - 1}
        onClick={() => move(1)}
      >
        <ChevronRight size={16} />
      </button>
    </div>
  )
  return (
    <aside className="panel inspection-photo-drawer" aria-label="巡检站点照片">
      <header className="inspection-photo-heading">
        <h2 title={taskName}>{taskName} · 站点照片</h2>
        <button
          ref={closeButton}
          className="secondary-button icon-button"
          aria-label="关闭照片抽屉"
          onClick={onClose}
        >
          <X size={16} />
          <span>返回结果</span>
        </button>
      </header>
      <div className="inspection-photo-body">
        {error && (
          <p role="alert" className="inline-message warning">
            {error}
            <button className="text-button" onClick={() => void refresh()}>
              <RefreshCw size={14} />
              重试
            </button>
          </p>
        )}
        {selected ? (
          <>
            <div className="inspection-photo-details">
              <strong>
                第 {selected.cycle} 轮 · {selected.name}
              </strong>
              <time>{date(selected.capturedAt)}</time>
            </div>
            <button
              className="inspection-photo-hero"
              aria-label={`放大查看${selected.name}照片`}
              onClick={() => setExpanded(true)}
            >
              <PhotoImage key={selected.id} photo={selected} />
              <span className="inspection-photo-zoom">
                <ZoomIn size={18} />
              </span>
            </button>
            <div className="inspection-photo-status">
              <span className="inspection-saved">已保存本地</span>
              <UploadStatus photo={selected} mode={data!.uploadMode} />
              <button className="primary-button" onClick={() => void reveal()}>
                <FolderOpen size={14} />
                在文件夹中显示
              </button>
            </div>
            {folderError && (
              <p role="alert" className="inline-message warning">
                {folderError}
              </p>
            )}
            {paging}
            <div className="inspection-photo-list" aria-label="站点照片列表">
              {photos.map((photo) => (
                <button
                  key={photo.id}
                  className={`inspection-photo-row ${photo.id === selected.id ? 'is-selected' : ''}`}
                  aria-pressed={photo.id === selected.id}
                  onClick={() => select(photo.id)}
                >
                  <PhotoImage photo={photo} lazy />
                  <span>
                    <strong>
                      第 {photo.cycle} 轮 · {photo.name}
                    </strong>
                    <time>{date(photo.capturedAt, true)}</time>
                  </span>
                </button>
              ))}
            </div>
          </>
        ) : (
          !error && (
            <div className="inspection-photo-empty">
              <Camera size={32} />
              <strong>{data ? '该任务暂无保存的照片' : '正在读取站点照片…'}</strong>
              <p>只有启用站点拍照且拍摄成功，才会生成照片。可返回结果核对本站动作。</p>
            </div>
          )
        )}
      </div>
      <dialog
        ref={dialog}
        className="inspection-photo-dialog"
        aria-label="放大查看站点照片"
        onCancel={() => setExpanded(false)}
        onKeyDown={(event) => {
          if (event.key === 'ArrowLeft') {
            event.preventDefault()
            move(-1)
          }
          if (event.key === 'ArrowRight') {
            event.preventDefault()
            move(1)
          }
        }}
      >
        {selected && (
          <>
            <header className="inspection-photo-heading">
              <div>
                <h2>
                  {taskName} · {selected.name}
                </h2>
                <p>
                  第 {selected.cycle} 轮 · {date(selected.capturedAt)}
                </p>
              </div>
              <button
                autoFocus
                className="secondary-button icon-button"
                aria-label="关闭照片大图"
                onClick={() => setExpanded(false)}
              >
                <X size={18} />
              </button>
            </header>
            <div className="inspection-photo-full">
              <PhotoImage key={selected.id} photo={selected} />
            </div>
            {paging}
          </>
        )}
      </dialog>
    </aside>
  )
}
