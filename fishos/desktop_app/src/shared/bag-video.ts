export interface VideoSegment {
  file: string
  // Unix millisecond receipt times, one entry per encoded frame.
  times: number[]
}
export interface VideoManifest {
  version: 1
  fps: number
  segments: VideoSegment[]
}
export interface VideoStatus {
  status: 'connecting' | 'recording' | 'interrupted' | 'complete' | 'error'
  frames: number
  size: number
  message: string
}
export interface ReplayVideo {
  fps: number
  segments: (VideoSegment & { url: string })[]
  message: string
}
