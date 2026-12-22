import assert from 'node:assert/strict'
import { test } from 'node:test'
import { mkdtemp, mkdir, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createRequire } from 'node:module'
import { _electron } from 'playwright'
const require = createRequire(import.meta.url)
async function until(fn, timeout = 30000) {
  const deadline = Date.now() + timeout
  while (Date.now() < deadline) {
    if (await fn()) return
    await new Promise((r) => setTimeout(r, 100))
  }
  throw Error('Fleet state timeout')
}

test(
  'native fleet UI, real IPC, five simulated vehicles, relay completion and workflow editing',
  { timeout: 120000 },
  async () => {
    const dir = await mkdtemp(join(tmpdir(), 'fishos-fleet-native-'))
    const evidence = resolve(process.env.FLEET_UI_EVIDENCE_DIR || '../docs/reviews/fleet-0.9.0')
    await mkdir(evidence, { recursive: true })
    let app
    try {
      app = await _electron.launch({
        executablePath: require('electron'),
        args: ['.'],
        env: {
          ...process.env,
          ELECTRON_RENDERER_URL: '',
          XDG_CONFIG_HOME: join(dir, 'config'),
          XDG_DATA_HOME: join(dir, 'data'),
          XDG_CACHE_HOME: join(dir, 'cache'),
          FISHBOT_DESKTOP_WS: join(dir, 'no-robot'),
          FANMAO_MAPS_DIR: join(dir, 'maps'),
        },
      })
      const page = await app.firstWindow()
      await app.evaluate(({ BrowserWindow }) => {
        const w = BrowserWindow.getAllWindows()[0]
        w.setSize(1440, 1024)
        w.focus()
      })
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      assert.equal(
        (await page.evaluate(() => window.desktop.getAppInfo())).version,
        require('../package.json').version,
      )
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '车队与编排', exact: true })
        .click()
      await page.getByRole('tab', { name: '任务编排', exact: true }).click()
      assert.ok(await page.getByRole('button', { name: '新建流程', exact: true }).isDisabled())
      await page.getByRole('button', { name: '去车辆管理选择地图', exact: true }).click()
      await page.getByRole('heading', { name: '车辆管理', exact: true }).waitFor()
      await page.getByRole('tab', { name: '车队总览', exact: true }).click()
      await page.getByRole('button', { name: '进入模拟工作区' }).click()
      await page.getByRole('button', { name: '载入五车模拟场景' }).click()
      await page.waitForFunction(
        () => document.querySelectorAll('.fleet-vehicle-list > button').length === 5,
        {},
        { timeout: 5000 },
      )
      assert.equal(await page.locator('.fleet-map-canvas g[role=button]').count(), 5)
      await page.getByRole('button', { name: '创建订单', exact: true }).click()
      await page.getByRole('button', { name: '启动派单', exact: true }).click()
      await until(async () => {
        const s = await page.evaluate(() => window.desktop.getFleetState())
        return s.runs[0]?.status === 'running' && s.leases.length === 1
      }, 20000)
      const overview = await page.evaluate(() => {
        const content = document.querySelector('.fleet-content').getBoundingClientRect()
        const inView = (node) => {
          const r = node.getBoundingClientRect()
          return (
            r.top >= content.top &&
            r.bottom <= content.bottom + 1 &&
            r.left >= content.left &&
            r.right <= content.right + 1
          )
        }
        const svg = document.querySelector('.fleet-map-canvas')
        const box = svg.getBoundingClientRect(),
          view = svg.viewBox.baseVal
        const label = svg.querySelector('text')
        return {
          currentStepsVisible: [...document.querySelectorAll('.fleet-current-lane')].every(inView),
          fiveVehiclesVisible: [...document.querySelectorAll('.fleet-vehicle-list > button')].every(
            inView,
          ),
          messagesVisible: inView(document.querySelector('.fleet-execution-column .fleet-events')),
          mapLabelPixels:
            Number(label.getAttribute('font-size')) *
            Math.min(box.width / view.width, box.height / view.height),
        }
      })
      assert.ok(overview.currentStepsVisible, 'both current roles must fit the overview viewport')
      assert.ok(overview.fiveVehiclesVisible, 'all five vehicle states must be visible')
      assert.ok(overview.messagesVisible, 'coordination messages must be visible alongside the map')
      assert.ok(overview.mapLabelPixels >= 11.5, 'map labels must stay legible after SVG fitting')
      await page.screenshot({ path: join(evidence, '01-five-vehicle-relay.png') })
      await page.getByRole('button', { name: '暂停订单', exact: true }).click()
      await until(async () => {
        const s = await page.evaluate(() => window.desktop.getFleetState())
        return s.runs[0].status === 'paused' && s.runs[0].lanes.every((l) => l.phase !== 'stopping')
      })
      await page.getByRole('button', { name: '继续订单', exact: true }).click()
      await until(async () => {
        const s = await page.evaluate(() => window.desktop.getFleetState())
        if (s.runs[0].status === 'failed') throw Error(s.runs[0].message)
        return s.runs[0].status === 'succeeded'
      }, 45000)
      let state = await page.evaluate(() => window.desktop.getFleetState())
      assert.equal(state.leases.length, 0)
      assert.deepEqual(state.runs[0].signals, ['货物就绪', '中转已腾空'])
      await page.getByRole('tab', { name: '任务编排', exact: true }).click()
      const edit = page.getByRole('button', { name: '编辑流程', exact: true }).first()
      await edit.click()
      const editorBounds = () =>
        page.evaluate(() => {
          const dialog = document.querySelector('.fleet-editor')
          const body = dialog.querySelector('.fleet-editor-body')
          const footer = dialog.querySelector('footer').getBoundingClientRect()
          return {
            footerY: footer.y,
            footerVisible: footer.bottom <= innerHeight && footer.top >= 0,
            scrollable: body.scrollHeight > body.clientHeight,
          }
        })
      const atStart = await editorBounds()
      assert.ok(
        atStart.footerVisible && atStart.scrollable,
        'long editor must keep save controls visible',
      )
      await page.getByLabel('角色2步骤10名称', { exact: true }).click()
      const atEnd = await editorBounds()
      assert.equal(
        atEnd.footerY,
        atStart.footerY,
        'save controls must not move when the body scrolls',
      )
      await page.keyboard.press('Escape')
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      assert.ok(
        await edit.evaluate((node) => node === document.activeElement),
        'closing editor returns focus to its opening control',
      )
      await page.getByRole('button', { name: '新建流程', exact: true }).click()
      await page.getByRole('button', { name: '关闭流程编辑', exact: true }).focus()
      await page.keyboard.press('Shift+Tab')
      assert.equal(
        await page.evaluate(() => document.activeElement.textContent),
        '保存流程',
        'Shift+Tab remains in the modal',
      )
      await page.keyboard.press('Tab')
      assert.equal(
        await page.evaluate(() => document.activeElement.getAttribute('aria-label')),
        '关闭流程编辑',
        'Tab wraps within the modal',
      )
      await page.getByLabel('流程名称', { exact: true }).fill('人工装货测试')
      await page.getByLabel('添加步骤', { exact: true }).selectOption('confirm')
      await page.getByRole('button', { name: '保存流程', exact: true }).click()
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      await page.screenshot({ path: join(evidence, '02-workflow-plans.png') })
      state = await page.evaluate(() => window.desktop.getFleetState())
      const plan = state.plans.find((p) => p.name === '人工装货测试')
      assert.ok(plan)
      await page.getByRole('tab', { name: '车队总览', exact: true }).click()
      await page.getByLabel('选择下发流程', { exact: true }).selectOption(plan.id)
      await page.getByRole('button', { name: '创建订单', exact: true }).click()
      await page.getByRole('button', { name: '确认完成', exact: true }).click()
      await until(
        async () =>
          (await page.evaluate(() => window.desktop.getFleetState())).runs[0]?.status ===
          'succeeded',
      )
      await page.getByRole('tab', { name: '执行记录', exact: true }).click()
      await page.screenshot({ path: join(evidence, '03-order-history.png') })
      await page.getByLabel('筛选订单', { exact: true }).selectOption('active')
      await page.getByText('没有符合筛选条件的订单。', { exact: true }).waitFor()
      assert.equal(
        await page.locator('.fleet-timeline').count(),
        0,
        'filtered-out order details must not remain visible',
      )
      await page.getByLabel('筛选订单', { exact: true }).selectOption('all')
      await page.getByRole('tab', { name: '车辆管理', exact: true }).click()
      assert.equal(await page.locator('.fleet-management-row').count(), 5)
      await page.screenshot({ path: join(evidence, '04-vehicle-management.png') })
      await app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].setSize(960, 680))
      await page.getByRole('tab', { name: '车队总览', exact: true }).click()
      await page.screenshot({ path: join(evidence, '05-minimum-window.png') })
      assert.ok(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2),
        'page must not overflow horizontally',
      )
      const site = join(dir, 'maps', 'custom')
      await mkdir(site, { recursive: true })
      const mapPath = join(site, 'map.yaml')
      await writeFile(
        join(site, 'map.pgm'),
        'P5\n80 80\n255\n' + String.fromCharCode(254).repeat(6400),
        'latin1',
      )
      await writeFile(
        mapPath,
        'image: map.pgm\nresolution: 0.1\norigin: [10, 20, 0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n',
      )
      const realVehicle = {
        id: 'saved-real',
        name: '保留的实车',
        mode: 'real',
        domainId: 61,
        agentPort: 18200,
        lidarPort: 18201,
        robotIp: '192.168.2.21',
        lidarIp: '192.168.2.22',
        workspace: '/tmp/fishbot-real',
      }
      await page.getByRole('button', { name: '返回实车工作区', exact: true }).click()
      await page.getByRole('button', { name: '进入模拟工作区', exact: true }).waitFor()
      await app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].focus())
      await until(() =>
        app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].isFocused()),
      )
      await page.evaluate(
        (vehicle) => window.desktop.fleetCommand({ type: 'vehicle-save', vehicle }),
        realVehicle,
      )
      // Use the normal map picker IPC, substituting only the native dialog result.
      await app.evaluate(({ BrowserWindow, dialog }, file) => {
        BrowserWindow.getAllWindows()[0].focus()
        dialog.showOpenDialog = async () => ({ canceled: false, filePaths: [file] })
      }, mapPath)
      const realMap = await page.evaluate(() => window.desktop.chooseRegionMap())
      const saved = await page.evaluate(async (path) => {
        const doc = await window.desktop.loadRegions(path)
        return window.desktop.saveRegions({
          path: doc.path,
          mapRevision: doc.mapRevision,
          revision: doc.revision,
          regions: [
            {
              id: '自定义起点',
              name: '自定义起点',
              target: { x: 12, y: 22, yaw: 0 },
              polygon: [
                [11, 21],
                [13, 21],
                [13, 23],
                [11, 23],
              ],
            },
          ],
        })
      }, realMap)
      await page.getByRole('tab', { name: '车辆管理', exact: true }).click()
      await page.getByRole('button', { name: '刷新列表', exact: true }).click()
      const fleetMapSelect = page.getByRole('combobox', { name: '选择场地地图' })
      await fleetMapSelect.locator('option', { hasText: 'custom/map.yaml' }).waitFor({
        state: 'attached',
      })
      await fleetMapSelect.selectOption(saved.path)
      await until(async () => {
        const current = await page.evaluate(() => window.desktop.getFleetState())
        return current.map?.path === saved.path && current.stations[0]?.id === saved.regions[0].id
      }, 5000)
      assert.equal(await fleetMapSelect.inputValue(), saved.path)
      const x = page.getByLabel('X（米）', { exact: true })
      const y = page.getByLabel('Y（米）', { exact: true })
      const yaw = page.getByLabel('朝向（弧度）', { exact: true })
      assert.deepEqual(await Promise.all([x.inputValue(), y.inputValue(), yaw.inputValue()]), [
        '',
        '',
        '',
      ])
      await page.getByRole('button', { name: '在地图上选位', exact: true }).click()
      const fleetCanvas = page.locator('.fleet-localization .fleet-map-canvas')
      await fleetCanvas.scrollIntoViewIfNeeded()
      const [start, end] = await fleetCanvas.evaluate((svg) =>
        [
          [20, 60],
          [35, 50],
        ].map(([u, v]) => {
          const { x, y } = new DOMPoint(u, v).matrixTransform(svg.getScreenCTM())
          return [x, y]
        }),
      )
      await page.mouse.move(...start)
      await page.mouse.down()
      await page.mouse.move(...end)
      await page.mouse.up()
      assert.ok(Math.abs(Number(await x.inputValue()) - 12) < 0.06)
      assert.ok(Math.abs(Number(await y.inputValue()) - 22) < 0.06)
      assert.ok(Math.abs(Number(await yaw.inputValue()) - Math.atan2(10, 15)) < 0.04)
      assert.equal(
        await page.getByRole('button', { name: '启动定位并设置位姿' }).isDisabled(),
        true,
      )
      await page.getByRole('button', { name: '进入模拟工作区', exact: true }).click()
      await page.getByRole('button', { name: '返回实车工作区', exact: true }).waitFor()
      await page.evaluate(() => window.desktop.fleetCommand({ type: 'sim-disconnect-all' }))
      await page.getByRole('tab', { name: '车辆管理', exact: true }).click()
      await page.getByRole('button', { name: '导入模拟地图', exact: true }).click()
      await until(async () => {
        const current = await page.evaluate(() => window.desktop.getFleetState())
        return current.map?.path === saved.path && current.runtime.every((vehicle) => vehicle.ready)
      }, 5000)
      state = await page.evaluate(() => window.desktop.getFleetState())
      assert.equal(state.mode, 'simulated')
      assert.equal(state.vehicles.length, 5)
      assert.ok(state.runtime.every((vehicle) => vehicle.pose.x === 12 && vehicle.pose.y === 22))
      await page.getByRole('tab', { name: '任务编排', exact: true }).click()
      await page.getByRole('button', { name: '新建流程', exact: true }).click()
      assert.equal(await page.getByLabel('执行模式', { exact: true }).inputValue(), '模拟车辆')
      await page.getByLabel('添加步骤', { exact: true }).selectOption('navigate')
      assert.equal(
        await page.getByLabel('目标站点', { exact: true }).inputValue(),
        saved.regions[0].id,
      )
      await page.getByRole('button', { name: '保存流程', exact: true }).click()
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      await page.getByRole('tab', { name: '车队总览', exact: true }).click()
      await page.getByRole('button', { name: '创建订单', exact: true }).click()
      await page.getByRole('button', { name: '启动派单', exact: true }).click()
      await until(
        async () =>
          (await page.evaluate(() => window.desktop.getFleetState())).runs[0]?.status ===
          'succeeded',
        5000,
      )
      await page.getByRole('button', { name: '返回实车工作区', exact: true }).click()
      await page.getByRole('button', { name: '进入模拟工作区', exact: true }).waitFor()
      assert.deepEqual((await page.evaluate(() => window.desktop.getFleetState())).vehicles, [
        realVehicle,
      ])
      await page.evaluate(async (path) => {
        const { mapRevision, revision } = await window.desktop.loadRegions(path)
        await window.desktop.saveRegions({ path, mapRevision, revision, regions: [] })
        await window.desktop.chooseFleetMap(path)
      }, saved.path)
      await page.getByRole('tab', { name: '任务编排', exact: true }).click()
      await page.getByRole('button', { name: '新建流程', exact: true }).click()
      const addStep = page.getByRole('combobox', { name: '添加步骤', exact: true })
      assert.deepEqual(
        await addStep.evaluate((select) =>
          [...select.options].filter((option) => option.disabled).map((option) => option.value),
        ),
        ['navigate', 'acquire', 'release'],
      )
      for (const kind of ['wait', 'emit', 'await', 'confirm']) await addStep.selectOption(kind)
      await page.getByLabel('流程名称', { exact: true }).fill('单车交接')
      await page.getByRole('button', { name: '保存流程', exact: true }).click()
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      const real = await page.evaluate(() => window.desktop.getFleetState())
      assert.equal(real.mode, 'real')
      assert.equal(real.stations.length, 0)
      assert.deepEqual(
        real.plans[0].lanes[0].steps.map((s) => s.kind),
        ['wait', 'emit', 'await', 'confirm'],
      )
      assert.deepEqual(errors, [])
    } catch (error) {
      if (app) {
        const p = await app.firstWindow()
        console.log((await p.locator('body').innerText()).slice(0, 3500))
        console.log(JSON.stringify(await p.evaluate(() => window.desktop.getFleetState())))
        await p.screenshot({ path: join(evidence, 'failure.png') })
      }
      throw error
    } finally {
      await app?.close()
      await rm(dir, { recursive: true, force: true })
    }
  },
)
