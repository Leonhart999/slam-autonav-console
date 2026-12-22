import { isIPv4 } from 'node:net'
import { Worker } from 'node:worker_threads'
import { initialCameraState, type CameraFrame, type CameraState } from '../shared/camera'

export class CameraService {
  state: CameraState = { ...initialCameraState }
  private worker: Worker | null = null
  private timer: ReturnType<typeof setInterval> | null = null
  private pending = 0
  private startedAt = 0
  private samples: number[] = []

  constructor(
    private workerPath: string,
    private changed: (state: CameraState) => void,
    private frame: (frame: CameraFrame) => void,
    private createWorker = (path: string, ip: string) =>
      new Worker(path, { workerData: { ip, socketPath: process.env.FANMAO_CAMERA_SOCKET } }),
  ) {}

  start(ip: string): void {
    if (!isIPv4(ip) || /^(0|127|22[4-9]|23\d|24\d|25[0-5])\./.test(ip))
      throw new Error('请先发现摄像头或配置有效的摄像头 IPv4 地址')
    this.stop()
    const session = this.state.session
    this.startedAt = Date.now()
    this.state = {
      ...initialCameraState,
      session,
      ip,
      status: 'connecting',
      message: '正在连接摄像头…',
    }
    this.changed(this.state)
    const worker = this.createWorker(this.workerPath, ip)
    this.worker = worker
    worker.on('message', (message) => {
      if (this.worker !== worker) return
      if (message.type === 'error') {
        this.fail(message.message)
        return
      }
      if (message.type === 'frame') {
        this.pending = message.sequence
        this.frame({ session, sequence: message.sequence, image: message.image })
      }
    })
    worker.on('error', () => {
      if (this.worker === worker) this.fail('视频接收服务异常，请重连')
    })
    worker.on('exit', () => {
      if (this.worker === worker) this.fail('视频接收服务已退出，请重连')
    })
    this.timer = setInterval(() => {
      const now = Date.now()
      if (
        now - (this.state.lastFrameAt ?? this.startedAt) >
        (this.state.lastFrameAt ? 2000 : 5000)
      ) {
        this.fail(
          this.state.lastFrameAt ? '画面已中断，请重连' : '未收到有效画面，请检查摄像头并重连',
        )
      } else {
        this.samples = this.samples.filter((at) => now - at < 1000)
        this.state = { ...this.state, fps: this.samples.length }
        this.changed(this.state)
      }
    }, 250)
  }

  acknowledge(session: number, sequence: number, valid: boolean): void {
    if (
      !this.worker ||
      session !== this.state.session ||
      !this.pending ||
      sequence !== this.pending
    )
      return
    this.pending = 0
    if (!valid) {
      this.fail('视频图像解码失败，请重连')
      return
    }
    const now = Date.now()
    this.samples.push(now)
    this.samples = this.samples.filter((at) => now - at < 1000)
    this.state = {
      ...this.state,
      status: 'live',
      message: '',
      lastFrameAt: now,
      fps: this.samples.length,
    }
    this.changed(this.state)
    this.worker.postMessage('next')
  }

  private release(): void {
    const worker = this.worker
    this.worker = null
    if (worker) void worker.terminate()
    if (this.timer) clearInterval(this.timer)
    this.timer = null
    this.pending = 0
    this.samples = []
  }

  private fail(message: string): void {
    this.release()
    this.state = {
      ...this.state,
      status: this.state.lastFrameAt ? 'interrupted' : 'error',
      message,
      fps: 0,
    }
    this.changed(this.state)
  }

  stop(): void {
    this.release()
    this.state = { ...initialCameraState, session: this.state.session + 1 }
    this.changed(this.state)
  }
}
