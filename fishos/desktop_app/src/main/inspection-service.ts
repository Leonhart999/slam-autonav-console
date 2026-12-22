import { execFile } from 'node:child_process'
import { join } from 'node:path'
import type { InspectionPhotos } from '../shared/inspection'

export class InspectionService {
  constructor(private root: string) {}

  private request<T>(payload: object): Promise<T> {
    return new Promise((resolve, reject) => {
      const child = execFile(
        'bash',
        [join(this.root, 'tools/run-photo-browser.sh')],
        { cwd: this.root, timeout: 15000, maxBuffer: 3 * 1024 * 1024 },
        (error, stdout) => {
          try {
            const response = JSON.parse(stdout)
            if (response.error) reject(new Error(response.error))
            else if (error) reject(error)
            else resolve(response.result as T)
          } catch {
            reject(new Error('照片服务不可用，请检查 Python、Pillow 和本地照片目录'))
          }
        },
      )
      child.stdin?.on('error', () => {})
      child.stdin?.end(JSON.stringify(payload))
    })
  }

  list(taskId: string): Promise<InspectionPhotos> {
    return this.request({ method: 'task', taskId })
  }
  read(id: string): Promise<string> {
    return this.request({ method: 'read', id })
  }
  reveal(id: string): Promise<string> {
    return this.request({ method: 'reveal', id })
  }
}
