import { installTaskFixture } from './task-fixture.mjs'
// No ROS: exercise task setup and map gestures against the explicit DesktopApi.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installCameraFixture } from './camera-fixture.mjs'

test('task setup, initial pose, confirmation, region/point goals, cancellation and history', async () => {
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
    const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    await page.addInitScript(installTaskFixture)
    await page.addInitScript(installCameraFixture)
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
    const dock = page.getByRole('region', { name: '任务记录与日志' })
    const splitter = page.getByRole('separator', { name: '调整任务面板高度' })
    const initialDock = await dock.boundingBox()
    const initialMap = await page.locator('.task-map-panel').boundingBox()
    const grip = await splitter.boundingBox()
    await page.mouse.move(grip.x + grip.width / 2, grip.y + grip.height / 2)
    await page.mouse.down()
    await page.mouse.move(grip.x + grip.width / 2, grip.y - 180, { steps: 12 })
    await page.mouse.up()
    const resizedDock = await dock.boundingBox()
    const resizedMap = await page.locator('.task-map-panel').boundingBox()
    assert.ok(resizedDock.height > initialDock.height + 170, 'Drag up enlarges task records')
    assert.ok(resizedMap.height < initialMap.height - 170, 'Map gives space to the dock')
    assert.equal(resizedDock.y + resizedDock.height, initialDock.y + initialDock.height)
    await page.screenshot({ path: '/tmp/fanmao-task-dock-resized.png' })
    await page.getByRole('button', { name: '收起任务面板' }).click()
    assert.ok((await dock.boundingBox()).height < resizedDock.height)
    assert.equal(
      (await dock.boundingBox()).height,
      initialDock.height,
      'Empty history starts compact',
    )
    await page.getByRole('button', { name: '展开任务面板' }).click()
    assert.equal((await dock.boundingBox()).height, resizedDock.height, 'Restore resized height')
    await page.getByRole('button', { name: '定位与导航日志', exact: true }).click()
    assert.equal((await dock.boundingBox()).height, resizedDock.height, 'Tabs retain height')
    await splitter.focus()
    await page.keyboard.press('End')
    assert.ok((await page.locator('.task-layout').boundingBox()).height >= 259)
    await page.setViewportSize({ width: 960, height: 680 })
    await page.waitForFunction(() => document.querySelector('.task-layout').clientHeight >= 259)
    assert.ok((await dock.boundingBox()).y > 0, 'Window resize clamps the enlarged dock')
    assert.equal(await page.evaluate(() => document.body.scrollHeight), 680)
    await page.setViewportSize({ width: 1440, height: 1100 })
    await splitter.focus()
    await page.keyboard.press('Home')
    assert.equal(await splitter.getAttribute('aria-valuenow'), '152')
    await page.keyboard.press('ArrowUp')
    assert.equal(await splitter.getAttribute('aria-valuenow'), '176')
    await page.keyboard.press('Home')
    await page.getByRole('button', { name: '任务记录', exact: true }).click()
    await page.locator('.task-camera-disclosure > summary').click()
    const camera = page.getByRole('region', { name: '摄像头预览' })
    await camera.waitFor()
    assert.equal(await page.evaluate(() => window.testCamera.starts), 0)
    const start = page.getByRole('button', { name: '开始导航', exact: true })
    assert.equal(await start.isDisabled(), true)
    await page.getByLabel('选择导航地图').selectOption('/tmp/maps/map.yaml')
    await page.evaluate(() => window.testTasks.nav({ status: 'preparing' }))
    await page
      .locator('.location-disclosure > summary')
      .getByText('正在检查环境与清理遗留进程', { exact: true })
      .waitFor()
    assert.equal(await start.isDisabled(), true)
    assert.equal(await page.getByRole('button', { name: '关闭导航环境' }).isDisabled(), false)
    await page.evaluate(() =>
      window.testTasks.nav({
        status: 'error',
        error: '仍有其他程序占用定位导航环境：/amcl。已保留这些节点。',
      }),
    )
    await page.getByText('仍有其他程序占用定位导航环境：/amcl。已保留这些节点。').waitFor()
    await page.getByRole('button', { name: '关闭导航环境' }).click()
    await page.evaluate(() => window.testTasks.nav({ error: '' }))
    await page.getByRole('button', { name: '自动定位', exact: true }).click()
    await page.getByRole('status').getByText('正在请求全局定位，小车不会自动运动').waitFor()
    assert.equal(await page.getByRole('button', { name: '在地图标注初始位置' }).isDisabled(), true)
    assert.equal(
      await page.getByRole('button', { name: '已核对对齐，确认定位' }).isDisabled(),
      true,
    )
    await page.evaluate(() =>
      window.testTasks.nav({
        autoStatus: 'review',
        autoMessage: '已得到位置估计，待核对',
        localizationReason: '',
        canConfirm: true,
        pose: { x: 0.2, y: 0.1, yaw: 0 },
        scanPoints: [
          [-1.95, 0],
          [-1.95, 1],
          [1.95, 0],
          [1.95, 1],
        ],
      }),
    )
    await page.getByRole('status').getByText('已得到位置估计，待核对').waitFor()
    assert.equal(
      await start.isDisabled(),
      true,
      'A candidate never automatically enables navigation',
    )
    assert.deepEqual(await page.evaluate(() => window.testTasks.initials), [])
    await page.screenshot({ path: '/tmp/fanmao-auto-localization-review.png', fullPage: true })
    await page.getByRole('button', { name: '已核对对齐，确认定位' }).click()
    await page.getByLabel('设备状态栏').getByText('定位已确认', { exact: true }).waitFor()
    assert.equal(await start.isEnabled(), true)
    assert.deepEqual(await page.evaluate(() => window.testTasks.initials), [])
    await page.getByRole('button', { name: '关闭导航环境', exact: true }).click()
    await page.getByRole('button', { name: '手动定位', exact: true }).click()
    await page
      .locator('.location-disclosure > summary')
      .getByText('等待设置与确认定位', { exact: true })
      .waitFor()
    assert.equal(await page.getByRole('button', { name: '在地图标注初始位置' }).isEnabled(), true)
    await page.getByRole('button', { name: '重试自动定位' }).click()
    await page.getByRole('status').getByText('正在请求全局定位', { exact: true }).waitFor()
    await page.evaluate(() =>
      window.testTasks.nav({
        autoStatus: 'failed',
        autoMessage: '自动定位未能确定位置，可重试或手动设置初始位置',
        canConfirm: false,
      }),
    )
    await page
      .getByRole('status')
      .getByText('自动定位未能确定位置，可重试或手动设置初始位置')
      .waitFor()
    assert.equal(await start.isDisabled(), true)
    assert.equal(await page.getByRole('button', { name: '重试自动定位' }).isEnabled(), true)
    await page.getByRole('button', { name: '在地图标注初始位置' }).click()
    const canvas = page.getByRole('img', { name: '任务导航地图' })
    const gesture = async (x, y, dx, dy) => {
      await canvas.scrollIntoViewIfNeeded()
      const box = await canvas.boundingBox(),
        scale = Math.min((box.width - 64) / 4, (box.height - 64) / 4)
      const px = box.x + box.width / 2 + x * scale,
        py = box.y + box.height / 2 - (y - 1) * scale
      await page.mouse.move(px, py)
      await page.mouse.down()
      await page.mouse.move(px + dx * scale, py - dy * scale)
      await page.mouse.up()
    }
    await gesture(0, 0, 0, 0.4)
    await page.getByLabel('初始yaw').waitFor()
    assert.ok(Math.abs(Number(await page.getByLabel('初始yaw').inputValue()) - 90) < 1)
    await page.getByLabel('初始yaw').fill('0')
    await page.getByRole('button', { name: '发送初始位置' }).click()
    assert.equal(await start.isDisabled(), true)
    await page.getByRole('button', { name: '已核对对齐，确认定位' }).click()
    await page.waitForFunction(
      () =>
        !Array.from(document.querySelectorAll('button')).find((b) =>
          b.textContent.includes('开始导航'),
        ).disabled,
    )
    assert.equal(await page.getByLabel('选择导航地图').isDisabled(), true)
    assert.equal(
      await page
        .getByLabel('导航目标区域')
        .locator('option[value="未设置点"]')
        .evaluate((o) => o.disabled),
      true,
    )
    await page.evaluate(() => (window.testTasks.reject = true))
    await start.click()
    await page.getByRole('alert').getByText('区域文件已变化，请重新加载目标').waitFor()
    assert.equal(await page.getByLabel('导航目标区域').inputValue(), '工作区')
    await page.evaluate(() => (window.testTasks.reject = false))
    await start.click()
    await page.getByRole('status').getByText('正在导航', { exact: true }).waitFor()
    await page.getByRole('button', { name: '站点详情', exact: true }).click()
    assert.equal(await start.isDisabled(), true)
    assert.equal(await page.getByLabel('导航目标类型').isDisabled(), true)
    await page.getByRole('button', { name: '站点详情', exact: true }).click()
    assert.equal(await page.getByRole('button', { name: '展开任务面板' }).isVisible(), true)
    const observationGrip = page.getByRole('separator', { name: '调整地图与视频比例' })
    await observationGrip.press('ArrowLeft')
    assert.equal(await observationGrip.getAttribute('aria-valuenow'), '50')
    const mapAtHalf = await canvas.boundingBox()
    const gripBox = await observationGrip.boundingBox()
    await page.mouse.move(gripBox.x + gripBox.width / 2, gripBox.y + 60)
    await page.mouse.down()
    await page.mouse.move(gripBox.x + 90, gripBox.y + 60, { steps: 8 })
    await page.mouse.up()
    assert.ok((await canvas.boundingBox()).width > mapAtHalf.width, 'Divider adjusts map width')
    await observationGrip.press('Home')
    assert.equal(await observationGrip.getAttribute('aria-valuenow'), '55')
    for (const name of ['站点详情', '导航过程', '录制与识别', '地图与定位']) {
      const toggle = page.getByRole('button', { name, exact: true })
      await toggle.click()
      const id = await toggle.getAttribute('aria-controls')
      assert.equal(await page.locator(`#${id}`).isVisible(), true)
      await page.keyboard.press('Escape')
      assert.equal(await page.locator(`#${id}`).isVisible(), false)
    }
    await page.evaluate(async () => {
      const task = (await window.desktop.getRobotState()).navigation.task
      window.testTasks.nav({
        task: {
          ...task,
          distance: null,
          recoveries: 1,
          message: '路线暂时受阻，停车等待 3 秒后重新规划（第 1/3 次）',
        },
      })
    })
    const current = page.getByLabel('当前任务', { exact: true })
    await current.getByText('路线暂时受阻，停车等待 3 秒后重新规划（第 1/3 次）').waitFor()
    assert.equal((await current.innerText()).includes('恢复次数 1'), true)
    assert.equal(
      await page.getByRole('button', { name: '取消导航并停车', exact: true }).isEnabled(),
      true,
    )
    assert.match(await current.innerText(), /剩余距离\s+—/)
    await page.screenshot({ path: '/tmp/fanmao-navigation-obstacle-wait.png' })
    await page.evaluate(async () => {
      const task = (await window.desktop.getRobotState()).navigation.task
      window.testTasks.nav({ task: { ...task, distance: 0.5, message: '正在导航' } })
    })
    const first = await page.evaluate(() => window.testTasks.goals.at(-1))
    assert.equal(first.regionName, '工作区')
    assert.equal(first.mapRevision, 'map-v1')
    assert.equal(await page.evaluate(() => window.testCamera.starts), 0, 'Wait for camera address')
    await page.evaluate(() => window.testTasks.cameraIp('192.168.1.20'))
    await camera.getByText('正在连接', { exact: true }).waitFor()
    assert.equal(await page.evaluate(() => window.testCamera.starts), 1)
    await page.evaluate(() => window.testCamera.emit())
    await camera.getByText('实时画面', { exact: true }).waitFor()
    await page.screenshot({ path: '/tmp/fanmao-navigation-camera.png' })
    const previewBox = await camera.boundingBox()
    const mapBox = await canvas.boundingBox()
    assert.ok(previewBox.x >= mapBox.x + mapBox.width, 'Camera beside the map')
    await camera.getByRole('button', { name: '停止预览', exact: true }).click()
    await camera.getByText('预览未开启', { exact: true }).waitFor()
    await page.evaluate(() => window.testTasks.nav({ canNavigate: false }))
    await page.waitForTimeout(100)
    assert.equal(
      await page.evaluate(() => window.testCamera.starts),
      1,
      'Manual stop stays stopped',
    )
    assert.equal(await page.evaluate(() => window.testTasks.cancels), 0)
    await camera.getByRole('button', { name: '开始预览', exact: true }).click()
    await page.evaluate(() => window.testCamera.emit())
    await camera.getByText('实时画面', { exact: true }).waitFor()
    await page.evaluate(() =>
      window.testCamera.update({ status: 'interrupted', message: '画面已中断' }),
    )
    await camera.getByText('画面已中断', { exact: true }).first().waitFor()
    assert.equal(
      await page.evaluate(() => window.testTasks.cancels),
      0,
      'Camera failure must not cancel navigation',
    )
    const stopsBeforeLeave = await page.evaluate(() => window.testCamera.stops)
    await page.evaluate(() => window.dispatchEvent(new Event('blur')))
    await page.getByRole('navigation').getByRole('button', { name: '工作台', exact: true }).click()
    assert.equal(await page.evaluate(() => window.testTasks.cancels), 0)
    assert.ok((await page.evaluate(() => window.testCamera.stops)) > stopsBeforeLeave)
    await page.getByRole('navigation').getByRole('button', { name: '任务中心' }).click()
    await camera.getByText('正在连接', { exact: true }).waitFor()
    assert.equal(
      await page.evaluate(() => window.testCamera.starts),
      3,
      'Return to active task auto-starts once',
    )
    await page.evaluate(() => window.testCamera.emit())
    await camera.getByText('实时画面', { exact: true }).waitFor()
    await page.getByRole('button', { name: '取消导航并停车', exact: true }).click()
    await page.getByText('正在停止', { exact: true }).first().waitFor()
    assert.equal(
      await page.getByRole('button', { name: '取消导航并停车', exact: true }).isDisabled(),
      true,
    )
    await page.evaluate(() =>
      window.testTasks.nav({
        task: null,
        canNavigate: true,
        history: [
          {
            id: 'done',
            name: '工作区',
            status: 'cancelled',
            startedAt: Date.now(),
            message: '用户取消导航',
          },
        ],
      }),
    )
    await page.getByRole('button', { name: '展开任务面板' }).click()
    await page.getByRole('cell', { name: '已取消', exact: true }).waitFor()
    await page.locator('.task-camera-disclosure > summary').click()
    await camera.getByRole('button', { name: '停止预览', exact: true }).click()
    await page.getByLabel('导航目标类型').selectOption('point')
    await page.getByRole('button', { name: '在地图选择目标与朝向' }).click()
    await gesture(0.7, 0.8, 0.4, 0)
    await page.getByLabel('目标x').waitFor()
    assert.ok(Math.abs(Number(await page.getByLabel('目标yaw').inputValue())) < 1)
    assert.ok(Math.abs(Number(await page.getByLabel('目标x').inputValue()) - 0.7) < 0.02)
    await page.getByLabel('导航超时秒数').fill('5')
    assert.equal(await start.isDisabled(), true)
    await page.getByLabel('导航超时秒数').fill('120')
    await start.click()
    await camera.getByText('正在连接', { exact: true }).waitFor()
    assert.equal(
      await page.evaluate(() => window.testCamera.starts),
      4,
      'A new task starts a new preview',
    )
    await page.evaluate(() => window.testCamera.emit())
    const final = await page.evaluate(() => window.testTasks.goals.at(-1))
    assert.equal(final.regionName, undefined)
    assert.equal(final.timeout, 120)
    assert.ok(Math.abs(final.target.x - 0.7) < 0.02)
    await page.evaluate(() => window.scrollTo(0, 0))
    await page.screenshot({ path: '/tmp/fanmao-task-center.png', fullPage: true })
    // Desktop chrome must stay anchored while pages and panel heights change.
    for (const viewport of [
      { width: 960, height: 680 },
      { width: 1440, height: 900 },
      { width: 1920, height: 1080 },
    ]) {
      await page.setViewportSize(viewport)
      const sidebar = page.getByRole('complementary', { name: '应用侧栏' })
      const anchor = await sidebar.boundingBox()
      for (const name of ['工作台', '设备与遥控', 'SLAM 建图', '区域管理', '任务中心']) {
        await page.getByRole('navigation').getByRole('button', { name, exact: true }).click()
        await page.getByRole('heading', { name, exact: true, level: 1 }).waitFor()
        await page.locator('.desktop-page').evaluateAll((elements) => {
          for (const element of elements) element.scrollTop = element.scrollHeight
        })
        assert.deepEqual(await sidebar.boundingBox(), anchor, `${name}: sidebar moved`)
        const dimensions = await page.evaluate(() => ({
          width: document.body.scrollWidth,
          height: document.body.scrollHeight,
        }))
        assert.deepEqual(dimensions, viewport, `${name}: document overflow`)
        const settings = await page
          .getByRole('button', { name: '应用设置', exact: true })
          .boundingBox()
        assert.ok(settings.y + settings.height <= viewport.height - 30)
        const footer = await page.getByLabel('设备状态栏').boundingBox()
        assert.equal(footer.y + footer.height, viewport.height)
      }
      await page.getByRole('img', { name: '任务导航地图' }).waitFor()
      await page.evaluate(() => window.testCamera.emit())
      await camera.getByText('实时画面', { exact: true }).waitFor()
      await page.getByRole('button', { name: '站点详情', exact: true }).click()
      const detailCamera = await camera.locator('.camera-screen').boundingBox()
      assert.ok(detailCamera.height >= 80, 'Opening execution details preserves the camera picture')
      await page.getByRole('button', { name: '收起详情', exact: false }).click()
      const video = await camera.boundingBox()
      assert.ok(video.height > 140 && video.y + video.height < viewport.height - 30)
      await page.locator('.task-inspector-controls').evaluate((element) => {
        element.scrollTop = element.scrollHeight
      })
      assert.deepEqual(await camera.boundingBox(), video, 'Inspector scroll must not move video')
      await page.screenshot({ path: `/tmp/fanmao-navigation-camera-${viewport.width}.png` })
      const map = await page.getByRole('img', { name: '任务导航地图' }).boundingBox()
      assert.ok(map.height >= 140 && map.width >= 300, 'Map remains usable at minimum size')
      await page.getByRole('button', { name: '展开任务面板' }).click()
      const expandedMap = await page.getByRole('img', { name: '任务导航地图' }).boundingBox()
      await page.getByRole('button', { name: '收起任务面板' }).click()
      const collapsedMap = await page.getByRole('img', { name: '任务导航地图' }).boundingBox()
      assert.ok(collapsedMap.height > expandedMap.height)
      const cancel = await page
        .getByRole('button', { name: '取消导航并停车', exact: true })
        .boundingBox()
      assert.ok(
        cancel.y + cancel.height < viewport.height - 30,
        'Cancel stays visible when collapsed',
      )
    }
    await page.evaluate(async () => {
      const task = (await window.desktop.getRobotState()).navigation.task
      window.testTasks.nav({
        task: { ...task, status: 'succeeded', distance: 0.0236, message: '已到达目标停车点' },
      })
    })
    await current.getByText('已到达目标停车点', { exact: true }).waitFor()
    assert.match(await current.innerText(), /到点偏差\s+0\.02 m/)
    assert.doesNotMatch(await current.innerText(), /剩余距离/)
    await page.screenshot({ path: '/tmp/fanmao-task-arrival.png', fullPage: true })
    assert.deepEqual(errors, [])
  } finally {
    if (browser) await browser.close()
    await new Promise((done) => server.close(done))
  }
})
