import { spawn, type ChildProcess } from 'node:child_process'
import { createInterface } from 'node:readline'
import { join } from 'node:path'
import { isIPv4 } from 'node:net'
import { initialVisionState, type VisionState } from '../shared/vision'

export class VisionService {
  state: VisionState = { ...initialVisionState }
  private child: ChildProcess | null = null
  private timer?: NodeJS.Timeout
  private samples: number[] = []
  private started = 0
  private owners = new Map<string, { ip: string; device: 'auto' | 'cpu' | 'gpu' }>()
  constructor(
    private root: string,
    private profile: string,
    private changed: (s: VisionState) => void,
  ) {}
  get sourceIp() {
    return [...this.owners.values()][0]?.ip ?? ''
  }
  private publish() {
    this.changed(this.state)
  }
  async check(): Promise<{ ready: boolean; message: string; providers?: string[] }> {
    return new Promise((resolve, reject) => {
      const child = spawn('/usr/bin/python3', [
        join(this.root, 'tools/vision-runtime.py'),
        '--profile',
        this.profile,
      ])
      let output = '',
        error = ''
      child.stdout.on('data', (b) => {
        output += b
        if (output.length > 8192) child.kill()
      })
      child.stderr.on('data', (b) => {
        error = (error + b).slice(-2000)
      })
      const timeout = setTimeout(() => child.kill(), 15000)
      child.once('error', reject)
      child.once('exit', (code) => {
        clearTimeout(timeout)
        try {
          if (code !== 0) throw Error(error || '识别环境检查失败')
          resolve(JSON.parse(output.trim().split('\n').at(-1)!))
        } catch (e) {
          reject(e)
        }
      })
    })
  }
  install(device: 'cpu' | 'gpu') {
    if (this.child || this.owners.size) throw Error('请先停止识别')
    if (!['cpu', 'gpu'].includes(device)) throw Error('安装类型无效')
    this.state = {
      ...initialVisionState,
      status: 'installing',
      message: '正在安装独立视觉环境，GPU 依赖下载可能较大…',
    }
    this.publish()
    const child = spawn(
      '/usr/bin/python3',
      [join(this.root, 'tools/vision-runtime.py'), '--profile', this.profile, '--install', device],
      { detached: true },
    )
    this.child = child
    let log = ''
    const append = (b: Buffer) => {
      if (this.child !== child) return
      log = (log + b).slice(-2500)
      this.state.message = log
      this.publish()
    }
    child.stdout.on('data', append)
    child.stderr.on('data', append)
    child.once('error', (e) => {
      if (this.child === child) this.fail(e.message)
    })
    child.once('exit', (code) => {
      if (this.child !== child) return
      this.child = null
      this.state = {
        ...initialVisionState,
        status: code === 0 ? 'idle' : 'error',
        message: code === 0 ? '视觉识别环境已安装' : `安装失败：${log}`,
      }
      this.publish()
    })
  }
  start(owner: string, ip: string, device: 'auto' | 'cpu' | 'gpu' = 'auto') {
    if (this.state.status === 'installing') throw Error('视觉环境安装中')
    if (!isIPv4(ip) || /^(0|127|22[4-9]|23\d|24\d|25[0-5])\./.test(ip))
      throw Error('请先发现摄像头地址')
    if (!['auto', 'cpu', 'gpu'].includes(device)) throw Error('识别设备无效')
    const current = [...this.owners.values()][0]
    if (current && (current.ip !== ip || current.device !== device))
      throw Error('已有识别会话，请先关闭识别再切换设备')
    this.owners.set(owner, { ip, device })
    if (this.child) return
    this.state = { ...initialVisionState, status: 'starting', message: '正在加载模型…' }
    this.publish()
    this.started = Date.now()
    this.samples = []
    const child = spawn(
      join(this.profile, 'vision-runtime/bin/python'),
      [
        join(this.root, 'tools/vision-worker.py'),
        '--socket',
        process.env.FANMAO_CAMERA_SOCKET ?? '',
        '--ip',
        ip,
        '--manifest',
        join(this.root, 'vendor/vision/manifest.json'),
        '--device',
        device,
      ],
      { detached: true },
    )
    this.child = child
    let error = ''
    child.stderr.on('data', (b) => {
      error = (error + b).slice(-1000)
    })
    createInterface({ input: child.stdout }).on('line', (line) => {
      if (this.child !== child) return
      try {
        if (line.length > 2 * 1024 * 1024) throw Error('识别结果过大')
        const data = JSON.parse(line)
        if (data.type === 'error') {
          this.fail(data.message)
          return
        }
        if (data.type === 'ready') {
          this.state.device = data.device
          this.state.model = data.model
          this.state.message = '等待摄像头画面'
          this.publish()
        }
        if (data.type === 'frame') {
          if (
            !data.image?.startsWith('data:image/jpeg;base64,') ||
            !Array.isArray(data.detections) ||
            data.detections.length > 50 ||
            !Number.isFinite(data.receivedAt) ||
            !Number.isFinite(data.width) ||
            data.width <= 0 ||
            !Number.isFinite(data.height) ||
            data.height <= 0 ||
            !Number.isFinite(data.latency) ||
            data.latency < 0 ||
            data.detections.some(
              (d: { score: number; box: number[] }) =>
                !Number.isFinite(d.score) ||
                d.score < 0 ||
                d.score > 1 ||
                !Array.isArray(d.box) ||
                d.box.length !== 4 ||
                d.box.some((n) => !Number.isFinite(n) || n < 0 || n > 1),
            )
          )
            throw Error('识别数据格式异常')
          this.samples = this.samples.filter((t) => Date.now() - t < 1000)
          this.samples.push(Date.now())
          this.state = {
            status: 'live',
            message: '',
            device: data.device,
            model: data.model,
            fps: this.samples.length,
            frame: data,
          }
          this.publish()
        }
      } catch (e) {
        this.fail(String(e))
      }
    })
    child.once('error', (e) => {
      if (this.child === child) this.fail(`请在运行诊断中安装视觉环境：${e.message}`)
    })
    child.once('exit', () => {
      if (this.child === child) this.fail(error || '识别服务已退出，请重新开启')
    })
    this.timer = setInterval(() => {
      const at = this.state.frame?.receivedAt ?? this.started
      if (Date.now() - at > (this.state.frame ? 2000 : 30000))
        this.fail('识别画面已中断，请检查摄像头后重新开启')
    }, 250)
  }
  stop(owner?: string) {
    if (owner) this.owners.delete(owner)
    else this.owners.clear()
    if (this.owners.size) return
    this.release()
    this.state = { ...initialVisionState }
    this.publish()
  }
  private release() {
    const child = this.child
    this.child = null
    if (child) {
      const signal = (name: NodeJS.Signals) => {
        try {
          if (child.pid) process.kill(-child.pid, name)
        } catch {
          child.kill(name)
        }
      }
      signal('SIGTERM')
      const timer = setTimeout(() => {
        if (child.exitCode === null) signal('SIGKILL')
      }, 5000)
      timer.unref()
      child.once('exit', () => clearTimeout(timer))
    }
    clearInterval(this.timer)
    this.timer = undefined
  }
  private fail(message: string) {
    this.owners.clear()
    this.release()
    this.state = { ...initialVisionState, status: 'error', message }
    this.publish()
  }
}
