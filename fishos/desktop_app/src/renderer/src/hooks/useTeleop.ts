import { useCallback, useEffect, useRef, useState } from 'react'
import type { RobotState } from '../../../shared/robot'

export type Direction = 'forward' | 'backward' | 'left' | 'right'
const keys: Record<string, Direction> = {
  KeyW: 'forward',
  ArrowUp: 'forward',
  KeyS: 'backward',
  ArrowDown: 'backward',
  KeyA: 'left',
  ArrowLeft: 'left',
  KeyD: 'right',
  ArrowRight: 'right',
}

export function useTeleop(robot: RobotState) {
  const [active, setActive] = useState<Direction | null>(null)
  const [keyboard, setKeyboard] = useState(false)
  const [linear, setLinear] = useState(0.05)
  const [angular, setAngular] = useState(0.3)
  const lease = useRef<string | null>(null)
  const generation = useRef(0)
  const sequence = useRef(0)
  const timer = useRef<ReturnType<typeof setInterval> | null>(null)
  const held = useRef<{ direction: Direction; source: string } | null>(null)
  const current = useRef({ robot, linear, angular })
  useEffect(() => {
    current.current = { robot, linear, angular }
  }, [robot, linear, angular])

  const send = useCallback(() => {
    if (!lease.current) return
    const direction = held.current?.direction
    const speed = current.current
    window.desktop.drive({
      session: lease.current,
      sequence: ++sequence.current,
      linear: direction === 'forward' ? speed.linear : direction === 'backward' ? -speed.linear : 0,
      angular: direction === 'left' ? speed.angular : direction === 'right' ? -speed.angular : 0,
      sentAt: Date.now(),
    })
  }, [])

  const stop = useCallback(() => {
    generation.current++
    lease.current = null
    held.current = null
    if (timer.current) clearInterval(timer.current)
    timer.current = null
    setActive(null)
    void window.desktop.stopRobot().catch(() => {
      /* Backend watchdog also revokes the lease. */
    })
  }, [])

  const release = useCallback(
    (source?: string) => {
      if (source && held.current?.source !== source) return
      held.current = null
      setActive(null)
      send()
    },
    [send],
  )

  const hold = useCallback(
    (direction: Direction, source: string) => {
      if (
        !lease.current ||
        held.current ||
        !current.current.robot.armed ||
        !current.current.robot.canArm
      )
        return
      held.current = { direction, source }
      setActive(direction)
      send()
    },
    [send],
  )

  const arm = async () => {
    stop()
    const attempt = generation.current
    const session = await window.desktop.armTeleop()
    if (attempt !== generation.current || !document.hasFocus()) {
      stop()
      throw new Error('窗口状态已改变，请重新启用遥控')
    }
    lease.current = session
    sequence.current = 0
    const started = Date.now()
    send()
    timer.current = setInterval(() => {
      const state = current.current.robot
      if (
        !document.hasFocus() ||
        document.hidden ||
        state.bridge !== 'ready' ||
        !state.canArm ||
        (!state.armed && Date.now() - started > 500)
      )
        stop()
      else send()
    }, 100)
  }

  useEffect(() => {
    const blur = () => stop()
    const visibility = () => {
      if (document.hidden) stop()
    }
    const pointerup = () => release('pointer')
    window.addEventListener('blur', blur)
    window.addEventListener('pointerup', pointerup)
    window.addEventListener('pointercancel', pointerup)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      window.removeEventListener('blur', blur)
      window.removeEventListener('pointerup', pointerup)
      window.removeEventListener('pointercancel', pointerup)
      document.removeEventListener('visibilitychange', visibility)
      stop()
    }
  }, [release, stop])

  useEffect(() => {
    const keydown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement
      if (event.code === 'Escape' || (event.code === 'Space' && target.tagName !== 'INPUT')) {
        event.preventDefault()
        stop()
        return
      }
      if (
        !keyboard ||
        event.repeat ||
        event.isComposing ||
        event.ctrlKey ||
        event.altKey ||
        event.metaKey ||
        target.closest('input, textarea, select, [contenteditable="true"]')
      )
        return
      const direction = keys[event.code]
      if (direction) {
        event.preventDefault()
        hold(direction, event.code)
      }
    }
    const keyup = (event: KeyboardEvent) => {
      if (keys[event.code]) release(event.code)
    }
    window.addEventListener('keydown', keydown)
    window.addEventListener('keyup', keyup)
    return () => {
      window.removeEventListener('keydown', keydown)
      window.removeEventListener('keyup', keyup)
    }
  }, [keyboard, hold, release, stop])

  return {
    active: robot.armed ? active : null,
    keyboard,
    setKeyboard: (value: boolean) => {
      release()
      setKeyboard(value)
    },
    linear,
    angular,
    setLinear,
    setAngular,
    arm,
    stop,
    hold,
    release,
  }
}
