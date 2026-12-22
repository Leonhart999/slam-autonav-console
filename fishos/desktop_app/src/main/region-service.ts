import { execFile } from 'node:child_process'
import { join } from 'node:path'
import { homedir } from 'node:os'
import type { MapEntry, RegionDocument, RegionSave } from '../shared/regions'

export class RegionService {
  private allowed = new Set<string>()
  private saving = false

  constructor(private root: string) {}

  private request<T>(payload: object): Promise<T> {
    return new Promise((resolve, reject) => {
      // A separate offline worker keeps file parsing away from the ROS watchdog.
      const child = execFile(
        'bash',
        [join(this.root, 'tools/run-region-store.sh')],
        { cwd: this.root, timeout: 30000, maxBuffer: 32 * 1024 * 1024 },
        (error, stdout) => {
          try {
            const response = JSON.parse(stdout)
            if (response.error) reject(new Error(response.error))
            else if (error) reject(error)
            else resolve(response.result as T)
          } catch {
            reject(new Error('区域文件服务不可用，请检查 Python3、python3-yaml 和 python3-pil'))
          }
        },
      )
      child.stdin?.on('error', () => {})
      child.stdin?.end(JSON.stringify(payload))
    })
  }

  async list(): Promise<MapEntry[]> {
    const maps = await this.request<MapEntry[]>({
      method: 'list',
      directory: process.env.FANMAO_MAPS_DIR || join(homedir(), 'fishbot_maps'),
    })
    maps.forEach((map) => this.allowed.add(map.path))
    return maps
  }

  allowFile(path: string): void {
    this.allowed.add(path)
  }

  requireAllowed(path: string): void {
    if (!this.allowed.has(path)) throw new Error('请先选择地图')
  }

  async load(path: string): Promise<RegionDocument> {
    if (!this.allowed.has(path)) throw new Error('请从地图列表或文件选择器打开地图')
    const document = await this.request<RegionDocument>({ method: 'load', path })
    this.allowed.add(document.path)
    return document
  }

  async save(document: RegionSave): Promise<RegionDocument> {
    if (!document || !this.allowed.has(document.path)) throw new Error('地图尚未打开')
    if (this.saving) throw new Error('区域正在保存，请稍候')
    if (JSON.stringify(document).length > 1000000) throw new Error('区域数据过大')
    this.saving = true
    try {
      return await this.request({ ...document, method: 'save' })
    } finally {
      this.saving = false
    }
  }
}
