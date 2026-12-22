export interface Detection {
  id: number
  label: string
  score: number
  box: [number, number, number, number]
}
export interface VisionFrame {
  sequence: number
  image: string
  width: number
  height: number
  receivedAt: number
  latency: number
  detections: Detection[]
  device: string
  model?: string
}
export interface VisionState {
  status: 'idle' | 'starting' | 'live' | 'error' | 'installing'
  message: string
  device: string
  model?: string
  fps: number
  frame: VisionFrame | null
}
export const initialVisionState: VisionState = {
  status: 'idle',
  message: '',
  device: '',
  fps: 0,
  frame: null,
}
