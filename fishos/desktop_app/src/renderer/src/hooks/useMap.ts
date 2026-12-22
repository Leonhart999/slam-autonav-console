import { useEffect, useState } from 'react'
import type { MapFrame } from '../../../shared/mapping'

export function useMap() {
  const [map, setMap] = useState<MapFrame | null>(null)
  useEffect(() => {
    let active = true
    let received = false
    const unsubscribe = window.desktop.onMap((next) => {
      received = true
      setMap(next)
    })
    void window.desktop.getMap().then((next) => {
      if (active && !received) setMap(next)
    })
    return () => {
      active = false
      unsubscribe()
    }
  }, [])
  return map
}
