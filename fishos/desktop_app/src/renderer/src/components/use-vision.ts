import { useEffect, useState } from 'react'
import { initialVisionState } from '../../../shared/vision'
export function useVision() {
  const [state, setState] = useState(initialVisionState)
  useEffect(() => {
    if (!window.desktop.onVisionState) return
    let alive = true,
      updates = 0
    const off = window.desktop.onVisionState((s) => {
      updates++
      setState(s)
    })
    void window.desktop
      .getVisionState()
      .then((s) => {
        if (alive && !updates) setState(s)
      })
      .catch(() => {})
    return () => {
      alive = false
      off()
    }
  }, [])
  return state
}
