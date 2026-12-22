import { useState } from 'react'
import { Maximize, Minimize } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import CameraPreview from './CameraPreview'
import LidarPreview from './LidarPreview'

export default function ObservationPanel({
  robot,
  expanded,
  toggle,
  stop,
}: {
  robot: RobotState
  expanded: boolean
  toggle: () => void
  stop: () => void
}) {
  const [mode, setMode] = useState('split')
  return (
    <div className="observation-panel">
      <div className="observation-toolbar">
        <h2>环境观察</h2>
        <button
          className="secondary-button icon-button"
          aria-label={expanded ? '还原观察区' : '放大观察区'}
          title={expanded ? '还原观察区' : '放大观察区'}
          onClick={toggle}
        >
          {expanded ? <Minimize size={14} /> : <Maximize size={14} />}
        </button>
        <div role="group" aria-label="观察模式">
          {[
            ['video', '视频'],
            ['lidar', '雷达'],
            ['split', '分屏'],
          ].map(([value, label]) => (
            <button
              key={value}
              aria-pressed={mode === value}
              onClick={() => {
                if (mode !== value) {
                  stop()
                  setMode(value)
                }
              }}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
      <div className={`observation-views mode-${mode}`}>
        {mode !== 'lidar' && (
          <CameraPreview ip={robot.config?.cameraIp ?? ''} expanded={expanded} toggle={toggle} />
        )}
        {mode !== 'video' && <LidarPreview robot={robot} />}
      </div>
    </div>
  )
}
