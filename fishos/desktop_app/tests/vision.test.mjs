import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createServer } from 'node:http'
import { mkdtemp, mkdir, readFile, writeFile, rm, symlink } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { resolve, join, extname } from 'node:path'
import { createRequire } from 'node:module'
import { chromium } from 'playwright'
import ts from 'typescript'
import { installTaskFixture } from './task-fixture.mjs'
import { installCameraFixture } from './camera-fixture.mjs'
const wait = (ms) => new Promise((r) => setTimeout(r, ms))
async function until(fn) {
  for (let i = 0; i < 150; i++) {
    if (fn()) return
    await wait(20)
  }
  assert.ok(fn(), 'state timeout')
}

test('vision shares owners, ignores stopped-process results and clears stale frames', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'fanmao-vision-test-'))
  let vision
  try {
    for (const sub of ['main', 'shared', 'tools', 'vision-runtime/bin'])
      await mkdir(join(dir, sub), { recursive: true })
    for (const file of ['main/vision-service.ts', 'shared/vision.ts'])
      await writeFile(
        join(dir, file.replace('.ts', '.js')),
        ts.transpileModule(await readFile(join('src', file), 'utf8'), {
          compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
        }).outputText,
      )
    await symlink('/usr/bin/python3', join(dir, 'vision-runtime/bin/python'))
    await writeFile(
      join(dir, 'tools/vision-worker.py'),
      `import json,time\nprint(json.dumps({'type':'frame','device':'CPU','model':'YOLO26n','sequence':1,'image':'data:image/jpeg;base64,aA==','width':640,'height':480,'receivedAt':time.time()*1000,'latency':5,'detections':[]}),flush=True)\ntime.sleep(20)\n`,
    )
    const { VisionService } = createRequire(import.meta.url)(join(dir, 'main/vision-service.js'))
    vision = new VisionService(dir, dir, () => {})
    assert.throws(() => vision.start('preview', '127.0.0.1'), /摄像头/)
    vision.start('preview', '192.168.1.8', 'cpu')
    await until(() => vision.state.status === 'live')
    assert.equal(vision.state.model, 'YOLO26n')
    vision.start('patrol', '192.168.1.8', 'cpu')
    assert.throws(() => vision.start('other', '192.168.1.9', 'cpu'), /会话/)
    vision.stop('preview')
    assert.equal(vision.state.status, 'live')
    await until(() => vision.state.status === 'error')
    assert.equal(vision.state.frame, null)
    assert.match(vision.state.message, /中断/)
    vision.start('preview', '192.168.1.8', 'cpu')
    vision.stop()
    await wait(150)
    assert.equal(vision.state.status, 'idle')
    assert.equal(vision.state.frame, null)
  } finally {
    vision?.stop()
    await rm(dir, { recursive: true, force: true })
  }
})
function installVisionFixture() {
  window.testTasks.cameraIp('192.168.1.8')
  let state = { status: 'idle', message: '', device: '', fps: 0, frame: null }
  const listeners = new Set()
  const update = () => listeners.forEach((f) => f(structuredClone(state)))
  const canvas = document.createElement('canvas')
  canvas.width = 640
  canvas.height = 480
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#607e83'
  ctx.fillRect(0, 0, 640, 480)
  Object.assign(window.desktop, {
    getVisionState: async () => structuredClone(state),
    onVisionState: (f) => {
      listeners.add(f)
      return () => listeners.delete(f)
    },
    startVision: async () => {
      state = {
        status: 'live',
        message: '',
        device: 'GPU',
        model: 'YOLO26s',
        fps: 8,
        frame: {
          sequence: 1,
          image: canvas.toDataURL('image/jpeg'),
          width: 640,
          height: 480,
          receivedAt: Date.now(),
          latency: 70,
          detections: [
            { id: 0, label: '椅子', score: 0.86, box: [0.2, 0.3, 0.25, 0.45] },
            { id: 1, label: '人', score: 0.72, box: [0.6, 0.2, 0.2, 0.65] },
          ],
        },
      }
      update()
    },
    stopVision: async () => {
      state = { ...state, status: 'idle', frame: null }
      update()
    },
  })
  window.testVision = {
    stale: () => {
      state.frame.receivedAt = Date.now() - 5000
      update()
    },
    refresh: () => {
      state.frame.receivedAt = Date.now()
      update()
    },
  }
}
test('task observation views, exact-frame boxes, filtering, selection and stale clearing', async () => {
  const root = resolve('out/renderer')
  const server = createServer(async (req, res) => {
    const p = resolve(root, `.${req.url === '/' ? '/index.html' : req.url}`)
    if (!p.startsWith(root + '/')) return res.writeHead(403).end()
    try {
      res.setHeader(
        'Content-Type',
        { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(p)] ??
          'application/octet-stream',
      )
      res.end(await readFile(p))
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
    await p.addInitScript(installVisionFixture)
    await p.goto(`http://127.0.0.1:${server.address().port}`)
    await p.getByRole('button', { name: '任务中心', exact: true }).click()
    await p.getByRole('button', { name: '双屏观察', exact: true }).click()
    await p.getByRole('button', { name: '开启物体识别', exact: true }).click()
    await p.locator('.vision-box').first().waitFor()
    assert.equal(await p.locator('.vision-box').count(), 2)
    await p.locator('.vision-result-list button').first().click()
    assert.equal(await p.locator('.vision-box.selected').count(), 1)
    await p.getByRole('button', { name: '识别设置', exact: true }).click()
    await p.getByLabel('识别类别').selectOption('椅子')
    assert.equal(await p.locator('.vision-box').count(), 1)
    await p.evaluate(() => window.testVision.refresh())
    await p.screenshot({ path: '/tmp/fanmao-vision-split.png' })
    await p.getByRole('button', { name: '关闭识别设置', exact: true }).click()
    await p.getByRole('button', { name: '视频优先', exact: true }).click()
    await p.evaluate(() => window.testVision.refresh())
    await p.screenshot({ path: '/tmp/fanmao-vision-video.png' })
    await p.evaluate(() => window.testVision.stale())
    await p.getByText('等待有效画面', { exact: true }).waitFor()
    assert.equal(await p.locator('.vision-box').count(), 0)
    await p.getByRole('button', { name: '识别设置', exact: true }).click()
    const settings = p.getByRole('dialog', { name: '物体识别设置', exact: true })
    await settings.waitFor()
    await p.keyboard.press('Escape')
    assert.equal(await settings.count(), 0)
    assert.equal(
      await p
        .getByRole('button', { name: '识别设置', exact: true })
        .evaluate((button) => button === document.activeElement),
      true,
    )
    await p.evaluate(() =>
      window.testTasks.nav({
        task: {
          id: 'vision-layout',
          status: 'running',
          name: '观察布局',
          distance: 0.7,
          elapsed: 1,
          recoveries: 0,
        },
        canNavigate: false,
      }),
    )
    await p.setViewportSize({ width: 960, height: 680 })
    await p.getByRole('button', { name: '双屏观察', exact: true }).click()
    await p.evaluate(() => window.testVision.refresh())
    assert.ok(
      (await p.locator('.vision-screen').boundingBox()).height >= 100,
      'Video remains visible with recognition results at minimum window size',
    )

    const detail = p.getByRole('button', { name: '导航过程', exact: true })
    await detail.click()
    const drawer = await p.locator('#execution-process').boundingBox()
    const mission = await p.getByLabel('当前任务', { exact: true }).boundingBox()
    assert.ok(
      drawer.y >= mission.y + mission.height,
      'Detail drawer does not cover mission actions',
    )
    await detail.press('Escape')
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth))
    await p.getByRole('button', { name: '关闭识别', exact: true }).click()
    assert.equal(await p.locator('.vision-box').count(), 0)
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
    await new Promise((r) => server.close(r))
  }
})
