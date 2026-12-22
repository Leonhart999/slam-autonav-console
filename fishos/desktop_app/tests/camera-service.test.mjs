// Local camera-proxy MJPEG worker and service; no ROS or physical camera.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { mkdtemp, mkdir, readFile, writeFile, rm } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { resolve, join } from 'node:path'
import { Worker } from 'node:worker_threads'
import { test } from 'node:test'
import ts from 'typescript'

const sleep = (ms) => new Promise((done) => setTimeout(done, ms))
async function until(condition, timeout = 6500) {
  const deadline = Date.now() + timeout
  while (!condition() && Date.now() < deadline) await sleep(15)
  assert.ok(condition(), 'Timed out waiting for camera state')
}

test('MJPEG split packets, backpressure, stale/decode failure, reconnect and stop close sockets', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'fanmao-camera-'))
  let mode = 'frames',
    sockets = 0
  const requests = []
  const jpeg = Buffer.from([0xff, 0xd8, 0x01, 0x02, 0xff, 0xd9])
  const server = createServer((req, res) => {
    requests.push(req.url)
    if (mode === 'broker-error') {
      res.writeHead(503)
      res.end()
      return
    }
    if (mode === 'redirect') {
      res.writeHead(302, { Location: 'http://example.invalid' })
      res.end()
      return
    }
    res.writeHead(200, { 'Content-Type': 'multipart/x-mixed-replace; boundary=frame' })
    res.flushHeaders()
    const timer = setInterval(() => {
      if (mode === 'frames') {
        res.write('\r\n--frame\r\nContent-Type: image/jpeg\r\n\r\n')
        // SOI/EOI deliberately span chunks; fixture need not be decodable here.
        res.write(jpeg.subarray(0, 1))
        res.write(jpeg.subarray(1, 5))
        res.write(jpeg.subarray(5))
      } else if (mode === 'oversize')
        res.write(Buffer.concat([Buffer.from([0xff, 0xd8]), Buffer.alloc(1024 * 1024)]))
    }, 25)
    req.on('close', () => clearInterval(timer))
  })
  server.on('connection', (socket) => {
    sockets++
    socket.on('close', () => sockets--)
  })
  const socketPath = join(directory, 'camera.sock')
  await new Promise((done) => server.listen(socketPath, done))
  let camera
  try {
    await mkdir(join(directory, 'main'))
    await mkdir(join(directory, 'shared'))
    for (const file of ['main/camera-service.ts', 'shared/camera.ts']) {
      const code = ts.transpileModule(await readFile(join('src', file), 'utf8'), {
        compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS },
      }).outputText
      await writeFile(join(directory, file.replace('.ts', '.js')), code)
    }
    const { CameraService } = createRequire(import.meta.url)(
      join(directory, 'main/camera-service.js'),
    )
    const frames = []
    camera = new CameraService(
      resolve('out/main/camera-worker.js'),
      () => {},
      (frame) => frames.push(frame),
      (path) =>
        new Worker(path, {
          workerData: {
            ip: '192.168.1.20',
            socketPath,
          },
        }),
    )
    for (const ip of ['', '127.0.0.1', '224.1.1.1', '192.168.1.20/stream'])
      assert.throws(() => camera.start(ip))
    camera.start('192.168.1.20')
    await until(() => frames.length === 1)
    assert.deepEqual(requests, ['/stream?ip=192.168.1.20'])
    const first = frames[0]
    assert.equal(first.image, 'data:image/jpeg;base64,' + jpeg.toString('base64'))
    await sleep(180)
    assert.equal(frames.length, 1, 'Only one frame can wait for renderer acknowledgment')
    camera.acknowledge(first.session - 1, first.sequence, true)
    assert.equal(camera.state.status, 'connecting')
    camera.acknowledge(first.session, first.sequence, true)
    assert.equal(camera.state.status, 'live')
    await until(() => frames.length === 2)
    const second = frames.at(-1)
    camera.acknowledge(second.session, second.sequence, false)
    assert.equal(camera.state.status, 'interrupted')
    await until(() => sockets === 0)

    camera.start('192.168.1.20')
    await until(() => frames.at(-1).session === camera.state.session)
    const fresh = frames.at(-1)
    camera.acknowledge(fresh.session, fresh.sequence, true)
    await until(() => camera.state.status === 'interrupted', 3500)
    assert.equal(camera.state.fps, 0)
    await until(() => sockets === 0)
    camera.stop()
    assert.equal(camera.state.lastFrameAt, null)

    mode = 'redirect'
    camera.start('192.168.1.20')
    await until(() => camera.state.status === 'error')
    assert.match(camera.state.message, /302/)
    mode = 'oversize'
    camera.start('192.168.1.20')
    await until(() => camera.state.status === 'error')
    assert.match(camera.state.message, /过大/)
    mode = 'quiet'
    camera.start('192.168.1.20')
    await until(() => camera.state.status === 'error')
    await until(() => sockets === 0)
    assert.ok(requests.every((url) => url === '/stream?ip=192.168.1.20'))
    mode = 'broker-error'
    const before = requests.length
    camera.start('192.168.1.20')
    await until(() => camera.state.status === 'error')
    assert.match(camera.state.message, /503/)
    assert.deepEqual(requests.slice(before), ['/stream?ip=192.168.1.20'])
    mode = 'frames'
    camera.start('192.168.1.20')
    await until(() => sockets === 1)
    camera.stop()
    await until(() => sockets === 0)
    assert.equal(camera.state.status, 'idle')
  } finally {
    camera?.stop()
    server.closeAllConnections()
    await new Promise((done) => server.close(done))
    await rm(directory, { recursive: true, force: true })
  }
})

test('production worker consumes the shared local camera service', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'fm-camera-ipc-'))
  const socketPath = join(directory, 'video.sock')
  const jpeg = Buffer.from([0xff, 0xd8, 0x01, 0xff, 0xd9])
  const requests = []
  const server = createServer((req, res) => {
    requests.push(req.url)
    res.writeHead(200, { 'Content-Type': 'multipart/x-mixed-replace; boundary=frame' })
    const timer = setInterval(
      () =>
        res.write(
          Buffer.concat([Buffer.from('--frame\r\nContent-Type: image/jpeg\r\n\r\n'), jpeg]),
        ),
      20,
    )
    req.on('close', () => clearInterval(timer))
  })
  await new Promise((done) => server.listen(socketPath, done))
  const worker = new Worker(resolve('out/main/camera-worker.js'), {
    workerData: { ip: '192.168.1.8', socketPath },
  })
  const messages = []
  worker.on('message', (message) => messages.push(message))
  try {
    await until(() => messages.length > 0)
    assert.equal(messages[0].type, 'frame')
    assert.deepEqual(requests, ['/stream?ip=192.168.1.8'])
    assert.equal(messages[0].image, `data:image/jpeg;base64,${jpeg.toString('base64')}`)
  } finally {
    await worker.terminate()
    await new Promise((done) => server.close(done))
    await rm(directory, { recursive: true, force: true })
  }
})
