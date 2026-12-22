export interface CameraState {
  session: number
  status: 'idle' | 'connecting' | 'live' | 'interrupted' | 'error'
  ip: string
  message: string
  fps: number
  lastFrameAt: number | null
}

export interface CameraFrame {
  session: number
  sequence: number
  image: string
}

export const initialCameraState: CameraState = {
  session: 0,
  status: 'idle',
  ip: '',
  message: '',
  fps: 0,
  lastFrameAt: null,
}
