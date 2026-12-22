// Exports never connect to a device; exercise native IPC and renderer feedback.
import assert from 'node:assert/strict'
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve, extname } from 'node:path'
import { createRequire } from 'node:module'
import { execFileSync } from 'node:child_process'
import { createServer } from 'node:http'
import { test } from 'node:test'
import { _electron, chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'
import { installCameraFixture } from './camera-fixture.mjs'

const require = createRequire(import.meta.url)
test(
  'native offline diagnostic/report export, cancellation and invalid task protection',
  { timeout: 90000 },
  async () => {
    const dir = await mkdtemp(join(tmpdir(), 'fanmao-exports-'))
    const tasks = join(dir, 'tasks.json')
    const incidents = join(dir, 'incidents.json')
    const task = {
      id: 'offline-task',
      name: '离线巡检',
      status: 'failed',
      stationResults: [],
      startedAt: 1000,
      endedAt: 2000,
      elapsed: 1,
      message: '无法通过',
    }
    await writeFile(tasks, JSON.stringify([task, { ...task, id: 'active', status: 'running' }]))
    await writeFile(incidents, JSON.stringify([{ id: 'fault-1', snapshot: { nearest: 0.1 } }]))
    let app
    try {
      app = await _electron.launch({
        executablePath: require('electron'),
        args: [resolve('.')],
        env: {
          ...process.env,
          XDG_CONFIG_HOME: join(dir, 'config'),
          FANMAO_TASKS_FILE: tasks,
          FANMAO_INCIDENTS_FILE: incidents,
          FANMAO_DATA_DIR: join(dir, 'data'),
          FISHBOT_DESKTOP_WS: join(dir, 'no-ros'),
        },
      })
      const page = await app.firstWindow()
      await page.waitForFunction(() => !!window.desktop)
      const diagnostic = join(dir, 'diagnostic.zip')
      await app.evaluate(({ dialog }, path) => {
        dialog.showSaveDialog = async () => ({ canceled: false, filePath: path })
      }, diagnostic)
      const result = await page.evaluate(() => window.desktop.exportDiagnosticBundle())
      assert.equal(result.path, diagnostic)
      const pack = JSON.parse(
        execFileSync('/usr/bin/python3', [
          '-c',
          'import json,sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); print(json.dumps({n:json.loads(z.read(n)) for n in ("manifest.json","incidents.json","environment.json")}))',
          diagnostic,
        ]).toString(),
      )
      assert.equal(pack['manifest.json'].kind, 'diagnostic')
      assert.equal(pack['incidents.json'][0].id, 'fault-1')
      assert.ok(pack['environment.json'].electron)
      const report = join(dir, 'report.zip')
      await app.evaluate(({ dialog }, path) => {
        dialog.showSaveDialog = async () => ({ canceled: false, filePath: path })
      }, report)
      const exported = await page.evaluate(() =>
        window.desktop.exportInspectionReport('offline-task'),
      )
      assert.equal(exported.path, report)
      const saved = await readFile(report)
      const content = JSON.parse(
        execFileSync('/usr/bin/python3', [
          '-c',
          'import json,sys,zipfile; print(zipfile.ZipFile(sys.argv[1]).read("report.json").decode())',
          report,
        ]).toString(),
      )
      assert.equal(content.task.status, 'failed')
      await assert.rejects(
        page.evaluate(() => window.desktop.exportInspectionReport('active')),
        /已结束/,
      )
      await assert.rejects(
        page.evaluate(() => window.desktop.exportInspectionReport('../unknown')),
        /已结束/,
      )
      assert.deepEqual(await readFile(report), saved)
      await app.evaluate(({ dialog }) => {
        dialog.showSaveDialog = async () => ({ canceled: true })
      })
      assert.equal(
        await page.evaluate(() => window.desktop.exportInspectionReport('offline-task')),
        null,
      )
      assert.deepEqual(await readFile(report), saved)
      await app.evaluate(({ dialog }, path) => {
        dialog.showSaveDialog = async () => {
          await new Promise((done) => setTimeout(done, 200))
          return { canceled: false, filePath: path }
        }
      }, diagnostic)
      const busy = await page.evaluate(async () => {
        const first = window.desktop.exportDiagnosticBundle()
        let message = ''
        try {
          await window.desktop.exportDiagnosticBundle()
        } catch (error) {
          message = error.message
        }
        await first
        return message
      })
      assert.match(busy, /正在导出/)
      assert.deepEqual(JSON.parse(await readFile(tasks, 'utf8'))[0], task)
    } finally {
      await app?.close()
      await rm(dir, { recursive: true, force: true })
    }
  },
)

test(
  'export buttons select terminal task and show success, cancel and error',
  { timeout: 90000 },
  async () => {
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
      await page.addInitScript(() => {
        window.exportCalls = []
        window.desktop.exportDiagnosticBundle = async () => ({
          path: '/tmp/诊断.zip',
          warnings: ['无历史快照'],
          files: 7,
        })
        window.desktop.exportInspectionReport = async (id) => {
          window.exportCalls.push(id)
          if (window.exportMode === 'error') throw new Error('保存目录不可写')
          if (window.exportMode === 'cancel') return null
          return { path: '/tmp/巡检.zip', warnings: ['照片缺失'], files: 3 }
        }
      })
      await page.goto(`http://127.0.0.1:${server.address().port}`)
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '运行诊断', exact: true })
        .click()
      await page.getByRole('button', { name: '导出诊断包', exact: true }).click()
      await page.getByRole('status').filter({ hasText: '诊断包已保存' }).waitFor()
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '任务中心', exact: true })
        .click()
      await page.evaluate(() =>
        window.testTasks.nav({
          history: [
            {
              id: 'completed',
              name: '测试巡检',
              status: 'failed',
              message: '失败',
              startedAt: 1000,
              endedAt: 2000,
              target: null,
              elapsed: 1,
              recoveries: 0,
              distance: 1,
              stationResults: [],
            },
            {
              id: 'running',
              name: '正在巡检',
              status: 'running',
              message: '进行中',
              startedAt: 1000,
            },
          ],
        }),
      )
      await page.getByRole('button', { name: '展开任务面板', exact: true }).click()
      const button = page.getByRole('button', { name: '导出巡检报告', exact: true })
      await button.waitFor()
      assert.equal(await button.count(), 1)
      await button.click()
      await page.getByRole('status').filter({ hasText: '巡检报告已保存' }).waitFor()
      assert.deepEqual(await page.evaluate(() => window.exportCalls), ['completed'])
      await page.evaluate(() => {
        window.exportMode = 'cancel'
      })
      await button.click()
      await page.waitForFunction(() => !document.body.textContent.includes('巡检报告已保存'))
      await page.evaluate(() => {
        window.exportMode = 'error'
      })
      await button.click()
      await page.getByRole('alert').filter({ hasText: '保存目录不可写' }).waitFor()
      assert.deepEqual(await page.evaluate(() => window.exportCalls), [
        'completed',
        'completed',
        'completed',
      ])
      await page.screenshot({ path: '/tmp/fanmao-report-export.png' })
      assert.deepEqual(errors, [])
    } finally {
      await browser?.close()
      await new Promise((done) => server.close(done))
    }
  },
)

test('exported HTML loads linked photos and prints as a standalone document', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'fanmao-report-print-'))
  let browser
  try {
    execFileSync(
      '/usr/bin/python3',
      [
        '-c',
        `
import io, os, sys
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from fanmao_inspection.upload import PhotoStore
from fanmao_inspection.export_bundle import export
root=Path(sys.argv[1]); os.environ['FANMAO_DATA_DIR']=str(root)
image=io.BytesIO(); Image.new('RGB',(640,480),(40,80,100)).save(image, format='JPEG')
PhotoStore().save('test:1:1', image.getvalue(), dict(taskId='test', cycle=1, index=1, capturedAt=1791150000000, robotPose=dict(x=.2,y=.3,yaw=0)))
task=dict(id='test', name='办公室巡检', status='succeeded', mapPath='/maps/办公室/map.yaml', startedAt=1791150000000, endedAt=1791150060000, elapsed=60, distance=.03, recoveries=1, routeRepeat=1, message='已完成', stations=[dict(name='门口',target=dict(x=.2,y=.3,yaw=0),dwell=2,capture=True)], stationResults=[dict(cycle=1,index=1,name='门口',outcome='succeeded',elapsed=60,endedAt=1791150060000,message='已保存照片',photo=dict(id='test:1:1'))])
export(dict(method='report', taskId='test', task=task, destination=str(root/'report.zip')))
with ZipFile(root/'report.zip') as archive: archive.extractall(root/'unpacked')
`,
        dir,
      ],
      { env: { ...process.env, PYTHONPATH: resolve('../robot_ws/src/fanmao_inspection') } },
    )
    browser = await chromium.launch({
      headless: true,
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH || undefined,
    })
    const page = await browser.newPage({ viewport: { width: 1300, height: 1100 } })
    await page.goto(`file://${join(dir, 'unpacked/report.html')}`)
    assert.match(await page.title(), /办公室巡检/)
    assert.ok(
      await page.locator('img').evaluate((image) => image.complete && image.naturalWidth === 640),
    )
    await page.getByRole('cell', { name: '门口', exact: true }).first().waitFor()
    await page.screenshot({ path: '/tmp/fanmao-inspection-report-preview.png', fullPage: true })
    const pdf = await page.pdf({ format: 'A4', printBackground: true })
    assert.ok(pdf.byteLength > 1000)
  } finally {
    await browser?.close()
    await rm(dir, { recursive: true, force: true })
  }
})
