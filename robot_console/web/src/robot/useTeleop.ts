// 遥控组合函数：对 desktop_app/src/renderer/src/hooks/useTeleop.ts 的移植。
// 启用（arm）后每 100 ms 发送一次带会话、序号和本机时间戳的 drive 指令；
// 松开、失焦、页面隐藏或桥接异常时立即停止；服务端 RobotService/TeleopPolicy 有同样的看门狗。
import { computed, onUnmounted, ref, watch, type Ref } from 'vue'
import { fishosError, robotApi } from './api'
import type { RobotState } from './types'

export type Direction = 'forward' | 'backward' | 'left' | 'right'

const KEYS: Record<string, Direction> = {
  KeyW: 'forward', ArrowUp: 'forward',
  KeyS: 'backward', ArrowDown: 'backward',
  KeyA: 'left', ArrowLeft: 'left',
  KeyD: 'right', ArrowRight: 'right',
}

export function useTeleop(robot: Ref<RobotState>, onError?: (message: string) => void) {
  const active = ref<Direction | null>(null)
  const keyboard = ref(false)
  const linear = ref(0.05)
  const angular = ref(0.3)
  const armed = ref(false)
  let lease: string | null = null
  let generation = 0
  let sequence = 0
  let timer: ReturnType<typeof setInterval> | null = null
  let held: { direction: Direction; source: string } | null = null
  let started = 0
  let disposed = false

  const speed = () => ({ robot: robot.value, linear: linear.value, angular: angular.value })

  function send() {
    if (!lease) return
    const direction = held?.direction
    const current = speed()
    void robotApi.drive({
      session: lease,
      sequence: ++sequence,
      linear: direction === 'forward' ? current.linear : direction === 'backward' ? -current.linear : 0,
      angular: direction === 'left' ? current.angular : direction === 'right' ? -current.angular : 0,
      sentAt: Date.now(),
    }).catch(() => { /* 后端看门狗也会撤销会话 */ })
  }

  function stop() {
    generation++
    lease = null
    held = null
    armed.value = false
    if (timer) clearInterval(timer)
    timer = null
    active.value = null
    void robotApi.stop().catch(() => { /* 后端看门狗也会撤销会话 */ })
  }

  function release(source?: string) {
    if (source && held?.source !== source) return
    held = null
    active.value = null
    send()
  }

  function hold(direction: Direction, source: string) {
    if (!lease || held || !robot.value.armed || !robot.value.canArm) return
    held = { direction, source }
    active.value = direction
    send()
  }

  async function arm() {
    stop()
    const attempt = generation
    try {
      const session = (await robotApi.arm()).session
      if (attempt !== generation || !document.hasFocus() || disposed) {
        stop()
        throw new Error('窗口状态已改变，请重新启用遥控')
      }
      lease = session
      sequence = 0
      started = Date.now()
      send()
      timer = setInterval(() => {
        const state = speed().robot
        if (!document.hasFocus() || document.hidden || state.bridge !== 'ready' || !state.canArm ||
            (!state.armed && Date.now() - started > 500)) stop()
        else send()
      }, 100)
    } catch (e) {
      const text = fishosError(e) ?? (e instanceof Error ? e.message : String(e))
      onError?.(text)
      throw e
    }
  }

  function setKeyboard(value: boolean) {
    release()
    keyboard.value = value
  }

  function onBlur() { stop() }
  function onVisibility() { if (document.hidden) stop() }
  function onPointerUp() { release('pointer') }
  function onKeyDown(event: KeyboardEvent) {
    const target = event.target as HTMLElement | null
    if (event.code === 'Escape' || (event.code === 'Space' && target?.tagName !== 'INPUT')) {
      event.preventDefault()
      stop()
      return
    }
    if (!keyboard.value || event.repeat || event.isComposing || event.ctrlKey || event.altKey ||
        event.metaKey || target?.closest('input, textarea, select, [contenteditable="true"]')) return
    const direction = KEYS[event.code]
    if (direction) {
      event.preventDefault()
      hold(direction, event.code)
    }
  }
  function onKeyUp(event: KeyboardEvent) {
    if (KEYS[event.code]) release(event.code)
  }

  window.addEventListener('blur', onBlur)
  window.addEventListener('pointerup', onPointerUp)
  window.addEventListener('pointercancel', onPointerUp)
  document.addEventListener('visibilitychange', onVisibility)
  window.addEventListener('keydown', onKeyDown)
  window.addEventListener('keyup', onKeyUp)

  // 桥接断开或遥控被撤销后清理本地会话状态
  watch(() => robot.value.armed, (value) => {
    if (!value && lease && Date.now() - started > 500) {
      lease = null
      held = null
      active.value = null
      if (timer) clearInterval(timer)
      timer = null
    }
  })

  onUnmounted(() => {
    disposed = true
    window.removeEventListener('blur', onBlur)
    window.removeEventListener('pointerup', onPointerUp)
    window.removeEventListener('pointercancel', onPointerUp)
    document.removeEventListener('visibilitychange', onVisibility)
    window.removeEventListener('keydown', onKeyDown)
    window.removeEventListener('keyup', onKeyUp)
    stop()
  })

  return {
    active: computed(() => (robot.value.armed ? active.value : null)),
    keyboard, setKeyboard, linear, angular,
    arm, stop, hold, release,
  }
}
