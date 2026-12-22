// Browser-only fake DesktopApi: these tests never load ROS or publish to hardware.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
import { installCameraFixture } from './camera-fixture.mjs'

test('hold/release, keyboard, blur, page change and device failure', async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const path = resolve(root, `.${req.url === '/' ? '/index.html' : req.url}`)
    if (!path.startsWith(root + '/')) {
      res.writeHead(403).end()
      return
    }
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
    const page = await browser.newPage({ viewport: { width: 1280, height: 1000 } })
    const errors = []
    page.on('pageerror', (error) => errors.push(error.message))
    await page.addInitScript(() => {
      let state = {
        bridge: 'ready',
        connected: true,
        config: {
          workspace: '/tmp/synthetic',
          robotIp: '127.0.0.1',
          localIp: '127.0.0.1',
          lidarIp: '192.168.1.11',
          lidarIpSource: 'connection',
          cameraIp: '',
          cameraIpSource: 'unknown',
          discovering: false,
          discoveryMessage: '',
          agentPort: 18888,
          domainId: 187,
        },
        odom: { fresh: true, valid: true, ageMs: 10, hz: 20 },
        scan: { fresh: true, valid: true, ageMs: 20, hz: 10 },
        pose: { x: 0, y: 0, yaw: 0, linear: 0, angular: 0 },
        nearest: 1,
        armed: false,
        canArm: true,
        blockReason: '',
        stopReason: '',
        command: { linear: 0, angular: 0 },
        services: { agent: 'external', lidar: 'external' },
        limits: { linear: 0.1, angular: 0.4, clearance: 0.1 },
        logs: [],
        mapping: {
          status: 'idle',
          error: '',
          unsaved: false,
          saving: false,
          hasMap: false,
          mapFresh: false,
          mapAgeMs: null,
          pose: null,
          mapsDirectory: '/tmp/maps',
          lastSaved: null,
          startBlockReason: '',
        },
      }
      const listeners = new Set()
      const mapListeners = new Set()
      let map = null
      const update = (patch) => {
        state = { ...state, ...patch }
        listeners.forEach((fn) => fn(state))
      }
      const updateMapping = (patch) => update({ mapping: { ...state.mapping, ...patch } })
      const setMap = (frame) => {
        map = frame
        mapListeners.forEach((fn) => fn(frame))
      }
      const updateConfig = (patch) => update({ config: { ...state.config, ...patch } })
      window.testRobot = {
        drives: [],
        stops: 0,
        update,
        updateConfig,
        updateMapping,
        setMap,
        starts: [],
      }
      window.desktop = {
        discoverDeviceAddresses: async () =>
          updateConfig({ discovering: true, discoveryMessage: '正在发现摄像头' }),
        getAppInfo: async () => ({ name: 'fanmao', version: 'test', platform: 'linux' }),
        getRobotState: async () => state,
        onRobotState: (fn) => {
          listeners.add(fn)
          return () => listeners.delete(fn)
        },
        connectRobot: async () => update({ connected: true }),
        disconnectRobot: async () => update({ connected: false }),
        armTeleop: async () => {
          update({ armed: true })
          return 'a'.repeat(32)
        },
        drive: (command) => window.testRobot.drives.push(command),
        stopRobot: async () => {
          window.testRobot.stops++
          if (window.testRobot.stopError) throw new Error(window.testRobot.stopError)
          if (window.testRobot.delayStop) {
            await new Promise((resolve) => {
              window.testRobot.confirmStop = resolve
            })
          }
          update({ armed: false })
        },
        getMap: async () => map,
        onMap: (fn) => {
          mapListeners.add(fn)
          return () => mapListeners.delete(fn)
        },
        startMapping: async (discard) => {
          window.testRobot.starts.push(discard)
          setMap(null)
          updateMapping({ status: 'starting', hasMap: false, unsaved: false })
        },
        stopMapping: async () => updateMapping({ status: 'stopped', mapFresh: false, pose: null }),
        saveMap: async (name) => {
          if (name === 'duplicate') throw new Error('同名地图已存在，请使用新名称')
          updateMapping({
            unsaved: false,
            lastSaved: { name, savedAt: '2026-09-30', path: `/tmp/maps/${name}/map.yaml` },
          })
        },
        openMapsFolder: async () => {},
      }
    })
    await page.addInitScript(installCameraFixture)
    await page.goto(`http://127.0.0.1:${server.address().port}`)
    await page.getByRole('navigation').getByRole('button', { name: '设备与遥控' }).click()
    await page.getByText('电池未上报', { exact: true }).waitFor()
    const setBattery = async (patch) =>
      page.evaluate((patch) => {
        window.testRobot.update({
          battery: {
            status: 'live',
            voltage: 12.3,
            percentage: null,
            powerStatus: 2,
            low: false,
            topic: '/battery_state',
            ageMs: 20,
            ...patch,
          },
        })
      }, patch)
    await setBattery({})
    await page.getByText('电池 12.30 V', { exact: true }).waitFor()
    assert.match(await page.locator('.battery-indicator').getAttribute('title'), /百分比未知/)
    await setBattery({ percentage: 0.15 })
    await page.getByText('电池 约15% · 12.30 V', { exact: true }).waitFor()
    assert.equal(await page.locator('.battery-indicator.is-low').count(), 0)
    await setBattery({ percentage: 0.15, low: true })
    await page.getByText('电池 约15% · 12.30 V · 电量偏低', { exact: true }).waitFor()
    assert.equal(await page.locator('.battery-indicator.is-low').count(), 1)
    assert.match(
      await page.locator('.battery-indicator').getAttribute('title'),
      /提示不限制遥控或导航/,
    )
    await page.screenshot({ path: '/tmp/fanmao-battery-v2-low.png' })
    await setBattery({ percentage: 0.5, powerStatus: 1, low: true })
    await page.getByText('电池 约50% · 12.30 V · 充电中', { exact: true }).waitFor()
    assert.equal(await page.locator('.battery-indicator.is-low').count(), 0)
    for (const [status, label] of [
      ['stale', '电池数据过期'],
      ['absent', '未检测到电池'],
      ['invalid', '电池数据无效'],
      ['ambiguous', '电池来源待确认'],
    ]) {
      await setBattery({ status })
      await page.getByText(label, { exact: true }).waitFor()
      assert.doesNotMatch(await page.locator('.battery-indicator').textContent(), /12.30/)
    }
    await setBattery({ percentage: 0.65 })
    await page.evaluate(() => window.testRobot.update({ bridge: 'error' }))
    await page.getByText('电池 —', { exact: true }).waitFor()
    await page.evaluate(() => window.testRobot.update({ bridge: 'ready' }))
    const observation = page.getByRole('group', { name: '观察模式' })
    assert.equal(
      await observation
        .getByRole('button', { name: '分屏', exact: true })
        .getAttribute('aria-pressed'),
      'true',
    )
    const setScan = () =>
      page.evaluate(() =>
        window.testRobot.update({
          scanView: {
            stampMs: Date.now(),
            points: [
              [1, 0, false],
              [0, 0.5, false],
              [-0.4, 0, true],
            ],
            nearestIndex: 1,
          },
        }),
      )
    await setScan()
    await page.getByText('实时 · 10.0 Hz', { exact: true }).waitFor()
    const radar = page.getByRole('region', { name: '雷达扫描预览' })
    for (const viewport of [
      { width: 1280, height: 895 },
      { width: 1811, height: 1148 },
    ]) {
      await page.setViewportSize(viewport)
      await setScan()
      await page.waitForTimeout(100)
      const videoBox = await page.getByRole('region', { name: '摄像头预览' }).boundingBox()
      const radarBox = await radar.boundingBox()
      assert.ok(radarBox.height > 150 && radarBox.width > 250)
      assert.ok(radarBox.x >= videoBox.x + videoBox.width)
      assert.ok(Math.abs(radarBox.y - videoBox.y) < 1)
      const controlBox = await page.getByRole('region', { name: '遥控台' }).boundingBox()
      assert.ok(controlBox.y >= radarBox.y + radarBox.height)
      await page.screenshot({ path: `/tmp/fanmao-lidar-split-${viewport.width}.png` })
    }
    await observation.getByRole('button', { name: '雷达', exact: true }).click()
    assert.equal(await page.getByRole('region', { name: '摄像头预览' }).count(), 0)
    await setScan()
    const scanCanvas = page.getByLabel('二维雷达扫描点图，前方朝上')
    const box = await scanCanvas.boundingBox()
    const scale = (Math.min(box.width, box.height) - 44) / 4
    await scanCanvas.click({ position: { x: box.width / 2 - 0.5 * scale, y: box.height / 2 } })
    await page.getByText('点选快照 0.50 m · 90.0°', { exact: true }).waitFor()
    await page.getByLabel('雷达显示半径').selectOption('0.5')
    await page.getByRole('button', { name: '复位雷达视图' }).click()
    assert.equal(await page.getByLabel('雷达显示半径').inputValue(), '2')
    await page.getByText('数据已过期', { exact: true }).waitFor()
    await observation.getByRole('button', { name: '视频', exact: true }).click()
    assert.equal(await radar.count(), 0)
    await page.setViewportSize({ width: 1280, height: 1000 })
    await page.evaluate(() =>
      window.testRobot.update({
        nearest: 0.4,
        scanFilter: { enabled: true, ignoredPoints: 1, rawNearest: 0.168 },
      }),
    )
    const filterLabel = page.getByText('摄像头自身回波过滤已启用', { exact: true })
    await filterLabel.waitFor()
    assert.match(await filterLabel.getAttribute('title'), /过滤 1 点，原始最近回波 0.17 m/)
    await page.getByText('连接详情 · IP 与服务', { exact: true }).click()
    const connectionDetails = page.getByRole('dialog', { name: '连接详情', exact: true })
    await connectionDetails.waitFor()
    const connectionCard = await page.locator('.device-connection').boundingBox()
    assert.ok(
      (await connectionDetails.boundingBox()).y >= connectionCard.y + connectionCard.height,
      'Connection details do not cover connection and discovery actions',
    )
    await page.getByText('小车 IP（配置记录）', { exact: true }).waitFor()
    await page.getByText('雷达 IP（当前连接）', { exact: true }).waitFor()
    await page.getByText('192.168.1.11', { exact: true }).waitFor()
    await page.getByRole('button', { name: '重新发现 IP', exact: true }).click()
    await page.getByRole('status').getByText('正在发现摄像头', { exact: true }).waitFor()
    assert.equal(
      await page.getByRole('button', { name: '正在发现 IP…', exact: true }).isDisabled(),
      true,
    )
    await page.evaluate(() =>
      window.testRobot.updateConfig({
        discovering: false,
        robotIp: '192.168.1.25',
        robotIpSource: 'discovery',
        robotDiscoveryMessage: '已从底盘通信报文发现小车 IP',
        cameraIp: '192.168.1.20',
        cameraIpSource: 'discovery',
        discoveryMessage: '已自动发现摄像头 IP',
      }),
    )
    await page.getByText('摄像头 IP（最近发现）', { exact: true }).waitFor()
    await page.getByText('小车 IP（最近发现）', { exact: true }).waitFor()
    await page.getByText('192.168.1.25', { exact: true }).waitFor()
    await page.getByText('已从底盘通信报文发现小车 IP', { exact: true }).waitFor()
    await page.getByText('192.168.1.20', { exact: true }).first().waitFor()
    await page.getByText('连接详情 · IP 与服务', { exact: true }).click()
    await page.getByRole('button', { name: '开始预览', exact: true }).click()
    await page.getByText('正在连接', { exact: true }).waitFor()
    await page.evaluate(() => window.testCamera.emit())
    await page.getByText('实时画面', { exact: true }).waitFor()
    await page.getByRole('button', { name: '放大画面', exact: true }).click()
    assert.equal(
      await page.getByRole('button', { name: '停止 / 空格', exact: true }).isVisible(),
      true,
    )
    await page.getByRole('button', { name: '还原操作区', exact: true }).click()
    await page.evaluate(() =>
      window.testCamera.update({ status: 'interrupted', message: '画面已中断，请重连' }),
    )
    await page.getByRole('status').getByText('画面已中断', { exact: true }).waitFor()
    await page.getByRole('button', { name: '重连', exact: true }).click()
    await page.evaluate(() => window.testCamera.emit())
    await page.getByText('实时画面', { exact: true }).waitFor()
    await page.screenshot({ path: '/tmp/fanmao-device-addresses.png', fullPage: true })
    const arm = async () => {
      await page.getByRole('button', { name: '启用遥控', exact: true }).click()
      await page.getByRole('button', { name: '已启用，请按住方向按钮' }).waitFor()
    }
    const last = async (linear, angular) =>
      page.waitForFunction(
        ([x, z]) => {
          const last = window.testRobot.drives.at(-1)
          return last && last.linear === x && last.angular === z
        },
        [linear, angular],
      )
    await arm()
    for (const [label, x, z] of [
      ['前进', 0.05, 0],
      ['后退', -0.05, 0],
      ['左转', 0, 0.3],
      ['右转', 0, -0.3],
    ]) {
      const button = page.getByRole('button', { name: label, exact: true })
      await button.scrollIntoViewIfNeeded()
      const box = await button.boundingBox()
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2)
      await page.mouse.down()
      await last(x, z)
      await page.mouse.move(900, 50)
      await page.mouse.up()
      await last(0, 0)
    }
    await page.getByRole('checkbox').check()
    // Move focus out of the checkbox; keyboard controls intentionally ignore inputs.
    await page.getByRole('heading', { name: '按住移动 · 松开停车' }).click()
    await page.keyboard.down('w')
    await last(0.05, 0)
    await page.keyboard.up('w')
    await last(0, 0)
    await page.keyboard.down('ArrowLeft')
    await last(0, 0.3)
    await page.keyboard.press('Space')
    await page.getByRole('button', { name: '启用遥控', exact: true }).waitFor()
    await page.keyboard.up('ArrowLeft')

    await arm()
    const stops = await page.evaluate(() => window.testRobot.stops)
    await page.evaluate(() => window.dispatchEvent(new Event('blur')))
    await page.waitForFunction((count) => window.testRobot.stops > count, stops)
    assert.equal(await page.getByRole('button', { name: '前进', exact: true }).isDisabled(), true)

    await arm()
    await page.getByRole('navigation').getByRole('button', { name: 'SLAM 建图' }).click()
    await page.getByRole('navigation').getByRole('button', { name: '设备与遥控' }).click()
    assert.equal(await page.getByRole('button', { name: '前进', exact: true }).isDisabled(), true)

    await arm()
    await page.evaluate(() =>
      window.testRobot.update({
        armed: false,
        canArm: false,
        blockReason: '雷达数据过期',
        scan: { fresh: false, valid: false, ageMs: 700, hz: 0 },
      }),
    )
    const reasonTrigger = page.getByRole('button', { name: '查看遥控受限原因' })
    await reasonTrigger.waitFor()
    assert.equal(await page.getByRole('tooltip').count(), 0)
    await reasonTrigger.hover()
    await page.getByRole('tooltip').getByText('雷达数据过期').waitFor()
    await page.getByRole('tooltip').hover()
    assert.equal(await page.getByRole('tooltip').isVisible(), true)
    await page.screenshot({ path: '/tmp/fanmao-lock-tooltip.png' })
    await page.mouse.move(200, 100)
    await page.getByRole('tooltip').waitFor({ state: 'hidden' })
    await reasonTrigger.focus()
    await page.getByRole('tooltip').waitFor()
    await page.keyboard.press('Escape')
    await page.getByRole('tooltip').waitFor({ state: 'hidden' })
    assert.equal(
      await page.getByRole('button', { name: '启用遥控', exact: true }).isDisabled(),
      true,
    )
    await page.getByRole('navigation').getByRole('button', { name: 'SLAM 建图' }).click()
    await page.getByRole('button', { name: '开始建图', exact: true }).click()
    await page.getByRole('heading', { name: '正在等待第一帧地图' }).waitFor()
    assert.equal(
      await page.getByRole('button', { name: '保存地图', exact: true }).isDisabled(),
      true,
    )
    await page.evaluate(() => {
      const image = document.createElement('canvas')
      image.width = 100
      image.height = 80
      const ctx = image.getContext('2d')
      ctx.fillStyle = '#fefefe'
      ctx.fillRect(0, 0, 100, 80)
      ctx.fillStyle = '#000'
      ctx.fillRect(0, 0, 50, 40)
      window.testRobot.setMap({
        revision: 1,
        contentId: 'test',
        width: 100,
        height: 80,
        resolution: 0.05,
        origin: { x: -2.5, y: -2, yaw: 0 },
        image: image.toDataURL(),
      })
      window.testRobot.update({
        canArm: true,
        blockReason: '',
        scan: { fresh: true, valid: true, ageMs: 10, hz: 10 },
      })
      window.testRobot.updateMapping({
        status: 'running',
        hasMap: true,
        mapFresh: true,
        unsaved: true,
        pose: { x: 0.5, y: 0, yaw: 0 },
      })
    })
    // Header stop remains clickable while already locked, and acknowledges the action.
    const headerStop = page
      .getByRole('banner')
      .getByRole('button', { name: '停止遥控', exact: true })
    let stopCount = await page.evaluate(() => window.testRobot.stops)
    await headerStop.click()
    await page.getByRole('status').getByText('后台已确认遥控锁定。SLAM 建图仍在继续。').waitFor()
    assert.ok(await page.evaluate((count) => window.testRobot.stops > count, stopCount))
    await page.getByRole('button', { name: '关闭停止操作提示' }).click()

    // Stop an active mapping teleop session without stopping SLAM.
    await page.getByRole('button', { name: '启用建图遥控', exact: true }).click()
    await page.getByRole('button', { name: '遥控已启用', exact: true }).waitFor()
    await page.getByRole('checkbox', { name: 'WASD / 方向键控制' }).check()
    await page.getByRole('heading', { name: '建图遥控', exact: true }).click()
    await page.keyboard.down('w')
    await last(0.05, 0)
    stopCount = await page.evaluate(() => window.testRobot.stops)
    await headerStop.click()
    await page.getByRole('status').getByText('后台已确认遥控锁定。SLAM 建图仍在继续。').waitFor()
    await page.getByRole('button', { name: '启用建图遥控', exact: true }).waitFor()
    assert.equal(await page.getByRole('button', { name: '前进', exact: true }).isDisabled(), true)
    assert.ok(await page.evaluate((count) => window.testRobot.stops > count, stopCount))
    await page.keyboard.up('w')
    await page.getByText('建图中', { exact: true }).waitFor()
    await page.getByRole('button', { name: '关闭停止操作提示' }).click()

    // Do not report success before the backend reply; failures remain visible.
    await page.evaluate(() => (window.testRobot.delayStop = true))
    await headerStop.click()
    await page.getByRole('status').getByText('正在请求停止遥控…').waitFor()
    assert.equal(await headerStop.isEnabled(), true)
    await page.evaluate(() => {
      window.testRobot.delayStop = false
      window.testRobot.confirmStop()
    })
    await page.getByRole('status').getByText('后台已确认遥控锁定。SLAM 建图仍在继续。').waitFor()
    await page.evaluate(() => (window.testRobot.stopError = '设备服务通信中断'))
    await headerStop.click()
    await page
      .getByRole('alert')
      .getByText('停止遥控未确认：设备服务通信中断。请检查小车状态。')
      .waitFor()
    await page.evaluate(() => (window.testRobot.stopError = ''))
    await headerStop.click()
    await page.getByRole('status').getByText('后台已确认遥控锁定。SLAM 建图仍在继续。').waitFor()
    await page.getByRole('button', { name: '关闭停止操作提示' }).click()

    const canvas = page.getByRole('img', { name: '实时 SLAM 地图' })
    await canvas.waitFor()
    // Asymmetric image catches a vertical flip or mismatched origin transform.
    await page.waitForFunction(() => {
      const c = document.querySelector('canvas'),
        ctx = c?.getContext('2d')
      return (
        ctx &&
        ctx.getImageData(c.width / 2 - 40, c.height / 2 - 40, 1, 1).data[0] === 0 &&
        ctx.getImageData(c.width / 2 - 40, c.height / 2 + 40, 1, 1).data[0] === 254
      )
    })
    const original = await canvas.evaluate((c) => c.toDataURL())
    await page.getByRole('button', { name: '放大地图', exact: true }).click()
    await page.waitForFunction(
      (before) => document.querySelector('canvas').toDataURL() !== before,
      original,
    )
    await page.getByRole('button', { name: '适应地图', exact: true }).click()
    await page.getByRole('button', { name: '居中小车', exact: true }).click()
    await page.getByLabel('地图名称', { exact: true }).fill('duplicate')
    await page.getByRole('button', { name: '保存地图', exact: true }).click()
    await page.getByRole('alert').getByText('同名地图已存在，请使用新名称').waitFor()
    await page.getByLabel('地图名称', { exact: true }).fill('办公室')
    await page.getByRole('button', { name: '保存地图', exact: true }).click()
    await page.getByRole('status').getByText('已保存「办公室」', { exact: false }).waitFor()
    await page.evaluate(() =>
      window.testRobot.updateMapping({ mapFresh: false, pose: null, unsaved: true }),
    )
    // The fixture emits state synchronously, but React commits it asynchronously.
    // Wait for the new UI state before inspecting the stale-map controls.
    await page.waitForFunction(
      () => document.querySelector('button[aria-label="居中小车"]')?.disabled === true,
    )
    assert.equal(
      await page.getByRole('button', { name: '居中小车', exact: true }).isDisabled(),
      true,
    )
    assert.equal(
      await page.getByRole('button', { name: '保存地图', exact: true }).isDisabled(),
      true,
    )
    await page.getByRole('button', { name: '结束建图', exact: true }).click()
    await page.getByText('当前显示最后快照，非实时地图。').waitFor()
    assert.equal(
      await page.getByRole('button', { name: '保存地图', exact: true }).isEnabled(),
      true,
    )
    await page.getByRole('button', { name: '新建地图', exact: true }).click()
    await page.getByRole('alertdialog').waitFor()
    await page.getByRole('button', { name: '返回保存', exact: true }).click()
    assert.deepEqual(await page.evaluate(() => window.testRobot.starts), [false])
    await page.getByRole('button', { name: '新建地图', exact: true }).click()
    await page.getByRole('button', { name: '放弃并新建', exact: true }).click()
    assert.deepEqual(await page.evaluate(() => window.testRobot.starts), [false, true])
    assert.deepEqual(errors, [])
  } finally {
    if (browser) await browser.close()
    await new Promise((done) => server.close(done))
  }
})
