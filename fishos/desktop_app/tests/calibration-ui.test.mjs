// Fake DesktopApi only: never starts ROS or commands physical hardware.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { resolve, extname } from 'node:path'
import { test } from 'node:test'
import { chromium } from 'playwright'
test('calibration sampling, confirmed writes, restart, retest and interruption', async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const file = resolve(root, '.' + (req.url === '/' ? '/index.html' : req.url))
    if (!file.startsWith(root + '/')) return res.writeHead(403).end()
    try {
      const data = await readFile(file)
      res.setHeader(
        'Content-Type',
        { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(file)] ||
          'application/octet-stream',
      )
      res.end(data)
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
      state.navigation = { status: 'idle', mapPath: '', task: null, history: [] }
      window.desktop = {
        discoverDeviceAddresses: async () =>
          updateConfig({ discovering: true, discoveryMessage: '正在发现摄像头' }),
        getAppInfo: async () => ({ name: 'fanmao', version: '0.5.0', platform: 'linux' }),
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

      const params = {
        pid_kp: 0.5,
        pid_ki: 0.1,
        pid_kd: 0,
        pid_outlimit: 100,
        reducate_ration: 30,
        pulse_ration: 44,
        ...JSON.parse(
          localStorage.getItem('fixture-params') || '{"wheel_diameter":65,"wheel_distance":180}',
        ),
      }
      window.testRobot.writes = []
      window.desktop.readChassisParameter = async (key) => ({
        success: true,
        value: String(params[key]),
        key,
        message: '',
      })
      window.desktop.writeChassisParameter = async (key, value) => {
        window.testRobot.writes.push({ key, value })
        if (window.testRobot.writeError) throw new Error('模拟写入超时')
        params[key] = value
        localStorage.setItem('fixture-params', JSON.stringify(params))
        return { success: true, key, value: String(value), message: '' }
      }
      setInterval(() => update({}), 50)
    })
    await page.goto('http://127.0.0.1:' + server.address().port)
    const open = async () => {
      await page.getByRole('navigation').getByRole('button', { name: '运行诊断' }).click()
      await page.getByRole('tab', { name: '底盘标定' }).click()
    }
    await open()
    const begin = page.getByRole('button', { name: '开始采集', exact: true })
    const restart = page.getByRole('button', { name: '重新采集', exact: true })
    const measured = page.getByRole('spinbutton', { name: '实际测量值' })
    // Future-step write controls are folded until measurement. They must still
    // remain disabled after interruption, including when outside the AX tree.
    const write = page.getByRole('button', {
      name: '确认写入轮径',
      exact: true,
      includeHidden: true,
    })
    assert.equal(await measured.isDisabled(), true)
    assert.equal(await write.isDisabled(), true)
    assert.equal(await page.getByRole('button', { name: '确认写入轮径', exact: true }).count(), 0)
    await begin.click()
    const forward = page.getByRole('button', { name: '前进', exact: true })
    await forward.dispatchEvent('pointerdown', { pointerId: 1, isPrimary: true, button: 0 })
    await page.waitForTimeout(250)
    await forward.dispatchEvent('pointerup', { pointerId: 1, isPrimary: true, button: 0 })
    assert.ok(
      await page.evaluate(() => window.testRobot.drives.some((command) => command.linear === 0.05)),
    )
    const travel = async (origin, distance) => {
      for (let i = 1; i <= 10; i++) {
        await page.evaluate(
          ({ x }) => window.testRobot.update({ pose: { x, y: 0, yaw: 0, linear: 0, angular: 0 } }),
          { x: origin + (distance * i) / 10 },
        )
        await page.waitForTimeout(30)
      }
      await page.getByRole('button', { name: '结束采集', exact: true }).click()
      await measured.waitFor({ state: 'visible' })
      await page.waitForFunction(
        () => !document.querySelector('[aria-label="实际测量值"]').disabled,
      )
    }
    await travel(0, 1.05)
    await measured.fill('1')
    assert.equal(await write.isDisabled(), true)
    await page.screenshot({ path: '/tmp/fanmao-calibration-measurement.png' })
    await page.getByRole('button', { name: '保存测量结果', exact: true }).click()
    await page.getByRole('checkbox', { name: '我已确认测量值', exact: true }).check()
    await page.screenshot({ path: '/tmp/fanmao-calibration-v0.5.0.png' })
    await write.click()
    await page.getByRole('heading', { name: '等待重启复测', exact: true }).waitFor()
    assert.equal(await restart.isDisabled(), true)
    assert.deepEqual(await page.evaluate(() => window.testRobot.writes), [
      { key: 'wheel_diameter', value: 62 },
    ])
    await page.getByRole('checkbox', { name: '我已手动重启底盘' }).check()
    await page.getByRole('button', { name: '核实参数并确认重启' }).click()
    await restart.click()
    await travel(1.05, 1)
    await measured.fill('1')
    await page.getByRole('button', { name: '保存测量结果', exact: true }).click()
    await page
      .getByText(/复测误差：5.0% → 0.0%/)
      .waitFor({ timeout: 3000 })
      .catch(async (error) => {
        throw error
      })
    assert.ok(await page.getByText(/已复测/).count())
    await restart.click()
    await page.getByRole('tab', { name: '设备诊断' }).click()
    await page.getByRole('tab', { name: '底盘标定' }).click()
    await page.getByText('切换页面，本次采集中断', { exact: true }).first().waitFor()
    assert.equal(await write.isDisabled(), true)
    await restart.click()
    await page.evaluate(() =>
      window.testRobot.update({ odom: { fresh: false, valid: true, hz: 0, ageMs: 2000 } }),
    )
    await page.getByText('需要新鲜且有效的里程计', { exact: true }).first().waitFor()
    assert.equal(await restart.isDisabled(), true)
    await page.evaluate(() =>
      window.testRobot.update({ odom: { fresh: true, valid: true, hz: 20, ageMs: 10 } }),
    )
    await restart.click()
    await travel(2.05, 1.05)
    await measured.fill('1')
    await page.getByRole('button', { name: '保存测量结果', exact: true }).click()
    await page.getByRole('checkbox', { name: '我已确认测量值', exact: true }).check()
    await page.evaluate(() => {
      window.testRobot.writeError = true
    })
    await write.click()
    await page.getByRole('heading', { name: '写入结果待核实' }).waitFor()
    assert.equal(await restart.isDisabled(), true)
    await page.reload()
    await open()
    assert.equal(await restart.isDisabled(), true)
    await page.getByRole('button', { name: '核实参数并确认重启' }).click()
    await page.getByText(/回读仍为原值/).waitFor()
    assert.equal(await restart.isDisabled(), false)
    await page.evaluate(() => {
      window.testRobot.writeError = false
    })
    page.once('dialog', (dialog) => dialog.accept())
    await page.getByRole('button', { name: '恢复原参数', exact: true }).first().click()
    await page.getByRole('heading', { name: '等待重启复测', exact: true }).waitFor()
    assert.equal(await page.locator('.calibration-advanced').count(), 0)
    await page.getByRole('checkbox', { name: '我已手动重启底盘' }).check()
    await page.getByRole('button', { name: '核实参数并确认重启' }).click()
    assert.equal(await page.getByRole('button', { name: '恢复原参数', exact: true }).count(), 0)
    assert.equal(await page.evaluate(() => window.testRobot.writes.at(-1).value), 65)
    await restart.click()
    await page.evaluate(() => {
      window.dispatchEvent(new Event('blur'))
    })
    await page.getByText('窗口失焦，本次采集中断', { exact: true }).first().waitFor()
    assert.equal(await write.isDisabled(), true)
    await page.locator('.calibration-advanced > summary').click()
    const parameters = page.locator('.chassis-parameters')
    await parameters.getByRole('button', { name: '从底盘读取', exact: true }).click()
    await parameters.getByRole('heading', { name: '编码器', exact: true }).waitFor()
    const diameter = parameters.locator('.chassis-parameter-row').filter({
      has: page.getByRole('spinbutton', { name: '轮径', exact: true }),
    })
    assert.equal(await diameter.locator('.chassis-current-value strong').textContent(), '65 mm')
    const writesBeforeEdit = await page.evaluate(() => window.testRobot.writes.length)
    await diameter.getByRole('spinbutton', { name: '轮径', exact: true }).fill('66')
    // Editing a draft retains the authoritative readback and sends no write.
    assert.equal(await diameter.locator('.chassis-current-value strong').textContent(), '65 mm')
    assert.equal(
      await diameter.getByRole('spinbutton', { name: '轮径', exact: true }).inputValue(),
      '66',
    )
    assert.equal(await diameter.getByText('已修改 · 尚未写入', { exact: true }).isVisible(), true)
    assert.equal(await page.evaluate(() => window.testRobot.writes.length), writesBeforeEdit)
    await page.setViewportSize({ width: 960, height: 900 })
    assert.equal(
      await page.evaluate(() => document.documentElement.scrollWidth > innerWidth),
      false,
    )
    await page.screenshot({ path: '/tmp/fanmao-calibration-960.png', fullPage: true })
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
    await new Promise((done) => server.close(done))
  }
})
