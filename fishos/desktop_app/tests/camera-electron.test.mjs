// Production Electron bundle + preload + worker, with isolated synthetic bridge/video.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { mkdtemp, mkdir, readFile, readdir, writeFile, cp, rm } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { _electron } from 'playwright'
import ts from 'typescript'
const require = createRequire(import.meta.url)

test(
  'Electron camera IPC, actual image decode, resize, interruption and page cleanup',
  { timeout: 90000 },
  async () => {
    const directory = await mkdtemp(join(tmpdir(), 'fanmao-camera-native-'))
    const desktop = join(directory, 'desktop_app')
    const socketPath = join(directory, 'camera.sock')
    let jpeg = Buffer.alloc(0),
      paused = false,
      sockets = 0,
      app,
      page,
      child
    const server = createServer((req, res) => {
      assert.equal(req.url, '/stream?ip=192.168.1.20')
      res.writeHead(200, { 'Content-Type': 'multipart/x-mixed-replace; boundary=frame' })
      const timer = setInterval(() => {
        if (!paused && jpeg.length)
          res.write(
            Buffer.concat([
              Buffer.from(
                `\r\n--frame\r\nContent-Type: image/jpeg\r\nContent-Length: ${jpeg.length}\r\n\r\n`,
              ),
              jpeg,
            ]),
          )
      }, 100)
      req.on('close', () => clearInterval(timer))
    })
    server.on('connection', (socket) => {
      sockets++
      socket.on('close', () => sockets--)
    })
    await new Promise((done) => server.listen(socketPath, done))
    try {
      await mkdir(desktop)
      await cp('out', join(desktop, 'out'), { recursive: true })
      await mkdir(join(directory, 'tools'))
      await mkdir(join(directory, 'shared'))
      for (const file of (await readdir('src/shared')).filter((f) => f.endsWith('.ts'))) {
        const result = ts.transpileModule(await readFile(join('src/shared', file), 'utf8'), {
          compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
        })
        await writeFile(join(directory, 'shared', file.replace('.ts', '.js')), result.outputText)
      }
      const { initialRobotState } = require(join(directory, 'shared/robot.js'))
      await writeFile(
        join(directory, 'state.json'),
        JSON.stringify({
          ...initialRobotState,
          bridge: 'ready',
          blockReason: '测试环境，未连接实车',
          config: {
            workspace: directory,
            robotIp: '',
            localIp: '',
            cameraIp: '192.168.1.20',
            lidarIp: '',
            agentPort: 18888,
            domainId: 187,
          },
        }),
      )
      await writeFile(
        join(desktop, 'package.json'),
        JSON.stringify({ name: 'fanmao-camera-test', version: '0.0.0', main: 'out/main/index.js' }),
      )
      await writeFile(
        join(directory, 'tools/run-backend.sh'),
        'exec /usr/bin/python3 -u tools/fake.py\n',
      )
      await writeFile(
        join(directory, 'tools/fake.py'),
        `import json,sys,time,threading
state=json.load(open('state.json'))
def emit():
 while True:
  print(json.dumps(dict(type='state', state=state)), flush=True)
  time.sleep(.2)
threading.Thread(target=emit,daemon=True).start()
for line in sys.stdin:
 req=json.loads(line)
 if req.get('method')=='shutdown': break
 if 'id' in req: print(json.dumps(dict(type='reply',id=req['id'],result=None)),flush=True)
`,
      )
      app = await _electron.launch({
        executablePath: require('electron'),
        args: [desktop],
        env: {
          ...process.env,
          XDG_CONFIG_HOME: join(directory, 'config'),
          ELECTRON_RENDERER_URL: '',
          FANMAO_CAMERA_SOCKET: socketPath,
        },
      })
      page = await app.firstWindow()
      child = app.process()
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      const encoded = await app.evaluate(({ nativeImage }) =>
        nativeImage
          .createFromBitmap(Buffer.from([40, 80, 120, 255]), { width: 1, height: 1 })
          .toJPEG(80)
          .toString('base64'),
      )
      jpeg = Buffer.from(encoded, 'base64')
      assert.ok(jpeg.length > 0)
      await page.getByRole('navigation').getByRole('button', { name: '设备与遥控' }).click()
      await page.getByRole('button', { name: '开始预览', exact: true }).click()
      await page
        .getByText('实时画面', { exact: true })
        .waitFor({ timeout: 8000 })
        .catch(async (error) => {
          throw new Error(
            `${error.message}\nCamera: ${JSON.stringify(await page.evaluate(() => window.desktop.getCameraState()))}\nPage: ${(await page.locator('body').innerText()).slice(0, 1600)}`,
          )
        })
      assert.equal(
        await page.getByAltText('前视摄像头实时图像').evaluate((img) => img.naturalWidth),
        1,
      )
      await page
        .getByRole('group', { name: '观察模式' })
        .getByRole('button', { name: '视频', exact: true })
        .click()
      for (const [width, height] of [
        [960, 680],
        [1811, 1148],
      ]) {
        await app.evaluate(
          ({ BrowserWindow }, size) => BrowserWindow.getAllWindows()[0].setContentSize(...size),
          [width, height],
        )
        const preview = await page.getByLabel('摄像头预览').boundingBox()
        const stop = await page
          .getByRole('button', { name: '停止 / 空格', exact: true })
          .boundingBox()
        // Controls now occupy a bottom dock; compact windows share vertical space.
        assert.ok(preview.width > 300 && preview.height > (height < 800 ? 100 : 200))
        assert.ok(stop.y > 0 && stop.y + stop.height < height - 30)
        assert.equal(await page.evaluate(() => document.body.scrollWidth), width)
        await page.screenshot({ path: `/tmp/fanmao-control-dock-${width}.png` })
      }
      await page.getByRole('button', { name: '放大画面', exact: true }).click()
      assert.equal(
        await page.getByRole('button', { name: '停止 / 空格', exact: true }).isVisible(),
        true,
      )
      await page.getByRole('button', { name: '还原操作区', exact: true }).click()
      paused = true
      await page.getByRole('status').getByText('画面已中断', { exact: true }).waitFor()
      paused = false
      await page.getByRole('button', { name: '重连', exact: true }).click()
      await page.getByText('实时画面', { exact: true }).waitFor()
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '工作台', exact: true })
        .click()
      const deadline = Date.now() + 2000
      while (sockets > 0 && Date.now() < deadline) await new Promise((done) => setTimeout(done, 20))
      assert.equal(sockets, 0)
      assert.deepEqual(errors, [])
    } finally {
      if (app) {
        const exited = new Promise((done) => child.once('exit', done))
        const timer = setTimeout(() => child.kill('SIGKILL'), 10000)
        try {
          await page.evaluate(() => {
            setTimeout(() => window.close(), 50)
          })
          await exited
        } finally {
          clearTimeout(timer)
        }
      }
      server.closeAllConnections()
      await new Promise((done) => server.close(done))
      await rm(directory, { recursive: true, force: true, maxRetries: 6, retryDelay: 200 })
      if (app) assert.equal(child.signalCode, null, 'Window close must exit without force kill')
    }
  },
)
