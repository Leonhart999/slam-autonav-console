import { useEffect, useRef, useState } from 'react'
import { Camera, Maximize } from 'lucide-react'
import type { ReplayVideo } from '../../../shared/bag-video'
import { videoFrameAt } from '../../../shared/video-timeline'

export default function BagVideo({
  video,
  epochMs,
  selected: recordSelected = true,
  loading = false,
  loadError = false,
}: {
  video?: ReplayVideo
  epochMs: number
  selected?: boolean
  loading?: boolean
  loadError?: boolean
}) {
  const element = useRef<HTMLVideoElement>(null)
  const container = useRef<HTMLDivElement>(null)
  const [failedSource, setFailedSource] = useState<string | undefined>()
  const selected = video ? videoFrameAt(video, epochMs) : null
  const url = selected?.url
  const error =
    failedSource && failedSource === url ? '视频解码失败或片段已损坏；地图回放仍可使用' : ''
  const seconds = selected?.seconds ?? 0
  useEffect(() => {
    const target = element.current
    if (!target || !url) return
    const sync = () => {
      if (!Number.isFinite(target.duration)) return
      // The shared bag time is authoritative; decoding cannot drive the clock.
      target.pause()
      if (Math.abs(target.currentTime - seconds) > 0.025) target.currentTime = seconds
    }
    sync()
    target.addEventListener('loadedmetadata', sync)
    return () => target.removeEventListener('loadedmetadata', sync)
  }, [url, seconds])
  return (
    <section className="bag-video">
      <h2>
        <Camera size={15} /> 历史视频 · 前视摄像头 <span>同步回放</span>
      </h2>
      <div className="bag-video-surface" ref={container}>
        {selected && (
          <video
            key={url}
            ref={element}
            src={url}
            crossOrigin="anonymous"
            muted
            preload="auto"
            onLoadedMetadata={() => setFailedSource(undefined)}
            onError={() => setFailedSource(url)}
          />
        )}
        {(!selected || error) && (
          <div className="bag-video-empty" role="status">
            <Camera size={26} />
            <strong>
              {!recordSelected
                ? '选择录制后查看视频'
                : loading
                  ? '正在读取视频信息…'
                  : loadError
                    ? '录制读取失败'
                    : error || (video?.segments.length ? '此时段无视频画面' : '该记录未录制视频')}
            </strong>
            <small>
              {!recordSelected
                ? '视频与地图使用同一回放时间'
                : loadError
                  ? '请重新选择记录或刷新'
                  : video?.message || '历史数据 · 不显示最后一帧作为当前画面'}
            </small>
          </div>
        )}
        {selected && !error && (
          <button
            className="bag-video-fullscreen"
            aria-label="视频全屏"
            onClick={() => void container.current?.requestFullscreen().catch(() => {})}
          >
            <Maximize size={16} />
          </button>
        )}
      </div>
      <small>
        {recordSelected && video
          ? `历史画面 · ${video.fps ?? 12} FPS · 接收时间同步`
          : '历史画面 · 与回放时间同步'}
      </small>
    </section>
  )
}
