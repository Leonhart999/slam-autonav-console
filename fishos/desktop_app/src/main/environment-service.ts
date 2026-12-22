import { execFile, spawn } from 'node:child_process'
import { mkdtemp, readFile, open, writeFile, mkdir } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import type { EnvironmentJob, EnvironmentReport } from '../shared/environment'

export class EnvironmentService {
  private job: EnvironmentJob = { status: 'idle', message: '尚未安装', log: '' }
  private directory = ''
  private starting = false
  constructor(
    private root: string,
    private profile?: string,
    private launch: typeof spawn = spawn,
  ) {}
  private initialization?: Promise<void>
  private startedAt = Date.now()

  check(): Promise<EnvironmentReport> {
    return new Promise((resolve, reject) => {
      execFile(
        '/usr/bin/python3',
        [join(this.root, 'tools/check-desktop-environment.py')],
        { timeout: 35000, maxBuffer: 128 * 1024 },
        (error, stdout) => {
          if (error) return reject(new Error(`环境检查失败：${error.message}`))
          try {
            resolve(JSON.parse(stdout))
          } catch {
            reject(new Error('环境检查返回格式错误'))
          }
        },
      )
    })
  }

  private async restore(): Promise<void> {
    if (!this.profile) return
    try {
      const directory = (await readFile(join(this.profile, 'environment-job'), 'utf8')).trim()
      if (
        directory.startsWith(join(tmpdir(), 'fanmao-environment-')) &&
        !directory.includes('..')
      ) {
        this.directory = directory
        this.job = {
          status: 'running',
          message: '正在读取上次安装结果',
          log: '',
          logPath: join(directory, 'install.log'),
        }
      }
    } catch {
      /* No earlier installation. */
    }
  }

  async state(): Promise<EnvironmentJob> {
    await (this.initialization ??= this.restore())
    if (this.directory) {
      try {
        const progress = JSON.parse(await readFile(join(this.directory, 'progress.json'), 'utf8'))
        const labels: Record<string, string> = {
          ros: 'ROS 2 Humble',
          system: '系统工具',
          nav: 'Nav2 导航',
          agent: '底盘 Agent',
          lidar: '雷达与建图',
          interfaces: '自定义接口',
          verify: '完整环境验证',
        }
        if (
          labels[progress.action] &&
          Number.isInteger(progress.step) &&
          Number.isInteger(progress.total) &&
          progress.step > 0 &&
          progress.total <= 7 &&
          progress.step <= progress.total
        ) {
          this.job.progress = {
            step: progress.step,
            total: progress.total,
            label: labels[progress.action],
          }
        }
      } catch {
        /* Older installers do not provide step progress. */
      }
      try {
        const file = await open(join(this.directory, 'install.log'), 'r')
        try {
          const size = (await file.stat()).size
          const buffer = Buffer.alloc(Math.min(size, 24000))
          await file.read(buffer, 0, buffer.length, Math.max(0, size - buffer.length))
          this.job.log = buffer.toString('utf8')
        } finally {
          await file.close()
        }
      } catch {
        /* Terminal may not have started writing yet. */
      }
      if (this.job.status === 'running') {
        try {
          const code = (await readFile(join(this.directory, 'result'), 'utf8')).trim()
          this.job.status = code === '0' ? 'success' : 'error'
          this.job.message =
            code === '0'
              ? '安装完成，请重新检查并重启客户端'
              : `安装未完成（退出码 ${code}），请查看日志后重试`
        } catch {
          try {
            const pid = Number((await readFile(join(this.directory, 'started'), 'utf8')).trim())
            if (!Number.isSafeInteger(pid) || pid < 2) throw new Error('Invalid PID')
            process.kill(pid, 0)
          } catch (error) {
            if (
              (error as NodeJS.ErrnoException).code !== 'ENOENT' ||
              Date.now() - this.startedAt > 15000
            ) {
              this.job.status = 'error'
              this.job.message = '安装进程已退出，未收到完成结果，请查看日志后重新检查'
            }
          }
        }
      }
    }
    return { ...this.job }
  }

  get busy(): boolean {
    return this.starting || this.job.status === 'running'
  }

  async install(assertIdle: () => void = () => {}): Promise<EnvironmentJob> {
    if (this.starting) throw new Error('安装正在进行，请勿重复启动')
    if (process.getuid?.() === 0) throw new Error('请以普通用户运行客户端，安装时由 sudo 单独提权')
    this.starting = true
    let created = false
    try {
      if ((await this.state()).status === 'running') throw new Error('安装正在进行，请勿重复启动')
      const report = await this.check()
      if (!report.supported) throw new Error('自动安装仅支持 Ubuntu 22.04 amd64/arm64')
      const actions = report.items
        .filter((item) => item.status === 'missing')
        .map((item) => item.action)
      if (!actions.length) throw new Error('环境检查已通过，无需安装')
      actions.sort(
        (a, b) =>
          ['ros', 'system', 'nav', 'agent', 'lidar', 'interfaces'].indexOf(a) -
          ['ros', 'system', 'nav', 'agent', 'lidar', 'interfaces'].indexOf(b),
      )
      assertIdle()
      this.directory = await mkdtemp(join(tmpdir(), 'fanmao-environment-'))
      created = true
      this.startedAt = Date.now()
      this.job = {
        status: 'running',
        message: '请在弹出的系统终端中完成 sudo 验证；可在此查看日志',
        log: '',
        logPath: join(this.directory, 'install.log'),
      }
      if (this.profile) {
        await mkdir(this.profile, { recursive: true })
        await writeFile(join(this.profile, 'environment-job'), this.directory, { mode: 0o600 })
      }
      const directory = this.directory
      const child = this.launch(
        '/usr/bin/x-terminal-emulator',
        [
          '-e',
          '/bin/bash',
          join(this.root, 'scripts/install-desktop-environment.sh'),
          this.directory,
          ...actions,
        ],
        { stdio: 'ignore' },
      )
      child.on('error', (error) => {
        if (this.directory !== directory) return
        this.job.status = 'error'
        this.job.message = `无法打开安装终端：${error.message}；若缺少终端，请手动执行 sudo apt install xterm`
      })
      child.on('exit', () => {
        // Terminal emulators can return before their child shell exits.
        setTimeout(
          () =>
            void readFile(join(directory, 'started')).catch(() => {
              if (this.directory === directory && this.job.status === 'running') {
                this.job.status = 'error'
                this.job.message = '安装终端未启动，请检查 x-terminal-emulator 配置'
              }
            }),
          5000,
        ).unref()
      })
      return { ...this.job }
    } catch (error) {
      if (created && this.job.status === 'running') {
        this.job.status = 'error'
        this.job.message = `启动安装失败：${String(error)}`
      }
      throw error
    } finally {
      this.starting = false
    }
  }
}
