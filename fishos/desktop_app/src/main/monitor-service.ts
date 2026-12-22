import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process'
import { createInterface } from 'node:readline'
import { join } from 'node:path'
import type { MonitorKind, MonitorSnapshot } from '../shared/monitor'

export class MonitorService {
  snapshot: MonitorSnapshot | null = null
  private child: ChildProcessWithoutNullStreams | null = null
  private sequence = 0
  private pending: {
    id: number
    resolve: (value: MonitorSnapshot) => void
    reject: (error: Error) => void
    timer: NodeJS.Timeout
  } | null = null
  private diagnostic = ''

  constructor(private root: string) {}

  private start(): void {
    if (this.child) return
    this.diagnostic = ''
    const child = spawn('bash', [join(this.root, 'tools/run-monitor.sh')], {
      cwd: this.root,
      env: { ...process.env, PYTHONUNBUFFERED: '1', RCUTILS_LOGGING_USE_STDOUT: '0' },
      stdio: ['pipe', 'pipe', 'pipe'],
    })
    this.child = child
    const reader = createInterface({ input: child.stdout })
    const errors = createInterface({ input: child.stderr })
    errors.on('line', (line) => {
      this.diagnostic = (this.diagnostic + '\n' + line).slice(-1500)
    })
    reader.on('line', (line) => {
      if (this.child !== child || line.length > 2_000_000) return
      try {
        const message = JSON.parse(line)
        if (!this.pending || message.id !== this.pending.id) return
        const pending = this.pending
        this.pending = null
        clearTimeout(pending.timer)
        if (message.error) pending.reject(new Error(message.error))
        else {
          this.snapshot = message.result as MonitorSnapshot
          pending.resolve(this.snapshot)
        }
      } catch {
        this.diagnostic = '监视进程返回了无效数据'
      }
    })
    const failed = (message: string) => {
      if (this.child !== child) return
      this.child = null
      reader.close()
      errors.close()
      this.rejectPending(message)
      child.kill('SIGTERM')
    }
    child.stdin.on('error', () => failed('监视通信已中断'))
    child.on('error', (error) => failed(`无法启动运行监视：${error.message}`))
    child.on('exit', () => failed(`运行监视已退出，请检查运行环境。${this.diagnostic}`))
  }

  read(
    selection: { kind: MonitorKind; name: string } | null,
    refresh: boolean,
  ): Promise<MonitorSnapshot> {
    if (
      selection !== null &&
      (!selection ||
        !['node', 'topic', 'service', 'action'].includes(selection.kind) ||
        typeof selection.name !== 'string' ||
        !selection.name.startsWith('/') ||
        selection.name.length > 256)
    )
      return Promise.reject(new Error('无效资源标识'))
    if (this.pending) return Promise.reject(new Error('正在读取监视数据，请稍候'))
    this.start()
    const id = ++this.sequence
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.stop('运行监视响应超时，请刷新重试')
      }, 10000)
      this.pending = { id, resolve, reject, timer }
      this.child!.stdin.write(JSON.stringify({ id, method: 'snapshot', selection, refresh }) + '\n')
    })
  }

  private rejectPending(message: string): void {
    if (!this.pending) return
    clearTimeout(this.pending.timer)
    this.pending.reject(new Error(message))
    this.pending = null
  }

  stop(reason = '已退出运行监视'): void {
    const child = this.child
    this.child = null
    this.rejectPending(reason)
    this.snapshot = null
    if (!child) return
    child.kill('SIGTERM')
    const timer = setTimeout(() => {
      if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL')
    }, 1500)
    timer.unref()
    child.once('exit', () => clearTimeout(timer))
  }
}
