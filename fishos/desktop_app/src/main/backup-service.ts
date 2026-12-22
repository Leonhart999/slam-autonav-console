import { execFile } from 'node:child_process'
import { join } from 'node:path'
import { homedir } from 'node:os'
import { randomUUID } from 'node:crypto'
import type { BackupExport, BackupPreview, BackupRestore, BackupRoute } from '../shared/backup'

export class BackupService {
  busy = false
  private preview: { token: string; path: string; digest: string } | null = null

  constructor(private root: string) {}

  private request<T>(payload: object): Promise<T> {
    return new Promise((resolve, reject) => {
      const child = execFile(
        'bash',
        [join(this.root, 'tools/run-map-backup.sh')],
        { cwd: this.root, timeout: 180000, maxBuffer: 8 * 1024 * 1024 },
        (error, stdout) => {
          try {
            const response = JSON.parse(stdout)
            if (response.error) reject(new Error(response.error))
            else if (error) reject(error)
            else resolve(response.result as T)
          } catch {
            reject(new Error('备份服务不可用或操作超时，请检查 Python3、YAML、Pillow 与磁盘空间'))
          }
        },
      )
      child.stdin?.on('error', () => {})
      child.stdin?.end(JSON.stringify(payload))
    })
  }

  async exclusive<T>(action: () => Promise<T>): Promise<T> {
    if (this.busy) throw new Error('备份或恢复正在进行，请稍候')
    this.busy = true
    try {
      return await action()
    } finally {
      this.busy = false
    }
  }

  export(paths: string[], routes: BackupRoute[], destination: string): Promise<BackupExport> {
    if (!Array.isArray(routes) || JSON.stringify(routes).length > 2000000)
      throw new Error('路线数据过多或格式无效')
    return this.request({ method: 'export', paths, routes, destination })
  }

  async inspect(path: string): Promise<BackupPreview> {
    this.preview = null
    const { digest, ...summary } = await this.request<
      Omit<BackupPreview, 'token' | 'filename'> & {
        digest: string
      }
    >({ method: 'preview', path })
    const token = randomUUID()
    this.preview = { token, path, digest }
    return { ...summary, token, filename: path }
  }

  async restore(token: string): Promise<BackupRestore> {
    const selected = this.preview
    if (!selected || selected.token !== token) throw new Error('请重新选择并预览备份文件')
    const result = await this.request<BackupRestore>({
      method: 'restore',
      path: selected.path,
      digest: selected.digest,
      directory: process.env.FANMAO_MAPS_DIR || join(homedir(), 'fishbot_maps'),
    })
    this.preview = null
    return result
  }
}
