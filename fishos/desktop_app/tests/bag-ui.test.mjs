// Synthetic APIs only. No connection or movement commands are sent.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'

test('bag replay selection, playback, seeking, import/export and responsive layout', async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const file = resolve(root, '.' + (req.url === '/' ? '/index.html' : req.url))
    if (!file.startsWith(root + '/')) return res.writeHead(403).end()
    try {
      res.setHeader(
        'Content-Type',
        { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(file)] ||
          'application/octet-stream',
      )
      res.end(await readFile(file))
    } catch {
      res.writeHead(404).end()
    }
  })
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  const browser = await chromium.launch({ headless: true })
  try {
    const page = await browser.newPage({ viewport: { width: 1536, height: 1024 } })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    await page.addInitScript(installTaskFixture)
    await page.addInitScript(() => {
      window.bagFixture = { exports: 0, imports: 0, cancelled: 0 }
      const record = {
        id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
        name: '日常巡检',
        createdAt: 1700000000000,
        taskId: 'task1',
        status: 'complete',
        duration: 10,
        size: 156000000,
        error: '',
        events: [
          { time: 0, message: '开始' },
          { time: 5, message: '局部避障恢复 · 第2次' },
          { time: 10, message: '任务完成' },
        ],
      }
      window.desktop.getAppInfo = async () => ({
        name: 'fanmao_bot',
        version: '0.6.2',
        platform: 'linux',
      })
      window.desktop.getBagState = async () => ({
        enabled: true,
        videoEnabled: window.bagFixture.videoEnabled ?? false,
        active: null,
        records: [record],
      })
      window.desktop.configureBag = async (enabled, videoEnabled) => {
        window.bagFixture.videoEnabled = videoEnabled
      }

      window.desktop.cancelBagReplay = async () => {
        window.bagFixture.cancelled++
      }
      window.desktop.exportBag = async () => {
        window.bagFixture.exports++
        return '/tmp/synthetic-export'
      }
      window.desktop.importBag = async () => {
        window.bagFixture.imports++
        return 'imported'
      }
      window.desktop.readBag = async () => {
        const canvas = document.createElement('canvas')
        canvas.width = 80
        canvas.height = 80
        const ctx = canvas.getContext('2d')
        ctx.fillStyle = '#222'
        ctx.fillRect(0, 0, 80, 80)
        ctx.fillStyle = '#fff'
        ctx.fillRect(4, 4, 72, 72)
        return {
          startedAt: record.createdAt,
          duration: 10,
          map: {
            revision: 1,
            contentId: 'mock-map',
            width: 80,
            height: 80,
            resolution: 0.05,
            origin: { x: 0, y: 0, yaw: 0 },
            image: canvas.toDataURL(),
          },
          frames: Array.from({ length: 21 }, (_, i) => ({
            time: i * 0.5,
            pose: { x: 1 + i * 0.05, y: 1, yaw: 0 },
            path: [
              [1, 1],
              [3, 1],
            ],
            scan: [
              [1, 0],
              [1, 1],
              [-1, 0.5],
            ],
            linear: 0.05,
            angular: 0.1,
          })),
          topics: [{ name: '/scan', type: 'sensor_msgs/msg/LaserScan', count: 100 }],
          warnings: ['模拟数据 · 2 Hz预览'],
        }
      }
    })
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page.getByRole('button', { name: '运行诊断', exact: true }).click()
    await page.getByRole('tab', { name: '录制与回放' }).click()
    await page.getByText('选择录制后查看视频', { exact: true }).waitFor()
    await page.getByLabel('同时录制视频').check()
    assert.equal(await page.evaluate(() => window.bagFixture.videoEnabled), true)
    await page.getByRole('button', { name: /日常巡检/ }).click()
    await page.getByText('该记录未录制视频', { exact: true }).waitFor()
    await page.getByRole('button', { name: '播放', exact: true }).click()
    await page.waitForTimeout(650)
    assert.ok(Number(await page.getByLabel('跳转秒数').inputValue()) > 0.1)
    await page.getByRole('button', { name: '暂停', exact: true }).click()
    await page.getByLabel('跳转秒数').fill('5')
    await page.getByLabel('跳转秒数').press('Tab')
    await page.getByRole('heading', { name: '当前事件' }).waitFor()
    assert.ok(
      await page
        .locator('.bag-detail')
        .innerText()
        .then((t) => t.includes('局部避障恢复')),
    )
    await page.getByRole('button', { name: '导出录制', exact: true }).click()
    await page.getByRole('status').filter({ hasText: '已导出' }).waitFor()
    assert.equal(await page.evaluate(() => window.bagFixture.exports), 1)
    await page.screenshot({ path: '/tmp/fanmao-bag-replay-0.8.0.png' })
    for (const viewport of [
      { width: 1280, height: 840 },
      { width: 960, height: 680 },
    ]) {
      await page.setViewportSize(viewport)
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth > innerWidth),
        false,
      )
      const map = await page.locator('.bag-map').boundingBox()
      const playback = await page.locator('.bag-playback').boundingBox()
      const play = await page.getByRole('button', { name: '播放', exact: true }).boundingBox()
      assert.ok(
        map.height >= 140 && map.y + map.height <= playback.y,
        'Map and playback occupy separate visible rows',
      )
      assert.ok(
        play.y + play.height <= viewport.height - 30,
        'Playback controls stay in the viewport',
      )
      await page.locator('.bag-detail').evaluate((element) => {
        element.scrollTop = element.scrollHeight
      })
      assert.deepEqual(
        await page.locator('.bag-map').boundingBox(),
        map,
        'Historical details scroll independently of the map',
      )
      assert.deepEqual(
        await page.locator('.bag-playback').boundingBox(),
        playback,
        'Historical details do not move playback controls',
      )
    }
    await page.getByRole('button', { name: '导入录制', exact: true }).click()
    await page.getByRole('status').filter({ hasText: '已导入' }).waitFor()
    assert.equal(await page.evaluate(() => window.bagFixture.imports), 1)
    await page.getByRole('button', { name: '工作台', exact: true }).click()
    assert.ok((await page.evaluate(() => window.bagFixture.cancelled)) > 0)
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
    await new Promise((done) => server.close(done))
  }
})
