import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'
import { installCameraFixture } from './camera-fixture.mjs'

test('cruise editor, map selection, templates, execution and failure controls', async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const path = resolve(root, `.${req.url === '/' ? '/index.html' : req.url}`)
    if (!path.startsWith(root + '/')) return res.writeHead(403).end()
    try {
      const data = await readFile(path)
      res.setHeader(
        'Content-Type',
        { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(path)] ??
          'application/octet-stream',
      )
      res.end(data)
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
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    await page.addInitScript(installTaskFixture)
    await page.addInitScript(installCameraFixture)
    await page.addInitScript(() => {
      const load = window.desktop.loadRegions
      window.desktop.loadRegions = async (...args) => {
        const doc = await load(...args)
        doc.regions[1].name = '门口'
        doc.regions[1].target = { x: -0.5, y: 1.5, yaw: 1.57 }
        doc.revision = window.testTasks.revision || doc.revision
        return doc
      }
      const send = window.desktop.sendNavigationGoal
      window.desktop.sendNavigationGoal = async (goal) => {
        const id = await send(goal)
        const state = await window.desktop.getRobotState()
        const doc = await window.desktop.loadRegions()
        window.testTasks.nav({
          task: {
            ...state.navigation.task,
            routeName: goal.routeName,
            routeId: goal.routeId,
            routeLength: goal.waypoints.length,
            routeRepeat: goal.repeat,
            routeCycle: 1,
            waypointIndex: 1,
            stations: goal.waypoints.map((p) => ({
              ...p,
              name: doc.regions.find((r) => r.id === p.regionId).name,
              target: doc.regions.find((r) => r.id === p.regionId).target,
            })),
            stationResults: [],
            pausedSeconds: 0,
          },
        })
        return id
      }
      window.testTasks.actions = []
      window.desktop.pauseNavigationRoute = async () => {
        const s = await window.desktop.getRobotState()
        window.testTasks.nav({
          task: { ...s.navigation.task, status: 'paused', message: '巡航已暂停' },
        })
      }
      window.desktop.resumeNavigationRoute = async () => {
        const s = await window.desktop.getRobotState()
        window.testTasks.nav({
          task: { ...s.navigation.task, status: 'running', message: '正在前往工作区' },
        })
      }
      window.desktop.navigationRouteAction = async (action) => window.testTasks.actions.push(action)
    })
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
    await page.getByLabel('选择导航地图').selectOption('/tmp/maps/map.yaml')
    await page.evaluate(() =>
      window.testTasks.nav({
        status: 'ready',
        mapPath: '/tmp/maps/map.yaml',
        mapRevision: 'map-v1',
        filterRevision: 'regions-v1',
        confirmed: true,
        canNavigate: true,
        blockReason: '',
      }),
    )
    await page.getByRole('button', { name: '多点巡航', exact: true }).click()
    const start = page.getByRole('button', { name: '开始巡航', exact: true })
    assert.equal(await start.isDisabled(), true)
    await page.getByLabel('添加巡航目标').selectOption('a')
    await page.getByLabel('添加巡航目标').selectOption('b')
    await page.locator('.task-route-summary').getByText('工作区 → 门口', { exact: true }).waitFor()
    await page.locator('.task-route-summary').getByText('不录制', { exact: true }).waitFor()
    await page.getByLabel('编辑第 1 站').click()
    await page.getByLabel('第 1 站停留秒数').fill('7')
    await page.getByLabel('第 1 站到达朝向').fill('90')
    await page.getByLabel('到点停稳后拍照').check()
    await page.getByLabel('巡航路线名称').fill('室内巡检')
    await page.locator('.route-execution-settings > summary').click()
    await page.getByLabel('循环次数', { exact: true }).fill('2')
    assert.equal(await start.isEnabled(), true)
    await page.getByRole('button', { name: '保存路线', exact: true }).click()
    await page.getByText('路线已保存', { exact: true }).waitFor()
    const saved = await page.evaluate(() =>
      JSON.parse(localStorage.getItem('fanmao.navigation.routes.v2')),
    )
    assert.equal(saved[0].waypoints[0].dwell, 7)
    assert.equal(saved[0].waypoints[0].capture, true)
    assert.equal(saved[0].waypoints[1].dwell, 0)
    assert.equal(saved[0].mapRevision, 'map-v1')
    assert.equal(saved[0].waypoints[0].regionId, 'a')
    // Selecting a row centers its numbered map marker; clicking another marker selects its row.
    await page.locator('[data-route-index="0"] .route-stop-label').click()
    await page.waitForTimeout(80)
    const canvas = page.getByRole('img', { name: '任务导航地图' })
    const box = await canvas.boundingBox()
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2)
    assert.equal(await page.locator('[data-route-index="0"]').getAttribute('class'), 'is-selected')
    await page.screenshot({ path: '/tmp/fanmao-cruise-editor.png' })
    await page.getByRole('button', { name: '新建路线', exact: true }).click()
    await page.getByRole('button', { name: /我的路线/ }).click()
    await page.locator('.route-library-item').filter({ hasText: '室内巡检' }).click()
    assert.equal(await page.getByLabel('巡航路线名称').inputValue(), '室内巡检')
    await start.click()
    const bar = page.getByLabel('巡航执行状态')
    await bar.waitFor()
    const splitter = page.getByRole('separator', { name: '调整任务面板高度' })
    await splitter.focus()
    await page.keyboard.press('ArrowUp')
    assert.ok(
      (await page.getByRole('region', { name: '任务记录与日志' }).boundingBox()).height > 160,
      'Cruise monitoring allows enlarging the task dock',
    )
    await page.keyboard.press('Home')
    await page.getByRole('button', { name: '导航过程', exact: true }).click()
    assert.equal(await page.getByText('执行监控', { exact: true }).isVisible(), true)
    assert.equal(await page.getByLabel('添加巡航目标').count(), 0)
    const goal = await page.evaluate(() => window.testTasks.goals.at(-1))
    assert.deepEqual(goal.waypoints, [
      { regionId: 'a', dwell: 7, yaw: Math.PI / 2, capture: true },
      { regionId: 'b', dwell: 0, yaw: undefined },
    ])
    assert.equal(goal.totalTimeout, 3600)
    assert.equal(goal.repeat, 2)
    await bar.getByRole('button', { name: '暂停巡航', exact: true }).click()
    await bar.getByRole('button', { name: '继续巡航', exact: true }).click()
    const before = await bar.boundingBox()
    await page.evaluate(async () => {
      const { navigation: n } = await window.desktop.getRobotState()
      window.testTasks.nav({
        task: {
          ...n.task,
          status: 'route_blocked',
          message: '当前站点无法到达，请处理',
          stationResults: [
            {
              cycle: 1,
              index: 1,
              name: '工作区',
              outcome: 'failed',
              elapsed: 15,
              endedAt: Date.now(),
              message: '规划失败',
            },
          ],
        },
      })
    })
    await bar.getByRole('button', { name: '重试本站' }).waitFor()
    assert.equal((await bar.boundingBox()).height, before.height)
    await bar.getByRole('button', { name: '重试本站' }).click()
    await bar.getByRole('button', { name: '跳过本站' }).click()
    assert.deepEqual(await page.evaluate(() => window.testTasks.actions), ['retry', 'skip'])
    await page.screenshot({ path: '/tmp/fanmao-cruise-blocked.png' })
    await page.evaluate(() => window.testTasks.nav({ blockReason: '定位失效' }))
    assert.equal(await bar.getByRole('button', { name: '跳过本站' }).isDisabled(), true)
    await page.evaluate(() => window.testTasks.nav({ blockReason: '' }))
    for (const viewport of [
      { width: 1280, height: 800 },
      { width: 1100, height: 740 },
    ]) {
      await page.setViewportSize(viewport)
      await page.waitForTimeout(80)
      const stop = await bar.getByRole('button', { name: '结束巡航并停车' }).boundingBox()
      assert.ok(stop.y + stop.height <= viewport.height - 28, 'Stop remains visible')
      assert.ok((await canvas.boundingBox()).height > 180, 'Map remains usable')
      await page.screenshot({ path: `/tmp/fanmao-cruise-monitor-${viewport.width}.png` })
    }
    await bar.getByRole('button', { name: '结束巡航并停车' }).click()
    assert.equal(await page.evaluate(() => window.testTasks.cancels), 1)
    await page.evaluate(() => {
      window.testTasks.revision = 'regions-v2'
      window.testTasks.nav({ task: null, canNavigate: true })
    })
    // Reloading saved route against changed region version blocks start until explicit review.
    await page.getByRole('navigation').getByRole('button', { name: '工作台', exact: true }).click()
    await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
    await page.getByRole('button', { name: '多点巡航', exact: true }).click()
    await page.getByRole('button', { name: /我的路线/ }).click()
    await page.locator('.route-library-item').filter({ hasText: '室内巡检' }).click()
    await page
      .getByText('地图或停车点版本需要重新确认。请核对地图中的每个站点。', { exact: false })
      .waitFor()
    assert.equal(await start.isDisabled(), true)
    await page.getByRole('button', { name: '已核对，使用当前版本' }).click()
    await page.evaluate(() => window.testTasks.nav({ filterRevision: 'regions-v2' }))
    await page.waitForFunction(
      () =>
        !Array.from(document.querySelectorAll('button')).find(
          (b) => b.textContent.trim() === '开始巡航',
        )?.disabled,
    )
    assert.equal(await start.isEnabled(), true)
    assert.deepEqual(errors, [])
  } finally {
    if (browser) await browser.close()
    await new Promise((done) => server.close(done))
  }
})
