// Real Electron + offline Python store. Deliberately missing ROS workspace:
// this test never connects devices or starts the robot bridge.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createRequire } from 'node:module'
import { test } from 'node:test'
import { _electron } from 'playwright'

const require = createRequire(import.meta.url)
const delay = (ms) => new Promise((done) => setTimeout(done, ms))

test(
  'offline region editing, rotated coordinates, validation, persistence and discard guards',
  { timeout: 120000 },
  async () => {
    const root = resolve('.')
    const dir = await mkdtemp(join(tmpdir(), 'fanmao-regions-'))
    const maps = join(dir, 'maps')
    execFileSync(
      '/usr/bin/python3',
      [
        '-c',
        `
import math, sys
from fanmao_navigation.map_store import Snapshot, save_snapshot
cells = bytearray([0]*10000)
for i in range(100):
    cells[i] = cells[9900+i] = cells[i*100] = cells[i*100+99] = 100
cells[80*100+80] = 255
save_snapshot(sys.argv[1], 'rotated', Snapshot(100, 100, .05, 10., 20., math.pi/2, bytes(cells)))
save_snapshot(sys.argv[1], 'second', Snapshot(100, 100, .05, 0., 0., 0., bytes(cells)))
`,
        maps,
      ],
      {
        env: {
          ...process.env,
          PYTHONPATH: resolve(root, '../robot_ws/src/fanmao_navigation'),
        },
      },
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
      page.on('pageerror', (e) => errors.push(e.message))
      await page.getByRole('navigation').getByRole('button', { name: '区域管理' }).click()
      const mapPath = join(maps, 'rotated/map.yaml')
      await page.getByLabel('选择区域地图').selectOption(mapPath)
      const canvas = page.getByRole('img', { name: '区域编辑地图' })
      await canvas.waitFor()
      await page.waitForFunction(() => document.querySelector('canvas')?.width > 100)
      await page.getByRole('button', { name: '新增区域', exact: true }).click()
      // The 90-degree map occupies world X=[5,10], Y=[20,25].
      const screen = async (x, y) => {
        await canvas.scrollIntoViewIfNeeded()
        const box = await canvas.boundingBox()
        const scale = Math.min((box.width - 64) / 5, (box.height - 64) / 5)
        return [
          box.x + box.width / 2 + (x - 7.5) * scale,
          box.y + box.height / 2 - (y - 22.5) * scale,
        ]
      }
      const clickWorld = async (x, y) => page.mouse.click(...(await screen(x, y)))
      for (const p of [
        [6, 21],
        [9, 21],
        [9, 24],
        [6, 24],
      ])
        await clickWorld(...p)
      await page.getByRole('button', { name: '完成边界（4 点）', exact: true }).click()
      await page.getByLabel('区域名称', { exact: true }).fill('工作区')
      await page.getByRole('button', { name: '设置停车点', exact: true }).click()
      const a = await screen(7.5, 22.5),
        b = await screen(7.5, 23)
      await page.mouse.move(...a)
      await page.mouse.down()
      await page.mouse.move(...b)
      await page.mouse.up()
      await page.getByLabel('停车yaw').waitFor()
      assert.ok(Math.abs(Number(await page.getByLabel('停车yaw').inputValue()) - 90) < 1)
      await page.getByRole('button', { name: '保存全部区域', exact: true }).click()
      await page.getByRole('status').getByText('区域已保存', { exact: false }).waitFor()
      const file = join(maps, 'rotated/regions.json')
      let data = JSON.parse(await readFile(file, 'utf8'))
      assert.ok(Math.abs(data.regions['工作区'].polygon[0][0] - 6) < 0.02)
      assert.ok(Math.abs(data.regions['工作区'].polygon[0][1] - 21) < 0.02)
      assert.ok(Math.abs(data.regions['工作区'].target.yaw - Math.PI / 2) < 0.02)

      // Drag a vertex after returning to fit view, then change the name.
      await page.getByRole('button', { name: '编辑边界', exact: true }).click()
      const v = await screen(6, 21),
        moved = await screen(6.2, 21.2)
      await page.mouse.move(...v)
      await page.mouse.down()
      await page.mouse.move(...moved)
      await page.mouse.up()
      await page.getByLabel('区域名称', { exact: true }).fill('会议区 A')
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '工作台', exact: true })
        .click()
      await page.getByRole('alertdialog', { name: '离开区域编辑' }).waitFor()
      await page.getByRole('button', { name: '继续编辑', exact: true }).click()
      await page.getByLabel('选择区域地图').selectOption(join(maps, 'second/map.yaml'))
      await page.getByRole('alertdialog', { name: '放弃区域修改' }).waitFor()
      await page.getByRole('button', { name: '继续编辑', exact: true }).click()
      // Native close prompt chooses Return to Save. Renderer reload is blocked too.
      await app.evaluate(({ dialog, BrowserWindow }) => {
        globalThis.regionDialogSeen = false
        dialog.showMessageBox = async () => {
          globalThis.regionDialogSeen = true
          return { response: 0 }
        }
        BrowserWindow.getAllWindows()[0].close()
      })
      assert.equal(await app.evaluate(() => globalThis.regionDialogSeen), true)
      await page.getByLabel('停车x').fill('9.8')
      await page.getByRole('button', { name: '保存全部区域', exact: true }).click()
      await page
        .getByRole('alert')
        .getByText('停车点必须位于所属区域内', { exact: false })
        .waitFor()
      assert.equal(JSON.parse(await readFile(file, 'utf8')).regions['会议区 A'], undefined)
      await page.getByLabel('停车x').fill('7.5')
      await page.getByRole('button', { name: '保存全部区域', exact: true }).click()
      await page.getByRole('status').getByText('区域已保存', { exact: false }).waitFor()
      data = JSON.parse(await readFile(file, 'utf8'))
      assert.ok(Math.abs(data.regions['会议区 A'].polygon[0][0] - 6.2) < 0.02)

      // Opening again restores the exact saved document.
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '工作台', exact: true })
        .click()
      await page.getByRole('navigation').getByRole('button', { name: '区域管理' }).click()
      await page.getByLabel('选择区域地图').selectOption(mapPath)
      await page.getByLabel('区域名称', { exact: true }).waitFor()
      assert.equal(await page.getByLabel('区域名称', { exact: true }).inputValue(), '会议区 A')
      if (process.env.FANMAO_REGION_SCREENSHOT)
        await page.screenshot({ path: process.env.FANMAO_REGION_SCREENSHOT, fullPage: true })

      // External file edits are never silently overwritten.
      await page.getByLabel('区域名称', { exact: true }).fill('新名称')
      await writeFile(file, JSON.stringify(data, null, 4))
      await page.getByRole('button', { name: '保存全部区域', exact: true }).click()
      await page.getByRole('alert').getByText('已被其他程序修改', { exact: false }).waitFor()
      await page.getByRole('button', { name: '重新加载', exact: true }).click()
      await page.getByRole('button', { name: '放弃并加载', exact: true }).click()
      await page.getByRole('button', { name: '删除区域 会议区 A', exact: true }).click()
      await page.getByRole('button', { name: '取消删除', exact: true }).click()
      await page.getByRole('button', { name: '删除区域 会议区 A', exact: true }).click()
      await page.getByRole('button', { name: '确认删除', exact: true }).click()
      await page.getByRole('button', { name: '保存全部区域', exact: true }).click()
      await page.getByRole('status').getByText('区域已保存', { exact: false }).waitFor()
      assert.deepEqual(JSON.parse(await readFile(file, 'utf8')).regions, {})
      // The real preload/IPC also loads task maps when ROS is unavailable.
      await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
      await page.getByLabel('选择导航地图').selectOption(mapPath)
      await page.getByRole('img', { name: '任务导航地图' }).waitFor()
      for (const name of ['自动定位', '手动定位'])
        assert.equal(await page.getByRole('button', { name, exact: true }).isDisabled(), true)
      assert.equal(
        await page.getByRole('button', { name: '开始导航', exact: true }).isDisabled(),
        true,
      )
      assert.deepEqual(errors, [])
      // Allow the final dirty=false IPC to arrive before shutting down.
      await delay(100)
    } finally {
      if (app) {
        await app
          .evaluate(({ dialog }) => {
            dialog.showMessageBox = async () => ({ response: 1 })
          })
          .catch(() => {})
        await app.close()
      }
      await rm(dir, { recursive: true, force: true })
    }
  },
)
