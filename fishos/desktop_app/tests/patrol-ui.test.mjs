import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'
import { installCameraFixture } from './camera-fixture.mjs'
function fixture() {
  localStorage.setItem(
    'fanmao.navigation.routes.v2',
    JSON.stringify([
      {
        id: 'route1',
        name: '车间日常巡检',
        mapPath: '/tmp/map.yaml',
        mapRevision: 'm1',
        revision: 'r1',
        repeat: 1,
        timeout: 180,
        totalTimeout: 1800,
        waypoints: [
          { regionId: 'entrance', name: '入口检查点', dwell: 5, capture: true },
          { regionId: 'cabinet', name: '配电柜', dwell: 10, capture: true },
          { regionId: 'park', name: '停车点', dwell: 0 },
        ],
      },
    ]),
  )
  let s = { armed: false, plans: [], runs: [], error: '' }
  const copy = () => structuredClone(s)
  Object.assign(window.desktop, {
    getPatrolState: async () => copy(),
    savePatrolPlan: async (p) => {
      if (!p.goal.waypoints.length) throw Error('请选择巡航路线')
      p = { ...p, id: p.id || 'plan1' }
      s.plans = [p]
      return copy()
    },
    removePatrolPlan: async () => {
      s.plans = []
      return copy()
    },
    armPatrol: async (enabled) => {
      s.armed = enabled
      return copy()
    },
    runPatrol: async (id) => {
      s.runs = [
        {
          id: 'run1',
          planId: id,
          name: s.plans[0].name,
          trigger: 'manual',
          status: 'running',
          startedAt: Date.now(),
          taskId: 'task1',
          task: {
            routeLength: 3,
            stations: [{ name: '入口检查点' }, { name: '配电柜' }, { name: '停车点' }],
            waypointIndex: 2,
            stationResults: [{ index: 1, message: '已拍照', outcome: 'succeeded' }],
          },
        },
      ]
      return copy()
    },
    cancelPatrol: async () => {
      s.armed = false
      s.runs[0].status = 'cancelled'
      s.runs[0].message = '已取消并停车'
      return copy()
    },
    listInspectionPhotos: async () => ({ photos: [], uploadMode: 'local_only' }),
  })
}
test('patrol tabs, create plan, scheduling consent, live execution and cancel, responsive layout', async () => {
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
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  const browser = await chromium.launch({ headless: true })
  try {
    const p = await browser.newPage({ viewport: { width: 1440, height: 1050 } })
    const errors = []
    p.on('pageerror', (e) => errors.push(e.message))
    await p.addInitScript(installTaskFixture)
    await p.addInitScript(installCameraFixture)
    await p.addInitScript(fixture)
    await p.goto(`http://127.0.0.1:${server.address().port}`)
    await p.getByRole('button', { name: '任务中心', exact: true }).click()
    await p.getByRole('button', { name: '巡检计划', exact: true }).click()
    await p.getByRole('button', { name: '新建计划', exact: true }).click()
    await p.getByLabel('计划名称', { exact: true }).fill('每日设备巡检')
    await p.getByLabel('已保存的巡航路线').selectOption('route1')
    assert.equal(await p.getByLabel('第1站停留秒数').inputValue(), '5')
    await p.getByLabel('完成后返回指定停车点').check()
    await p.getByLabel('结束停车点').selectOption('entrance')
    for (const viewport of [
      { width: 1280, height: 840 },
      { width: 960, height: 680 },
    ]) {
      await p.setViewportSize(viewport)
      const save = await p.getByRole('button', { name: '保存计划', exact: true }).boundingBox()
      assert.ok(
        save.y > 0 && save.y + save.height <= viewport.height - 30,
        'Save remains visible while editing',
      )
      await p.locator('.patrol-editor-grid').evaluate((element) => {
        element.scrollTop = element.scrollHeight
      })
      assert.deepEqual(
        await p.getByRole('button', { name: '保存计划', exact: true }).boundingBox(),
        save,
        'Form scrolling does not move save',
      )
    }
    await p.setViewportSize({ width: 1440, height: 1050 })
    await p.screenshot({ path: '/tmp/fanmao-patrol-editor.png' })
    await p.getByRole('button', { name: '保存计划', exact: true }).click()
    await p.getByRole('button', { name: '每日设备巡检', exact: true }).waitFor()
    await p.locator('.patrol-station').filter({ hasText: '入口检查点' }).waitFor()
    await p.getByRole('button', { name: '开启自动巡检调度', exact: true }).click()
    assert.equal(await p.getByRole('button', { name: '确认启用' }).isDisabled(), true)
    await p.getByLabel('我已核对地图、定位及现场，允许按计划启动').check()
    await p.getByRole('button', { name: '确认启用' }).click()
    await p.getByRole('button', { name: '关闭自动巡检调度' }).waitFor()
    await p.screenshot({ path: '/tmp/fanmao-patrol-plans.png' })
    await p.getByRole('button', { name: '立即执行所选计划', exact: true }).click()
    await p.getByRole('button', { name: '取消并停车', exact: true }).waitFor()
    await p.screenshot({ path: '/tmp/fanmao-patrol-records.png' })
    await p.getByRole('button', { name: '查看照片', exact: true }).click()
    await p.getByRole('complementary', { name: '巡检站点照片', exact: true }).waitFor()
    assert.equal(
      await p.getByRole('button', { name: '取消并停车', exact: true }).isEnabled(),
      true,
      'Patrol cancellation remains available when viewing photos',
    )
    await p.getByRole('button', { name: '取消并停车', exact: true }).click()
    await p.getByRole('button', { name: '关闭照片抽屉', exact: true }).click()
    await p.getByText('已取消并停车', { exact: true }).waitFor()
    await p.setViewportSize({ width: 960, height: 740 })
    await p.getByRole('button', { name: '巡检计划', exact: true }).click()
    await p.screenshot({ path: '/tmp/fanmao-patrol-small.png' })
    assert.equal(
      await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),
      true,
    )
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
    await new Promise((r) => server.close(r))
  }
})
