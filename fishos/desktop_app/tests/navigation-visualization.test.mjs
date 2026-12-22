// Synthetic live telemetry only: no ROS node, robot connection or motion.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'
import { installCameraFixture } from './camera-fixture.mjs'

test('navigation process, canvas layers and task/map isolation', { timeout: 90000 }, async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const path = resolve(root, `.${req.url === '/' ? '/index.html' : req.url}`)
    if (!path.startsWith(root + '/')) return res.writeHead(403).end()
    try {
      res.setHeader(
        'Content-Type',
        { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(path)] ??
          'application/octet-stream',
      )
      res.end(await readFile(path))
    } catch {
      res.writeHead(404).end()
    }
  })
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  let browser
  try {
    browser = await chromium.launch({
      headless: true,
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH || undefined,
    })
    const page = await browser.newPage({ viewport: { width: 1440, height: 1050 } })
    const errors = []
    page.on('pageerror', (error) => errors.push(error.message))
    await page.addInitScript(installTaskFixture)
    await page.addInitScript(installCameraFixture)
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page
      .getByRole('navigation')
      .getByRole('button', { name: '任务中心', exact: true })
      .click()
    await page.getByLabel('选择导航地图').selectOption('/tmp/maps/map.yaml')
    await page.evaluate(() => {
      window.testVisualTask = {
        id: 'visual',
        name: '办公室巡检',
        status: 'running',
        mapPath: '/tmp/maps/map.yaml',
        target: { x: 1, y: 1, yaw: 0 },
        timeout: 180,
        startedAt: Date.now() - 3000,
        endedAt: null,
        distance: 1.5,
        elapsed: 3,
        recoveries: 0,
        message: '正在导航',
      }
      window.testVisual = {
        taskId: 'visual',
        trail: [
          { x: -1, y: -0.6, breakBefore: true },
          { x: -0.4, y: -0.6, breakBefore: false },
          { x: -0.4, y: -0.2, breakBefore: false },
          { x: 0.2, y: -0.4, breakBefore: true },
          { x: 0.4, y: -0.4, breakBefore: false },
        ],
        trailTruncated: false,
        travelled: 1.2,
        planUpdates: 2,
        planLength: 1.5,
        planAgeMs: 200,
        localPath: [
          [0.05, 0.2],
          [0.3, 0.4],
          [0.5, 0.7],
        ],
        localFresh: true,
        localAgeMs: 50,
        events: [
          { id: 1, time: Date.now() - 2000, kind: 'phase', message: '正在导航' },
          { id: 2, time: Date.now() - 1000, kind: 'path', message: '规划路径更新 · 第 2 次' },
        ],
      }
      window.testTasks.nav({
        status: 'ready',
        mapPath: '/tmp/maps/map.yaml',
        mapRevision: 'map-v1',
        pose: { x: 0, y: 0.2, yaw: 1 },
        confirmed: true,
        canNavigate: false,
        task: window.testVisualTask,
        visualization: window.testVisual,
        path: [
          [0, 0.2],
          [0.6, 0.8],
          [1, 1],
        ],
        scanPoints: [
          [0.3, -0.7],
          [1, -0.2],
        ],
      })
    })
    await page.getByRole('button', { name: '导航过程', exact: true }).click()
    const panel = page.getByRole('region', { name: '导航过程可视化' })
    await panel.getByText('跟踪路径', { exact: true }).waitFor()
    await panel.getByText('≈ 1.20 m', { exact: true }).waitFor()
    const canvas = page.locator('canvas[aria-label="任务导航地图"]')
    const count = async (rgb) =>
      canvas.evaluate((element, [r, g, b]) => {
        const data = element.getContext('2d').getImageData(0, 0, element.width, element.height).data
        let total = 0
        for (let i = 0; i < data.length; i += 4)
          if (data[i] === r && data[i + 1] === g && data[i + 2] === b) total++
        return total
      }, rgb)
    const nextFrame = () =>
      page.evaluate(
        () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))),
      )
    await nextFrame()
    assert.ok((await count([13, 148, 136])) > 20)
    assert.ok((await count([192, 38, 211])) > 10)
    assert.ok((await count([37, 99, 235])) > 20)
    for (const [label, color] of [
      ['实际轨迹', [13, 148, 136]],
      ['局部预测', [192, 38, 211]],
      ['规划路径', [37, 99, 235]],
    ]) {
      await panel.getByLabel(label, { exact: true }).uncheck()
      await nextFrame()
      assert.equal(await count(color), 0, `${label} hides independently`)
      await panel.getByLabel(label, { exact: true }).check()
      await nextFrame()
    }
    await panel.getByText('过程记录 · 最近 2 条').click()
    await panel.getByText('规划路径更新 · 第 2 次').waitFor()
    await page.screenshot({ path: '/tmp/fanmao-navigation-process.png' })
    await page.evaluate(() =>
      window.testTasks.nav({
        visualization: { ...window.testVisual, localFresh: false, localPath: [] },
        task: { ...window.testVisualTask, status: 'paused', message: '用户暂停' },
      }),
    )
    await panel.getByText('已暂停', { exact: true }).waitFor()
    await nextFrame()
    assert.equal(await count([192, 38, 211]), 0)
    assert.ok((await count([13, 148, 136])) > 0, 'Pause retains actual history')
    await page.evaluate(() =>
      window.testTasks.nav({
        task: { ...window.testVisualTask, status: 'succeeded', message: '已到达' },
      }),
    )
    await panel.getByText('已到达', { exact: true }).first().waitFor()
    await page.evaluate(() =>
      window.testTasks.nav({ task: { ...window.testVisualTask, id: 'another-task' } }),
    )
    await nextFrame()
    assert.equal(await count([13, 148, 136]), 0, 'Old task trail is not shown on new task')
    await page.evaluate(() =>
      window.testTasks.nav({ task: window.testVisualTask, mapRevision: 'different-map' }),
    )
    await panel.waitFor({ state: 'detached' })
    await nextFrame()
    assert.equal(await count([37, 99, 235]), 0, 'Wrong map does not receive global path')
    await page.setViewportSize({ width: 960, height: 680 })
    await page.evaluate(() =>
      window.testTasks.nav({
        task: window.testVisualTask,
        mapRevision: 'map-v1',
        visualization: window.testVisual,
      }),
    )
    const processToggle = page.getByRole('button', { name: '导航过程', exact: true })
    if ((await processToggle.getAttribute('aria-expanded')) !== 'true') await processToggle.click()
    await panel.waitFor()
    assert.equal(await page.evaluate(() => document.body.scrollHeight), 680)
    assert.deepEqual(
      await page.evaluate(() => ({
        goals: window.testTasks.goals,
        cancels: window.testTasks.cancels,
      })),
      { goals: [], cancels: 0 },
    )
    assert.deepEqual(errors, [])
  } finally {
    await browser?.close()
    await new Promise((done) => server.close(done))
  }
})
