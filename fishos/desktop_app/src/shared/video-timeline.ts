import type { ReplayVideo } from './bag-video'
// Locate an encoded frame by its receipt time, never interpolate across a gap.
export function videoFrameAt(video: ReplayVideo, epochMs: number) {
  for (const segment of video.segments) {
    if (epochMs < segment.times[0] || epochMs > segment.times.at(-1)! + 500) continue
    let low = 0,
      high = segment.times.length - 1
    while (low < high) {
      const mid = Math.ceil((low + high) / 2)
      if (segment.times[mid] <= epochMs) low = mid
      else high = mid - 1
    }
    if (epochMs - segment.times[low] > 500) return null
    return { url: segment.url, seconds: low / video.fps, frame: low }
  }
  return null
}
