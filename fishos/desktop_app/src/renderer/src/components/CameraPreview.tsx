import VisionView from './VisionView'
import { useVision } from './use-vision'
import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import {
  Camera,
  Maximize,
  Minimize,
  Play,
  RefreshCw,
  Square,
  VideoOff,
  ScanEye,
  Settings2,
  Eye,
  X,
} from 'lucide-react'
import { initialCameraState, type CameraFrame } from '../../../shared/camera'

export default function CameraPreview({
  ip,
  expanded = false,
  toggle,
  autoStartKey = '',
}: {
  ip: string
  expanded?: boolean
  toggle?: () => void
  autoStartKey?: string
}) {
  const vision = useVision()
  const [visionMode, setVisionMode] = useState(true)
  const [visionSettings, setVisionSettings] = useState(false)
  const [threshold, setThreshold] = useState(0.4)
  const [category, setCategory] = useState('')
  const [device, setDevice] = useState<'auto' | 'cpu' | 'gpu'>('auto')
  const [autoVision, setAutoVision] = useState(
    () => localStorage.getItem('fanmao.vision.auto') === 'true',
  )
  const visionAutoKey = useRef('')
  const settingsPanel = useRef<HTMLDivElement>(null)
  const settingsButton = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    if (!visionSettings) return
    settingsPanel.current?.querySelector<HTMLButtonElement>('button')?.focus()
    const dismiss = (event: PointerEvent) => {
      if (
        !settingsPanel.current?.contains(event.target as Node) &&
        !settingsButton.current?.contains(event.target as Node)
      )
        setVisionSettings(false)
    }
    const escape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setVisionSettings(false)
        settingsButton.current?.focus()
      }
    }
    document.addEventListener('pointerdown', dismiss)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', dismiss)
      document.removeEventListener('keydown', escape)
    }
  }, [visionSettings])
  const [state, setState] = useState(initialCameraState)
  const [frame, setFrame] = useState<CameraFrame | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [now, setNow] = useState(() => Date.now())
  const handledAutoStart = useRef('')
  useEffect(() => {
    let alive = true
    let updates = 0
    const offState = window.desktop.onCameraState((next) => {
      updates++
      setState(next)
    })
    const offFrame = window.desktop.onCameraFrame(setFrame)
    void window.desktop
      .getCameraState()
      .then((next) => {
        if (alive && updates === 0) setState(next)
      })
      .catch(() => {
        if (alive) setError('无法读取摄像头状态')
      })
    const timer = setInterval(() => setNow(Date.now()), 250)
    return () => {
      alive = false
      offState()
      offFrame()
      clearInterval(timer)
      void window.desktop.stopCamera().catch(() => {})
    }
  }, [])
  useEffect(() => {
    if (!autoStartKey || !ip || handledAutoStart.current === autoStartKey) return
    let cancelled = false
    // Defer until mount has settled, including StrictMode's cleanup/re-mount.
    const timer = setTimeout(() => {
      handledAutoStart.current = autoStartKey
      if (state.status === 'live' || state.status === 'connecting') return
      setError('')
      void window.desktop.startCamera().catch((e: unknown) => {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e))
      })
    }, 0)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [autoStartKey, ip, state.status])
  useEffect(() => {
    if (!autoStartKey || !autoVision || !ip || visionAutoKey.current === autoStartKey) return
    const timer = setTimeout(() => {
      visionAutoKey.current = autoStartKey
      void window.desktop
        .startVision(device, autoStartKey)
        .catch((e: unknown) => setError(String(e)))
    }, 0)
    return () => clearTimeout(timer)
  }, [autoStartKey, autoVision, ip, device])
  const run = async (action: () => Promise<void>) => {
    // An explicit stop/reconnect takes precedence over this task's auto-start.
    if (autoStartKey) handledAutoStart.current = autoStartKey
    setBusy(true)
    setError('')
    try {
      await action()
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }
  const active = state.status === 'connecting' || state.status === 'live'
  const current = frame?.session === state.session && state.status !== 'idle' ? frame : null
  const stale =
    state.status === 'interrupted' ||
    (state.status === 'live' && !!state.lastFrameAt && now - state.lastFrameAt > 2000)
  const labels = {
    idle: '预览未开启',
    connecting: '正在连接',
    live: stale ? '画面已中断' : '实时画面',
    interrupted: '画面已中断',
    error: '连接失败',
  }
  const visionActive = vision.status === 'live' || vision.status === 'starting'
  const visionMetrics =
    vision.status === 'live'
      ? `${vision.model ? `${vision.model} · ` : ''}${vision.device} · ${vision.fps} FPS · ${vision.frame ? `${vision.frame.latency.toFixed(0)} ms` : '等待识别帧'}`
      : vision.status === 'starting'
        ? '模型加载中'
        : ''
  return (
    <section className="panel camera-panel" aria-label="摄像头预览">
      <div className="camera-toolbar">
        <h2>
          <Camera size={17} /> 前视摄像头
        </h2>
        <div className="camera-header-actions">
          <span
            className={`camera-badge ${visionActive || (state.status === 'live' && !stale) ? 'is-live' : ''}`}
            title={
              visionActive ? `${labels[state.status]}；${visionMetrics}` : labels[state.status]
            }
            tabIndex={visionActive ? 0 : undefined}
            aria-label={
              visionActive
                ? `识别${vision.status === 'starting' ? '加载中' : '运行中'}，${visionMetrics}`
                : undefined
            }
          >
            {visionActive
              ? vision.status === 'starting'
                ? '加载中'
                : '识别中'
              : labels[state.status]}
          </span>
          <button
            className="secondary-button icon-button vision-toggle"
            disabled={busy || !ip || vision.status === 'installing'}
            aria-label={visionActive ? '关闭识别' : '开启物体识别'}
            title={visionActive ? '关闭识别' : '开启物体识别'}
            aria-pressed={visionActive}
            onClick={() =>
              void run(
                visionActive ? window.desktop.stopVision : () => window.desktop.startVision(device),
              )
            }
          >
            <ScanEye size={16} />
          </button>
          {visionActive && (
            <button
              className="secondary-button icon-button"
              aria-label={visionMode ? '查看原视频' : '查看识别画面'}
              title={visionMode ? '查看原视频' : '查看识别画面'}
              aria-pressed={!visionMode}
              onClick={() => setVisionMode(!visionMode)}
            >
              <Eye size={16} />
            </button>
          )}
          <button
            ref={settingsButton}
            className="secondary-button icon-button"
            aria-label="识别设置"
            title="识别设置"
            aria-expanded={visionSettings}
            onClick={() => setVisionSettings(!visionSettings)}
          >
            <Settings2 size={16} />
          </button>
          {toggle && (
            <button
              className="secondary-button icon-button"
              onClick={toggle}
              aria-label={expanded ? '还原操作区' : '放大画面'}
              title={expanded ? '还原操作区' : '放大画面'}
            >
              {expanded ? <Minimize size={16} /> : <Maximize size={16} />}
            </button>
          )}
        </div>
      </div>
      {visionSettings &&
        createPortal(
          <div
            className="vision-settings spatial-vision-settings"
            ref={settingsPanel}
            role="dialog"
            aria-label="物体识别设置"
          >
            <div className="vision-settings-heading">
              <strong>识别设置</strong>
              <button
                className="secondary-button icon-button"
                aria-label="关闭识别设置"
                title="关闭识别设置"
                onClick={() => {
                  setVisionSettings(false)
                  settingsButton.current?.focus()
                }}
              >
                <X size={14} />
              </button>
            </div>
            <label>
              置信度{' '}
              <input
                aria-label="识别置信度"
                type="range"
                min="0.15"
                max="0.9"
                step="0.05"
                value={threshold}
                onChange={(e) => setThreshold(Number(e.target.value))}
              />
              {(threshold * 100).toFixed(0)}%
            </label>
            <label>
              类别{' '}
              <select
                aria-label="识别类别"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                {['', '人', '椅子', '餐桌', '沙发', '瓶子', '猫', '狗'].map((c) => (
                  <option key={c} value={c}>
                    {c || '全部类别'}
                  </option>
                ))}
              </select>
            </label>
            <label>
              设备{' '}
              <select
                aria-label="识别设备"
                disabled={vision.status === 'live' || vision.status === 'starting'}
                value={device}
                onChange={(e) => setDevice(e.target.value as typeof device)}
              >
                <option value="auto">自动 GPU / CPU</option>
                <option value="gpu">GPU · YOLO26s</option>
                <option value="cpu">CPU · YOLO26n</option>
              </select>
            </label>
            <label>
              <input
                type="checkbox"
                checked={autoVision}
                onChange={(e) => {
                  setAutoVision(e.target.checked)
                  localStorage.setItem('fanmao.vision.auto', String(e.target.checked))
                }}
              />
              导航时自动识别
            </label>
            <span>识别用于观察，不估算距离或控制避障。</span>
          </div>,
          document.body,
        )}
      {vision.status === 'error' && (
        <p className="inline-message error" role="alert">
          {vision.message}
        </p>
      )}
      {visionMode && (vision.status === 'live' || vision.status === 'starting') ? (
        <>
          {current && (
            <img
              key={`raw-${current.session}-${current.sequence}`}
              src={current.image}
              alt=""
              hidden
              onLoad={() =>
                window.desktop.acknowledgeCameraFrame(current.session, current.sequence, true)
              }
              onError={() =>
                window.desktop.acknowledgeCameraFrame(current.session, current.sequence, false)
              }
            />
          )}
          <VisionView state={vision} threshold={threshold} category={category} />
        </>
      ) : (
        <div className="camera-screen">
          {current && (
            <img
              key={`${current.session}-${current.sequence}`}
              src={current.image}
              alt="前视摄像头实时图像"
              className={stale ? 'is-stale' : ''}
              onLoad={() =>
                window.desktop.acknowledgeCameraFrame(current.session, current.sequence, true)
              }
              onError={() =>
                window.desktop.acknowledgeCameraFrame(current.session, current.sequence, false)
              }
            />
          )}
          {(!current || stale || state.status === 'error') && (
            <div className={`camera-placeholder ${current ? 'over-frame' : ''}`} role="status">
              <VideoOff size={36} strokeWidth={1.3} />
              <strong>
                {error ||
                  (stale
                    ? '画面已中断'
                    : state.message || (!ip ? '尚未发现摄像头' : '摄像头已就绪，等待开启预览'))}
              </strong>
              <span>
                {stale
                  ? '当前显示最后一帧，请重连后再核对现场。'
                  : !ip
                    ? '连接摄像头后，点击上方「重新发现 IP」。'
                    : '视频预览独立于底盘遥控，可随时停止。'}
              </span>
            </div>
          )}
        </div>
      )}
      <div className="camera-footer">
        <div
          className="camera-metrics"
          title={`${state.ip || ip || '等待摄像头地址'}；接收 ${state.fps} FPS；${visionMetrics}`}
        >
          <span>{state.ip || ip || '等待摄像头地址'}</span>
          {visionMetrics && (
            <span
              className="vision-performance"
              title="物体识别性能：处理设备、识别帧率、单帧推理耗时"
            >
              识别 {visionMetrics}
            </span>
          )}
          <span>接收 {state.status === 'live' && !stale ? state.fps : '—'} FPS</span>
          <span>
            {state.lastFrameAt
              ? `距最近一帧 ${Math.max(0, (now - state.lastFrameAt) / 1000).toFixed(1)} s`
              : '尚未收到画面'}
          </span>
        </div>
        <div className="flex gap-2">
          {active ? (
            <button
              className="secondary-button"
              disabled={busy}
              aria-label="停止预览"
              title="停止预览"
              onClick={() => void run(window.desktop.stopCamera)}
            >
              <Square size={14} />
              <span>停止预览</span>
            </button>
          ) : (
            <button
              className="primary-button"
              disabled={busy || !ip}
              aria-label="开始预览"
              title="开始预览"
              onClick={() => void run(window.desktop.startCamera)}
            >
              <Play size={14} />
              <span>开始预览</span>
            </button>
          )}
          <button
            className="secondary-button"
            disabled={busy || !ip}
            aria-label="重连"
            title="重连"
            onClick={() => void run(window.desktop.startCamera)}
          >
            <RefreshCw size={14} />
            <span>重连</span>
          </button>
        </div>
      </div>
      {error && current && (
        <p role="alert" className="text-xs text-red-700 p-2">
          {error}
        </p>
      )}
    </section>
  )
}
