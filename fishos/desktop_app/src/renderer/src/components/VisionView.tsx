import { useEffect, useRef, useState } from 'react'
import { useVision } from './use-vision'

export default function VisionView({
  state,
  threshold,
  category,
}: {
  state: ReturnType<typeof useVision>
  threshold: number
  category: string
}) {
  const screen = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ width: 0, height: 0 })
  const [now, setNow] = useState(Date.now)
  const [selected, setSelected] = useState<string | null>(null)
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) =>
      setSize({ width: entry.contentRect.width, height: entry.contentRect.height }),
    )
    if (screen.current) observer.observe(screen.current)
    const timer = setInterval(() => setNow(Date.now()), 250)
    return () => {
      observer.disconnect()
      clearInterval(timer)
    }
  }, [])
  const frame =
    state.status === 'live' && state.frame && now - state.frame.receivedAt < 2000
      ? state.frame
      : null
  const results =
    frame?.detections.filter((d) => d.score >= threshold && (!category || d.label === category)) ??
    []
  const scale = frame ? Math.min(size.width / frame.width, size.height / frame.height) : 0
  return (
    <>
      <div className="vision-screen" ref={screen}>
        {frame ? (
          <div
            className="vision-image"
            style={{ width: frame.width * scale, height: frame.height * scale }}
          >
            <img src={frame.image} alt="与识别结果对应的摄像头画面" />
            {results.map((d) => (
              <button
                key={`${frame.sequence}-${d.id}`}
                className={`vision-box ${selected === `${frame?.sequence}:${d.id}` ? 'selected' : ''}`}
                aria-label={`${d.label} ${(d.score * 100).toFixed(0)}%`}
                onClick={() => setSelected(`${frame?.sequence}:${d.id}`)}
                style={{
                  left: `${d.box[0] * 100}%`,
                  top: `${d.box[1] * 100}%`,
                  width: `${d.box[2] * 100}%`,
                  height: `${d.box[3] * 100}%`,
                }}
              >
                <span>
                  {d.label} {(d.score * 100).toFixed(0)}%
                </span>
              </button>
            ))}
          </div>
        ) : (
          <div className="vision-empty">{state.message || '等待新的识别画面'}</div>
        )}
      </div>
      <details className="vision-results" open>
        <summary>当前识别结果 · {results.length} 个</summary>
        <div className="vision-result-list">
          {results.length ? (
            results.map((d) => (
              <button
                key={`${frame?.sequence}-${d.id}`}
                className={selected === `${frame?.sequence}:${d.id}` ? 'selected' : ''}
                onClick={() => setSelected(`${frame?.sequence}:${d.id}`)}
              >
                {frame && d.box[2] > 0 && d.box[3] > 0 && (
                  <span
                    className="vision-result-thumb"
                    aria-hidden="true"
                    style={{
                      backgroundImage: `url(${frame.image})`,
                      backgroundSize: `${100 / d.box[2]}% ${100 / d.box[3]}%`,
                      backgroundPosition: `${(d.box[0] / Math.max(0.001, 1 - d.box[2])) * 100}% ${(d.box[1] / Math.max(0.001, 1 - d.box[3])) * 100}%`,
                    }}
                  />
                )}
                <strong>{d.label}</strong>
                <span>{(d.score * 100).toFixed(0)}%</span>
                <span>
                  {d.box[0] + d.box[2] / 2 < 0.33
                    ? '左侧'
                    : d.box[0] + d.box[2] / 2 > 0.67
                      ? '右侧'
                      : '中间'}
                </span>
              </button>
            ))
          ) : (
            <p>{frame ? '本帧未识别到符合筛选条件的物体' : '等待有效画面'}</p>
          )}
        </div>
      </details>
    </>
  )
}
