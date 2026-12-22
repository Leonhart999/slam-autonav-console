import { Worker } from 'node:worker_threads'
import { isIPv4 } from 'node:net'
import { mkdir, lstat, readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { VideoManifest, VideoStatus } from '../shared/bag-video'

export async function readVideoManifest(directory: string): Promise<VideoManifest> {
  const info = await lstat(join(directory, 'video.json'))
  if (!info.isFile() || info.isSymbolicLink() || info.size > 2_000_000)
    throw new Error('视频时间信息无效或过大')
  const value: VideoManifest = JSON.parse(await readFile(join(directory, 'video.json'), 'utf8'))
  let frames = 0,
    previous = 0
  const names = new Set<string>()
  if (
    value.version !== 1 ||
    value.fps !== 12 ||
    !Array.isArray(value.segments) ||
    value.segments.length > 500
  )
    throw new Error('视频格式不受支持')
  for (const segment of value.segments) {
    if (
      !/^segment-\d{5}\.mp4$/.test(segment.file) ||
      names.has(segment.file) ||
      !Array.isArray(segment.times) ||
      !segment.times.length ||
      segment.times.length > 1440
    )
      throw new Error('视频分段信息无效')
    names.add(segment.file)
    for (const time of segment.times) {
      if (!Number.isFinite(time) || time <= previous || time <= 0) throw new Error('视频时间轴无效')
      previous = time
      if (++frames > 100000) throw new Error('视频帧数超过上限')
    }
    const file = await lstat(join(directory, segment.file))
    if (!file.isFile() || file.isSymbolicLink() || file.size < 1)
      throw new Error('视频片段缺失或不支持链接')
  }
  return value
}
export class VideoRecorder {
  private worker: Worker | null = null
  private pid: number | null = null
  private stopping: Promise<void> | null = null
  constructor(
    private path: string,
    private changed: (state: VideoStatus) => void,
  ) {}
  async start(directory: string, ip: string) {
    if (
      !isIPv4(ip) ||
      /^(0|127|22[4-9]|23\d|24\d|25[0-5])\./.test(ip) ||
      !process.env.FANMAO_CAMERA_SOCKET
    ) {
      this.changed({
        status: 'error',
        frames: 0,
        size: 0,
        message: '摄像头尚未就绪，未录制视频；导航与 bag 继续执行',
      })
      return
    }
    await mkdir(directory, { recursive: true })
    const worker = new Worker(this.path, {
      workerData: {
        directory,
        ip,
        socketPath: process.env.FANMAO_CAMERA_SOCKET,
        ffmpeg: process.env.FANMAO_FFMPEG,
      },
    })
    this.worker = worker
    worker.on('message', (message) => {
      if (message.type === 'state') this.changed(message.value)
      if (message.type === 'encoder') this.pid = message.pid ?? null
    })
    worker.on('error', () => {
      this.changed({
        status: 'error',
        frames: 0,
        size: 0,
        message: '视频录制服务异常；导航与 bag 继续执行',
      })
      this.killEncoder()
    })
    worker.on('exit', () => {
      this.killEncoder()
      if (this.worker === worker) this.worker = null
    })
  }
  private killEncoder() {
    if (this.pid) {
      try {
        process.kill(this.pid, 'SIGKILL')
      } catch {
        /* exited */
      }
      this.pid = null
    }
  }
  async stop() {
    if (this.stopping) return this.stopping
    const worker = this.worker
    if (!worker) return
    this.stopping = new Promise<void>((resolve) => {
      const timer = setTimeout(() => {
        this.killEncoder()
        void worker.terminate()
      }, 10000)
      worker.once('exit', () => {
        clearTimeout(timer)
        resolve()
      })
      worker.postMessage('stop')
    }).finally(() => {
      this.stopping = null
    })
    return this.stopping
  }
}
