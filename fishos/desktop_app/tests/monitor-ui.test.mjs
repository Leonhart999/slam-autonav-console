// Synthetic APIs only. No connection or movement commands are sent.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'

test('monitor directory, selection, pause, stale data, errors, export and responsive layout', async () => {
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
    page.on('pageerror', (error) => errors.push(error.message))
    await page.addInitScript(installTaskFixture)
    await page.addInitScript(() => {
      const fixture = { count: 10, age: 80, error: '', stopped: 0, exported: 0, requests: [] }
      window.desktop.getAppInfo = async () => ({
        name: 'fanmao_bot',
        version: '0.6.0',
        platform: 'linux',
      })
      window.monitorFixture = fixture
      const resources = [
        {
          kind: 'topic',
          name: '/scan',
          types: ['sensor_msgs/msg/LaserScan'],
          publishers: 1,
          subscribers: 3,
        },
        {
          kind: 'topic',
          name: '/odom',
          types: ['nav_msgs/msg/Odometry'],
          publishers: 1,
          subscribers: 4,
        },
        { kind: 'node', name: '/fishbot_lidar', types: [], publishers: null, subscribers: null },
        {
          kind: 'service',
          name: '/fishbot_config',
          types: ['fishbot_interfaces/srv/FishBotConfig'],
          publishers: null,
          subscribers: null,
        },
        {
          kind: 'action',
          name: '/navigate_to_pose',
          types: ['nav2_msgs/action/NavigateToPose'],
          publishers: null,
          subscribers: null,
        },
      ]
      window.desktop.getMonitorSnapshot = async (selection, refresh) => {
        fixture.requests.push({ selection, refresh })
        if (fixture.error) throw new Error(fixture.error)
        const resource = resources.find((item) => item.name === selection?.name)
        return {
          capturedAt: Date.now(),
          graphAt: Date.now(),
          domainId: 187,
          resources,
          truncated: false,
          error: '',
          detail: resource
            ? {
                resource,
                endpoints: [
                  {
                    node: '/fishbot_lidar',
                    role: '发布者',
                    qos: { reliability: 'BEST_EFFORT', depth: 5 },
                  },
                ],
                relations: [],
                error: '',
              }
            : null,
          sample:
            selection?.kind === 'topic'
              ? {
                  topic: selection.name,
                  type: resource.types[0],
                  receivedAt: Date.now() - fixture.age,
                  ageMs: fixture.age,
                  count: fixture.count,
                  hz: 10,
                  trend: [
                    { time: Date.now() - 1000, hz: 9.8 },
                    { time: Date.now(), hz: 10 },
                  ],
                  message: {
                    header: { frame_id: 'laser_frame' },
                    ranges: { length: 720, items: [0.24, 1, 2], truncated: true },
                  },
                  error: '',
                }
              : null,
        }
      }
      window.desktop.stopMonitor = async () => {
        fixture.stopped++
      }
      window.desktop.exportMonitorSnapshot = async () => {
        fixture.exported++
        return '/tmp/synthetic-monitor.json'
      }
    })
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page
      .getByRole('navigation', { name: '主导航' })
      .getByRole('button', { name: '运行监视', exact: true })
      .click()
    await page.getByRole('button', { name: '/scan', exact: true }).click()
    await page.getByText('10.0 Hz', { exact: true }).waitFor()
    await page.getByText('BEST_EFFORT', { exact: true }).waitFor()
    await page.getByRole('button', { name: '暂停显示', exact: true }).click()
    await page.evaluate(() => {
      window.monitorFixture.count = 42
    })
    await page.waitForTimeout(950)
    assert.equal(await page.locator('.monitor-metrics strong').last().textContent(), '10')
    await page.getByRole('button', { name: '继续显示', exact: true }).click()
    await page.waitForFunction(
      () =>
        document.querySelector('.monitor-metrics > div:last-child strong')?.textContent === '42',
    )
    await page.getByRole('button', { name: '导出最新快照' }).click()
    await page.getByText(/最新后台快照已保存/).waitFor()
    assert.equal(await page.evaluate(() => window.monitorFixture.exported), 1)
    await page.getByRole('textbox', { name: '搜索资源' }).fill('Odometry')
    assert.equal(await page.getByRole('button', { name: '/scan', exact: true }).count(), 0)
    await page.getByRole('textbox', { name: '搜索资源' }).fill('')
    await page.evaluate(() => {
      window.monitorFixture.age = 5000
    })
    await page.getByRole('cell', { name: '暂无近期数据', exact: true }).waitFor()
    await page.getByRole('button', { name: 'Service 1', exact: true }).click()
    await page.getByRole('button', { name: '/fishbot_config', exact: true }).click()
    await page.getByText('已发现 · 未执行调用', { exact: true }).waitFor()
    assert.equal(await page.getByRole('button', { name: /调用服务|发送任务|终止进程/ }).count(), 0)
    await page.getByRole('button', { name: '设备与进程 3', exact: true }).click()
    await page.getByRole('heading', { name: '摄像头 HTTP 视频流', exact: true }).waitFor()
    await page.getByRole('button', { name: 'Topic 2', exact: true }).click()
    await page.getByRole('button', { name: '/scan', exact: true }).click()
    for (const width of [1536, 1280, 960]) {
      await page.setViewportSize({ width, height: width === 960 ? 680 : 1024 })
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
        true,
      )
      assert.equal(await page.getByRole('navigation', { name: '主导航' }).isVisible(), true)
      assert.equal(
        await page.getByRole('button', { name: '停止遥控', exact: true }).isVisible(),
        true,
      )
    }
    await page.setViewportSize({ width: 1536, height: 1024 })
    await page.screenshot({ path: 'design/runtime-monitor-v0.6.0.png' })
    await page.evaluate(() => {
      window.monitorFixture.error = '合成测试：ROS 环境不可用'
    })
    await page.getByRole('alert').filter({ hasText: '合成测试' }).waitFor()
    await page
      .getByRole('navigation', { name: '主导航' })
      .getByRole('button', { name: '工作台', exact: true })
      .click()
    await page.waitForFunction(() => window.monitorFixture.stopped > 0)
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
    await new Promise((done) => server.close(done))
  }
})
