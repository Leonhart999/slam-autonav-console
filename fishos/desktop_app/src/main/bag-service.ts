import { VideoRecorder, readVideoManifest } from './video-recorder'
import { promisify } from 'node:util'
import { spawn, execFile, type ChildProcess } from 'node:child_process'
import { createInterface } from 'node:readline'
import { randomUUID } from 'node:crypto'
import { join } from 'node:path'
import {
  mkdir,
  readFile,
  writeFile,
  rename,
  readdir,
  stat,
  lstat,
  copyFile,
  rm,
  statfs,
} from 'node:fs/promises'
import type { BagRecord, BagState, BagReplay } from '../shared/bag'
import type { NavigationGoal, NavigationState } from '../shared/navigation'
import { terminalTaskStatuses } from '../shared/navigation'
import type { MapFrame } from '../shared/mapping'
import type { Region } from '../shared/regions'

const topicsReady = /Listening for topics|Recording started|Subscribed to topic/
export class BagService {
  private child: ChildProcess | null = null
  private active: BagRecord | null = null
  private records: BagRecord[] = []
  private enabled = false
  private videoEnabled = false
  private video: VideoRecorder | null = null
  private stopping: Promise<void> | null = null
  private tail: NodeJS.Timeout | null = null
  private replayChild: ChildProcess | null = null
  private lastEvent = ''
  private lastSave = 0
  private writeQueue = Promise.resolve()
  private closed = false
  private starting = false
  private watchdog: NodeJS.Timeout | null = null
  private ready: Promise<void>
  constructor(
    private root: string,
    private directory: string,
    private videoWorkerPath?: string,
  ) {
    this.ready = this.load()
  }
  private folder(id: string): string {
    if (!/^[a-f0-9-]{36}$/.test(id)) throw new Error('录制标识无效')
    return join(this.directory, id)
  }
  private async load() {
    await mkdir(this.directory, { recursive: true })
    try {
      const preferences = JSON.parse(
        await readFile(join(this.directory, 'preferences.json'), 'utf8'),
      )
      this.enabled = preferences.enabled === true
      this.videoEnabled = preferences.videoEnabled === true
    } catch {
      /* first run */
    }
    for (const id of await readdir(this.directory)) {
      if (!/^[a-f0-9-]{36}$/.test(id)) continue
      try {
        const record: BagRecord = JSON.parse(
          await readFile(join(this.folder(id), 'task.json'), 'utf8'),
        )
        if (record.id !== id || !Array.isArray(record.events)) continue
        if (['recording', 'finalizing'].includes(record.status)) {
          record.status = 'interrupted'
          record.error = '上次录制未正常结束，请检查文件'
          if (record.video) {
            record.video.status = 'interrupted'
            record.video.message = '上次视频录制未正常结束，仅已完成片段可回放'
          }
        }
        this.records.push(record)
      } catch {
        /* ignore incomplete entry */
      }
    }
  }
  private persist(record: BagRecord): Promise<void> {
    const snapshot = JSON.stringify(record)
    this.writeQueue = this.writeQueue
      .catch(() => {})
      .then(async () => {
        const path = join(this.folder(record.id), 'task.json')
        await writeFile(path + '.tmp', snapshot)
        await rename(path + '.tmp', path)
      })
    return this.writeQueue.catch((error) => {
      record.error = `任务事件保存失败：${error instanceof Error ? error.message : String(error)}`
      if (record.status === 'complete') record.status = 'interrupted'
      throw error
    })
  }
  async state(): Promise<BagState> {
    await this.ready
    const active = this.active
    if (active) {
      try {
        const entries = await readdir(join(this.folder(active.id), 'bag'))
        active.size = (
          await Promise.all(
            entries
              .filter((n) => n.endsWith('.db3') || n.endsWith('.db3-wal'))
              .map(async (n) => (await stat(join(this.folder(active.id), 'bag', n))).size),
          )
        ).reduce((a, b) => a + b, 0)
      } catch {
        /* recorder initializing */
      }
      if (this.child) active.duration = (Date.now() - active.createdAt) / 1000
      try {
        const disk = await statfs(this.directory)
        if (disk.bavail * disk.bsize < 512 * 1024 * 1024 && !this.stopping) {
          active.error = '磁盘剩余空间不足512 MB，录制已提前结束；导航继续执行'
          void this.stop().catch(() => {})
        }
      } catch {
        /* unsupported fs */
      }
    }
    return structuredClone({
      enabled: this.enabled,
      videoEnabled: this.videoEnabled,
      active: this.active,
      records: [...this.records].sort((a, b) => b.createdAt - a.createdAt),
    })
  }
  async configure(enabled: boolean, videoEnabled = this.videoEnabled) {
    await this.ready
    if (this.active || this.starting) throw new Error('录制期间不能修改设置')
    if (typeof videoEnabled !== 'boolean') throw new Error('视频录制设置无效')
    if (typeof enabled !== 'boolean') throw new Error('录制设置无效')
    this.enabled = enabled
    this.videoEnabled = videoEnabled
    await writeFile(
      join(this.directory, 'preferences.json'),
      JSON.stringify({ enabled, videoEnabled }),
    )
  }
  async start(goal: NavigationGoal, map: MapFrame | null, regions: Region[] = [], cameraIp = '') {
    await this.ready
    if (this.closed) throw new Error('应用正在退出，不能启动录制')
    if (!this.enabled) return
    if (this.active?.taskStatus && terminalTaskStatuses.includes(this.active.taskStatus))
      await this.stop()
    if (this.active || this.stopping || this.starting) throw new Error('上一份录制尚未结束，请稍候')
    this.starting = true
    try {
      const disk = await statfs(this.directory)
      if (disk.bavail * disk.bsize < 1024 * 1024 * 1024)
        throw new Error('录制需要至少1 GB剩余磁盘空间')
      const record: BagRecord = {
        id: randomUUID(),
        name: goal.routeName || goal.regionName || '单点导航',
        taskId: null,
        createdAt: Date.now(),
        status: 'recording',
        duration: 0,
        size: 0,
        error: '',
        events: [],
        goal,
        regions,
        map,
      }
      await mkdir(this.folder(record.id))
      this.active = record
      this.records.push(record)
      this.lastEvent = ''
      await this.persist(record)
      if (this.closed) throw new Error('应用正在退出，录制已取消')
      const child = spawn(
        'bash',
        [join(this.root, 'tools/run-bag.sh'), 'record', join(this.folder(record.id), 'bag')],
        {
          cwd: this.root,
          detached: true,
          env: { ...process.env, PYTHONUNBUFFERED: '1' },
          stdio: ['ignore', 'pipe', 'pipe'],
        },
      )
      this.child = child
      await new Promise<void>((resolve, reject) => {
        let settled = false
        let diagnostic = ''
        const finish = (error?: Error) => {
          if (settled) return
          settled = true
          clearTimeout(timer)
          if (error) reject(error)
          else resolve()
        }
        const timer = setTimeout(
          () => finish(new Error('录制启动超时，请检查 rosbag2 运行环境')),
          15000,
        )
        for (const stream of [child.stdout!, child.stderr!]) {
          const lines = createInterface({ input: stream })
          lines.on('line', (line) => {
            diagnostic = (diagnostic + '\n' + line).slice(-2000)
            if (topicsReady.test(line)) finish()
          })
          child.once('close', () => lines.close())
        }
        child.once('error', (error) => finish(error))
        child.once('exit', (code, signal) => {
          if (!this.stopping) {
            this.child = null
            record.status = 'error'
            record.error = `录制进程意外退出（${code ?? signal}）：${diagnostic}`
            this.active = null
            const video = this.video
            void (async () => {
              await video?.stop()
              if (this.video === video) this.video = null
              await this.persist(record)
            })().catch(() => {})
            if (this.watchdog) {
              clearInterval(this.watchdog)
              this.watchdog = null
            }
            void this.persist(record).catch(() => {})
          }
          finish(new Error(record.error || diagnostic || '录制启动失败'))
        })
      }).catch(async (error) => {
        record.error = error.message
        await this.stop()
        throw error
      })
      if (this.videoEnabled && this.active === record && !this.closed) {
        this.video = new VideoRecorder(
          this.videoWorkerPath || join(this.root, 'desktop_app/out/main/video-recorder-worker.js'),
          (value) => {
            record.video = value
          },
        )
        try {
          await this.video.start(join(this.folder(record.id), 'video'), cameraIp)
        } catch (error) {
          record.video = {
            status: 'error',
            frames: 0,
            size: 0,
            message: `视频启动失败：${String(error)}；bag 继续录制`,
          }
        }
      }
      this.watchdog = setInterval(() => void this.state().catch(() => {}), 2000)
    } catch (error) {
      if (this.active) {
        this.active.error = error instanceof Error ? error.message : String(error)
        await this.stop()
      }
      throw error
    } finally {
      this.starting = false
    }
  }
  attach(taskId: string) {
    if (this.active) {
      this.active.taskId = taskId
      void this.persist(this.active).catch(() => {})
    }
  }
  observe(nav: NavigationState) {
    const record = this.active,
      task = nav.task
    if (!record || !task || record.taskId !== task.id) return
    record.duration = (Date.now() - record.createdAt) / 1000
    record.taskStatus = task.status
    const message = `${task.status} · ${task.message} · 站点 ${(task.waypointIndex ?? 0) + 1} · 恢复 ${task.recoveries}`
    if (message !== this.lastEvent && record.events.length < 10000) {
      this.lastEvent = message
      record.events.push({ time: record.duration, message })
    }
    if (Date.now() - this.lastSave > 2000) {
      this.lastSave = Date.now()
      void this.persist(record).catch(() => {})
    }
    if (terminalTaskStatuses.includes(task.status) && !this.tail && !this.stopping)
      this.tail = setTimeout(() => {
        this.tail = null
        void this.stop().catch(() => {})
      }, 3000)
  }
  async stop(): Promise<void> {
    if (this.stopping) return this.stopping
    if (this.tail) {
      clearTimeout(this.tail)
      this.tail = null
    }
    const record = this.active,
      child = this.child
    if (!record) return
    if (this.watchdog) {
      clearInterval(this.watchdog)
      this.watchdog = null
    }
    record.status = 'finalizing'
    this.stopping = (async () => {
      if (child && child.exitCode === null && child.signalCode === null) {
        await new Promise<void>((resolve) => {
          const timer = setTimeout(() => {
            record.error ||= '录制收尾超时，文件可能需要修复'
            try {
              process.kill(-child.pid!, 'SIGKILL')
            } catch {
              /* exited */
            }
          }, 10000)
          child.once('exit', () => {
            clearTimeout(timer)
            resolve()
          })
          try {
            process.kill(-child.pid!, 'SIGINT')
          } catch {
            clearTimeout(timer)
            resolve()
          }
        })
      }
      await this.video?.stop()
      this.video = null
      await this.state()
      if (record.video) record.size += record.video.size
      record.duration = (Date.now() - record.createdAt) / 1000
      record.status = record.error ? 'interrupted' : 'complete'
      this.child = null
      this.active = null
      await this.persist(record)
    })().finally(() => {
      this.stopping = null
    })
    return this.stopping
  }
  private async entry(id: string) {
    await this.ready
    const record = this.records.find((r) => r.id === id)
    if (!record || this.active?.id === id) throw new Error('请等待录制结束后操作')
    return record
  }
  async replay(id: string): Promise<BagReplay> {
    const record = await this.entry(id)
    let video: BagReplay['video']
    try {
      const manifest = await readVideoManifest(join(this.folder(id), 'video'))
      video = {
        fps: manifest.fps,
        message: record.video?.message || '',
        segments: manifest.segments.map((segment) => ({
          ...segment,
          url: `fanmao-video://recording/${id}/${segment.file}`,
        })),
      }
    } catch (error) {
      if (record.video?.frames)
        video = { fps: 12, segments: [], message: `视频不可用：${String(error)}` }
    }
    if (this.replayChild) throw new Error('正在读取另一份录制，请稍候')
    return new Promise((resolve, reject) => {
      const child = spawn(
        'bash',
        [join(this.root, 'tools/run-bag.sh'), join(this.folder(id), 'bag')],
        { cwd: this.root, stdio: ['ignore', 'pipe', 'pipe'] },
      )
      this.replayChild = child
      let output = '',
        error = '',
        oversized = false
      const timer = setTimeout(() => child.kill('SIGTERM'), 120000)
      child.stdout!.on('data', (chunk) => {
        if (output.length + chunk.length > 40_000_000) {
          oversized = true
          child.kill('SIGTERM')
        } else output += chunk
      })
      child.stderr!.on('data', (chunk) => {
        error = (error + chunk).slice(-3000)
      })
      child.once('error', (reason) => {
        clearTimeout(timer)
        this.replayChild = null
        reject(reason)
      })
      child.once('close', (code) => {
        clearTimeout(timer)
        this.replayChild = null
        if (code !== 0 || oversized)
          return reject(
            new Error(oversized ? '回放预览超过40 MB上限' : error || '读取录制超时或失败'),
          )
        try {
          const replay: BagReplay = JSON.parse(output)
          replay.video = video
          replay.map ||= record.map ?? null
          if (replay.map) replay.map.contentId = `bag-${id}`
          resolve(replay)
        } catch {
          reject(new Error('回放数据无效'))
        }
      })
    })
  }
  async transfer(id: string | null, path: string): Promise<string> {
    if (id) await this.entry(id)
    const targetId = id ?? randomUUID()
    await this.ready
    let imported: BagRecord | null = null
    let source = id ? join(this.folder(id), 'bag') : path
    if (!id) {
      try {
        const info = await lstat(join(path, 'bag'))
        if (info.isDirectory() && !info.isSymbolicLink()) {
          source = join(path, 'bag')
          const taskFile = await lstat(join(path, 'task.json'))
          if (!taskFile.isFile() || taskFile.isSymbolicLink())
            throw new Error('任务描述不支持链接或特殊文件')
          if (taskFile.size > 16000000) throw new Error('任务描述过大')
          const text = await readFile(join(path, 'task.json'), 'utf8')
          if (text.length > 16000000) throw new Error('任务描述过大')
          imported = JSON.parse(text)
          if (
            !imported ||
            typeof imported.name !== 'string' ||
            !Array.isArray(imported.events) ||
            imported.events.length > 10000 ||
            imported.events.some((e) => !Number.isFinite(e.time) || typeof e.message !== 'string')
          )
            throw new Error('任务描述无效')
        }
      } catch (error) {
        if (source !== path) throw error
      }
    }
    const destination = id ? join(path, `fanmao-recording-${id}`) : this.folder(targetId)
    await mkdir(destination)
    const bagTarget = join(destination, 'bag')
    await mkdir(bagTarget)
    try {
      const names = await readdir(source)
      if (!names.includes('metadata.yaml')) throw new Error('请选择含 metadata.yaml 的 bag 目录')
      let size = 0
      for (const name of names.filter((n) => n === 'metadata.yaml' || /^[\w.-]+\.db3$/.test(n))) {
        const info = await lstat(join(source, name))
        if (!info.isFile() || info.isSymbolicLink()) throw new Error('不支持链接或特殊文件')
        if (name === 'metadata.yaml' && info.size > 1000000) throw new Error('录制元数据过大')
        size += info.size
        if (size > 2_000_000_000) throw new Error('导入导出支持最多2 GB')
        await copyFile(join(source, name), join(bagTarget, name))
      }
      let videoSummary: BagRecord['video']
      const videoSource = join(id ? this.folder(id) : path, 'video')
      try {
        const directory = await lstat(videoSource)
        if (!directory.isDirectory() || directory.isSymbolicLink()) throw new Error('视频目录无效')
        const manifest = await readVideoManifest(videoSource)
        const videoTarget = join(destination, 'video')
        await mkdir(videoTarget)
        for (const name of ['video.json', ...manifest.segments.map((segment) => segment.file)]) {
          const file = await lstat(join(videoSource, name))
          size += file.size
          if (size > 2_000_000_000) throw new Error('录制与视频合计超过2 GB')
          await copyFile(join(videoSource, name), join(videoTarget, name))
        }
        videoSummary = {
          status: 'complete',
          frames: manifest.segments.reduce((n, segment) => n + segment.times.length, 0),
          size: (
            await Promise.all(
              manifest.segments.map(
                async (segment) => (await stat(join(videoSource, segment.file))).size,
              ),
            )
          ).reduce((a, b) => a + b, 0),
          message: '',
        }
      } catch (error) {
        if (
          (error as NodeJS.ErrnoException).code !== 'ENOENT' ||
          imported?.video?.frames ||
          (id && this.records.find((r) => r.id === id)?.video?.frames)
        )
          throw error
      }
      const { stdout } = await promisify(execFile)(
        'bash',
        [join(this.root, 'tools/run-bag.sh'), '--info', bagTarget],
        { timeout: 10000, maxBuffer: 64000 },
      )
      const info = JSON.parse(stdout)
      const validPose = (pose: { x: number; y: number; yaw: number } | null | undefined) =>
        !!pose && [pose.x, pose.y, pose.yaw].every(Number.isFinite)
      const regions = (imported?.regions ?? [])
        .filter(
          (region) =>
            typeof region.id === 'string' &&
            typeof region.name === 'string' &&
            Array.isArray(region.polygon) &&
            region.polygon.length <= 100 &&
            region.polygon.every(
              (point) => Array.isArray(point) && point.length === 2 && point.every(Number.isFinite),
            ) &&
            (!region.target || validPose(region.target)),
        )
        .slice(0, 100)
      const goal = imported?.goal
      const usableGoal =
        goal &&
        typeof goal.path === 'string' &&
        typeof goal.mapRevision === 'string' &&
        typeof goal.revision === 'string' &&
        Number.isFinite(goal.timeout) &&
        (!goal.target || validPose(goal.target)) &&
        (!goal.waypoints ||
          (Array.isArray(goal.waypoints) &&
            goal.waypoints.length <= 20 &&
            goal.waypoints.every(
              (point) => typeof point.regionId === 'string' && Number.isFinite(point.dwell),
            )))
      const record = id
        ? this.records.find((r) => r.id === id)!
        : {
            map:
              imported?.map &&
              typeof imported.map.image === 'string' &&
              /^data:image\/png;base64,/.test(imported.map.image) &&
              Number.isFinite(imported.map.width) &&
              Number.isFinite(imported.map.height) &&
              imported.map.width * imported.map.height <= 4000000 &&
              imported.map.origin &&
              Object.values(imported.map.origin).every(Number.isFinite)
                ? imported.map
                : null,
            video: videoSummary,
            taskStatus:
              imported?.taskStatus && terminalTaskStatuses.includes(imported.taskStatus)
                ? imported.taskStatus
                : undefined,
            goal: usableGoal ? goal : undefined,
            regions,
            id: targetId,
            name: imported?.name.slice(0, 128) || '导入录制',
            createdAt: imported?.createdAt || info.startedAt,
            taskId: null,
            status: 'complete' as const,
            duration: info.duration,
            size,
            error: '',
            events: imported?.events ?? [],
          }
      await writeFile(join(destination, 'task.json'), JSON.stringify(record))
      if (!id) this.records.push(record)
      return targetId
    } catch (error) {
      await rm(destination, { recursive: true, force: true })
      throw error
    }
  }
  async videoFile(id: string, file: string): Promise<string> {
    await this.entry(id)
    const manifest = await readVideoManifest(join(this.folder(id), 'video'))
    if (!manifest.segments.some((segment) => segment.file === file))
      throw new Error('视频片段不存在')
    return join(this.folder(id), 'video', file)
  }
  async remove(id: string) {
    await this.entry(id)
    if (this.replayChild) throw new Error('读取回放期间不能删除')
    await rm(this.folder(id), { recursive: true, force: true })
    this.records = this.records.filter((r) => r.id !== id)
  }
  interrupt(reason: string) {
    if (!this.active) return
    this.active.error = reason
    void this.stop().catch(() => {})
  }
  cancelReplay() {
    this.replayChild?.kill('SIGTERM')
  }
  async shutdown() {
    this.closed = true
    this.replayChild?.kill('SIGTERM')
    await this.stop()
    await this.video?.stop()
    await this.writeQueue.catch(() => {})
  }
}
