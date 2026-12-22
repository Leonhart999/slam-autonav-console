export interface MapFrame {
  revision: number
  contentId: string
  width: number
  height: number
  resolution: number
  origin: { x: number; y: number; yaw: number }
  image: string
}

export interface SavedMap {
  name: string
  path: string
  savedAt: string
  contentId: string
}

export interface MappingState {
  status: 'idle' | 'starting' | 'running' | 'stopping' | 'stopped' | 'error'
  error: string
  unsaved: boolean
  saving: boolean
  hasMap: boolean
  mapFresh: boolean
  mapAgeMs: number | null
  pose: { x: number; y: number; yaw: number } | null
  mapsDirectory: string
  lastSaved: SavedMap | null
  startBlockReason: string
}

export const initialMappingState: MappingState = {
  status: 'idle',
  error: '',
  unsaved: false,
  saving: false,
  hasMap: false,
  mapFresh: false,
  mapAgeMs: null,
  pose: null,
  mapsDirectory: '',
  lastSaved: null,
  startBlockReason: '请先连接设备',
}
