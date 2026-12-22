import { useState } from 'react'
import { ArrowDown, ArrowUp, CircleStop, RotateCcw, RotateCw } from 'lucide-react'
import type { RobotState } from '../../../shared/robot'
import { useTeleop, type Direction } from '../hooks/useTeleop'

export default function MappingTeleop({ robot }: { robot: RobotState }) {
  const teleop = useTeleop(robot)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const button = (direction: Direction, label: string, Icon: typeof ArrowUp, placement = '') => (
    <button
      aria-label={label}
      disabled={!robot.armed || !robot.canArm}
      onPointerDown={(event) => {
        if (event.button !== 0 || !event.isPrimary) return
        event.preventDefault()
        event.currentTarget.setPointerCapture(event.pointerId)
        teleop.hold(direction, 'pointer')
      }}
      onPointerUp={() => teleop.release('pointer')}
      onLostPointerCapture={() => teleop.release('pointer')}
      onPointerCancel={() => teleop.release('pointer')}
      onContextMenu={(event) => event.preventDefault()}
      className={`flex h-16 touch-none select-none flex-col items-center justify-center gap-1 rounded-lg border text-xs disabled:opacity-30 ${placement} ${teleop.active === direction ? 'border-sky-700 bg-sky-700 text-white' : 'border-slate-200 bg-white hover:bg-sky-50'}`}
    >
      <Icon size={19} />
      {label}
    </button>
  )
  return (
    <section className="mapping-teleop panel">
      <h2 className="font-semibold">建图遥控</h2>
      <p className="mt-2 text-xs leading-5 text-slate-500">
        按住移动，松开停车。沿墙缓慢探索，再回到已走过的区域帮助回环。
      </p>
      <div className="mapping-manual-actions">
        <div className="mapping-direction-pad grid grid-cols-3 gap-2">
          {button('forward', '前进', ArrowUp, 'col-start-2')}
          {button('left', '左转', RotateCcw, 'col-start-1')}
          <button
            onClick={teleop.stop}
            aria-label="停止建图遥控"
            className="flex flex-col items-center justify-center rounded-lg bg-red-50 text-xs text-red-700"
          >
            <CircleStop size={21} />
            停止
          </button>
          {button('right', '右转', RotateCw)}
          {button('backward', '后退', ArrowDown, 'col-start-2')}
        </div>
        <button
          className="primary-button w-full justify-center"
          disabled={!robot.canArm || robot.armed || busy || robot.mapping.status !== 'running'}
          onClick={() => {
            setBusy(true)
            setError('')
            void teleop
              .arm()
              .catch((e: Error) => setError(e.message))
              .finally(() => setBusy(false))
          }}
        >
          {robot.armed ? '遥控已启用' : '启用建图遥控'}
        </button>
      </div>
      <label className="mt-4 flex items-center gap-2 text-xs text-slate-600">
        <input
          type="checkbox"
          checked={teleop.keyboard}
          onChange={(event) => teleop.setKeyboard(event.target.checked)}
          className="accent-emerald-600"
        />
        WASD / 方向键控制
      </label>
      <label className="mt-5 block text-xs text-slate-600">
        线速度 <span className="float-right">{teleop.linear.toFixed(2)} m/s</span>
        <input
          aria-label="建图线速度"
          className="mt-3 w-full accent-emerald-600"
          type="range"
          min="0.02"
          max="0.1"
          step="0.01"
          value={teleop.linear}
          disabled={teleop.active !== null}
          onChange={(event) => teleop.setLinear(Number(event.target.value))}
        />
      </label>
      <label className="mt-4 block text-xs text-slate-600">
        转向速度 <span className="float-right">{teleop.angular.toFixed(2)} rad/s</span>
        <input
          aria-label="建图角速度"
          className="mt-3 w-full accent-emerald-600"
          type="range"
          min="0.1"
          max="0.4"
          step="0.05"
          value={teleop.angular}
          disabled={teleop.active !== null}
          onChange={(event) => teleop.setAngular(Number(event.target.value))}
        />
      </label>
      {(error || robot.blockReason) && (
        <p
          role="status"
          className="mt-4 rounded-lg bg-amber-50 p-3 text-xs leading-5 text-amber-900"
        >
          {error || robot.blockReason}
        </p>
      )}
      <p className="mt-4 text-xs leading-5 text-slate-400">
        空格 / Esc 锁定停车。切换页面或窗口失焦会停止遥控，建图会继续运行。
      </p>
    </section>
  )
}
