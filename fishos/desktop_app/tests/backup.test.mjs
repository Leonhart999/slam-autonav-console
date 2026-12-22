// Real Electron IPC and offline archive worker; no ROS or physical devices.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtemp, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createRequire } from 'node:module'
import { test } from 'node:test'
import { _electron } from 'playwright'

const require = createRequire(import.meta.url)
test(
  'map/route export, preview, restore and storage failure through real desktop IPC',
  { timeout: 120000 },
  async () => {
    const root = resolve('.')
    const dir = await mkdtemp(join(tmpdir(), 'fanmao-backup-ui-'))
    const maps = join(dir, 'maps')
    const file = join(dir, 'backup.zip')
    const doc = JSON.parse(
      execFileSync(
        '/usr/bin/python3',
        [
          '-c',
          `
import json, sys
from pathlib import Path
from fanmao_navigation.map_store import Snapshot, save_snapshot
from fanmao_navigation.region_store import load_document, save_document
save_snapshot(sys.argv[1], '场地A', Snapshot(40, 40, .05, 0., 0., 0., bytes([0]*1600)))
path = Path(sys.argv[1])/'场地A/map.yaml'
d = load_document(path)
d = save_document(dict(path=str(path), mapRevision=d['mapRevision'], revision=d['revision'], regions=[
    dict(id='入口', name='入口', polygon=[[.3,.3],[1.7,.3],[1.7,1.7],[.3,1.7]], target=dict(x=1.,y=1.,yaw=0.))]))
print(json.dumps({k:d[k] for k in ('path','mapRevision','revision')}))
`,
          maps,
        ],
        { env: { ...process.env, PYTHONPATH: resolve('../robot_ws/src/fanmao_navigation') } },
      ).toString(),
    )
    let app
    try {
      app = await _electron.launch({
        executablePath: require('electron'),
        args: [root],
        env: {
          ...process.env,
          XDG_CONFIG_HOME: join(dir, 'config'),
          FANMAO_MAPS_DIR: maps,
          FISHBOT_DESKTOP_WS: join(dir, 'no-ros'),
        },
      })
      const page = await app.firstWindow()
      const errors = []
      page.on('pageerror', (error) => errors.push(error.message))
      const route = {
        id: 'original-route',
        name: '巡检A',
        mapPath: doc.path,
        mapRevision: doc.mapRevision,
        revision: doc.revision,
        waypoints: [
          { regionId: '入口', name: '入口', dwell: 1, capture: true },
          { regionId: '入口', name: '入口', dwell: 2 },
        ],
        repeat: 2,
        timeout: 180,
        totalTimeout: 3600,
      }
      await page.evaluate(
        (r) => localStorage.setItem('fanmao.navigation.routes.v2', JSON.stringify([r])),
        route,
      )
      await app.evaluate(({ dialog }, path) => {
        dialog.showSaveDialog = async () => ({ canceled: false, filePath: path })
        dialog.showOpenDialog = async () => ({ canceled: false, filePaths: [path] })
      }, file)
      await page.getByRole('button', { name: '应用设置', exact: true }).click()
      const panel = page.getByRole('region', { name: '地图与路线备份' })
      await panel.getByLabel('场地A/map.yaml', { exact: true }).waitFor()
      await app.evaluate(({ dialog }, path) => {
        dialog.showSaveDialog = async () => {
          await new Promise((done) => setTimeout(done, 150))
          return { canceled: false, filePath: path }
        }
      }, file)
      const conflicts = await page.evaluate(
        async ({ path, route }) => {
          const exporting = window.desktop.exportMapBackup([path], [route])
          const attempts = await Promise.allSettled([
            window.desktop.exportMapBackup([path], [route]),
            window.desktop.armTeleop(),
          ])
          await exporting
          return attempts.map((result) =>
            result.status === 'rejected' ? String(result.reason) : 'unexpected success',
          )
        },
        { path: doc.path, route },
      )
      assert.match(conflicts[0], /正在进行/)
      assert.match(conflicts[1], /备份或恢复中/)
      await panel.getByRole('button', { name: '导出备份 ZIP' }).click()
      await panel.getByText(/已备份 1 张地图、1 条关联路线/).waitFor()
      assert.ok((await readFile(file)).length > 100)
      await panel.getByRole('button', { name: '选择备份并预览' }).click()
      await panel.getByRole('heading', { name: '备份预览' }).waitFor()
      // Cancelling a preview is read-only.
      await panel.getByRole('button', { name: '取消恢复' }).click()
      assert.equal((await page.evaluate(() => window.desktop.listRegionMaps())).length, 1)
      await panel.getByRole('button', { name: '选择备份并预览' }).click()
      await panel.getByRole('button', { name: '确认恢复为新副本' }).click()
      await panel.getByText(/已恢复 1 张地图、1 条路线/).waitFor()
      const imported = await page.evaluate(() =>
        JSON.parse(localStorage.getItem('fanmao.navigation.routes.v2')),
      )
      assert.equal(imported.length, 2)
      assert.deepEqual(imported[0], route)
      assert.notEqual(imported[1].id, route.id)
      assert.notEqual(imported[1].mapPath, route.mapPath)
      const restored = await page.evaluate(
        (p) => window.desktop.loadRegions(p),
        imported[1].mapPath,
      )
      assert.equal(imported[1].mapRevision, restored.mapRevision)
      assert.equal(imported[1].revision, restored.revision)
      assert.deepEqual(imported[1].waypoints, route.waypoints)
      // Imported library is actually available to the normal task UI.
      await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
      await page.getByRole('button', { name: '多点巡航', exact: true }).click()
      await page.getByRole('button', { name: '我的路线 (2)' }).waitFor()
      await page.getByRole('button', { name: '应用设置', exact: true }).click()
      await panel.getByRole('button', { name: '选择备份并预览' }).click()
      await panel.getByRole('button', { name: '确认恢复为新副本' }).waitFor()
      await page.evaluate(() => {
        window.originalSetItem = Storage.prototype.setItem
        Storage.prototype.setItem = function (key, value) {
          if (key === 'fanmao.navigation.routes.v2') throw new Error('quota exceeded')
          return window.originalSetItem.call(this, key, value)
        }
      })
      await panel.getByRole('button', { name: '确认恢复为新副本' }).click()
      await panel
        .getByRole('alert')
        .filter({ hasText: /地图已恢复，但路线尚未写入/ })
        .waitFor()
      assert.equal(
        (await page.evaluate(() => JSON.parse(localStorage.getItem('fanmao.navigation.routes.v2'))))
          .length,
        2,
      )
      const count = (await page.evaluate(() => window.desktop.listRegionMaps())).length
      assert.equal(count, 3)
      await page.evaluate(() => {
        Storage.prototype.setItem = window.originalSetItem
      })
      await panel.getByRole('button', { name: '重试保存路线' }).click()
      await panel.getByText(/已恢复 1 张地图、1 条路线/).waitFor()
      assert.equal((await page.evaluate(() => window.desktop.listRegionMaps())).length, count)
      assert.equal(
        (await page.evaluate(() => JSON.parse(localStorage.getItem('fanmao.navigation.routes.v2'))))
          .length,
        3,
      )
      await assert.rejects(
        page.evaluate(() => window.desktop.restoreMapBackup('arbitrary-path')),
        /重新选择/,
      )
      const robot = await page.evaluate(() => window.desktop.getRobotState())
      assert.equal(robot.armed, false)
      assert.equal(robot.navigation.status, 'idle')
      assert.deepEqual(errors, [])
    } finally {
      if (app) await app.close()
      await rm(dir, { recursive: true, force: true })
    }
  },
)
