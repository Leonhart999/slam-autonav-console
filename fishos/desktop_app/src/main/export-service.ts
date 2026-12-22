import { execFile } from 'node:child_process'
import { join } from 'node:path'
import type { BundleExport } from '../shared/export'

export class ExportService {
  private busy = false
  constructor(private root: string) {}

  async exclusive<T>(operation: () => Promise<T>): Promise<T> {
    if (this.busy) throw new Error('正在导出，请稍候')
    this.busy = true
    try {
      return await operation()
    } finally {
      this.busy = false
    }
  }

  write(payload: object): Promise<BundleExport> {
    return new Promise((resolve, reject) => {
      const child = execFile(
        'bash',
        [join(this.root, 'tools/run-export-bundle.sh')],
        { cwd: this.root, timeout: 180000, maxBuffer: 1024 * 1024 },
        (error, stdout) => {
          try {
            const response = JSON.parse(stdout)
            if (response.error) reject(new Error(response.error))
            else if (error) reject(error)
            else resolve(response.result as BundleExport)
          } catch {
            reject(new Error('导出服务不可用，请检查 Python 和 Pillow'))
          }
        },
      )
      child.stdin?.on('error', () => {})
      child.stdin?.end(JSON.stringify(payload))
    })
  }
}
