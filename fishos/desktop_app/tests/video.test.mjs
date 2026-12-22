import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createServer } from 'node:http'
import { mkdtemp, readFile, rm, writeFile, stat } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { tmpdir } from 'node:os'
import { Worker } from 'node:worker_threads'
import { test } from 'node:test'
import ts from 'typescript'
async function module(file) {
  const js = ts.transpileModule(await readFile(file, 'utf8'), {
    compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
  }).outputText
  return import(`data:text/javascript;base64,${Buffer.from(js).toString('base64')}`)
}
const { readVideoManifest } = await module('src/main/video-recorder.ts')
const { videoFrameAt } = await module('src/shared/video-timeline.ts')
const { createVideoResponse } = await module('src/main/video-protocol.ts')
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
async function until(test, timeout = 10000) {
  const deadline = Date.now() + timeout
  while (!test() && Date.now() < deadline) await sleep(30)
  assert.ok(test())
}

test('real MP4 recording from shared hub, outage/reconnect segments and encoder cleanup', async () => {
  const ffmpeg = process.env.FANMAO_FFMPEG || 'ffmpeg'
  const directory = await mkdtemp(join(tmpdir(), 'fanmao-video-'))
  const socketPath = join(directory, 'camera.sock')
  const image = spawnSync('/usr/bin/python3', [
    '-c',
    "from PIL import Image; import sys; Image.new('RGB',(64,48),(240,30,10)).save(sys.stdout.buffer,format='JPEG')",
  ]).stdout
  let quiet = false,
    connections = 0
  const server = createServer((req, res) => {
    assert.equal(req.url, '/stream?ip=192.168.1.8')
    connections++
    res.writeHead(200, { 'Content-Type': 'multipart/x-mixed-replace; boundary=frame' })
    res.flushHeaders()
    const timer = setInterval(() => {
      if (!quiet)
        res.write(
          Buffer.concat([Buffer.from('--frame\r\nContent-Type: image/jpeg\r\n\r\n'), image]),
        )
    }, 50)
    req.on('close', () => clearInterval(timer))
  })
  await new Promise((done) => server.listen(socketPath, done))
  const worker = new Worker(resolve('out/main/video-recorder-worker.js'), {
    workerData: { directory, ip: '192.168.1.8', socketPath, ffmpeg },
  })
  const messages = []
  worker.on('message', (value) => messages.push(value))
  let exited = false
  worker.on('exit', () => {
    exited = true
  })
  try {
    await until(() => messages.some((m) => m.type === 'state' && m.value.frames >= 5))
    quiet = true
    await until(() => messages.some((m) => m.type === 'state' && m.value.status === 'interrupted'))
    await sleep(2500)
    const beforeReconnect = messages.filter((m) => m.type === 'state').at(-1).value.frames
    quiet = false
    await until(
      () =>
        connections >= 2 &&
        messages.some((m) => m.type === 'state' && m.value.frames >= beforeReconnect + 5),
    )
    worker.postMessage('stop')
    await until(() => exited)
    const manifest = await readVideoManifest(directory)
    assert.equal(manifest.segments.length, 2)
    assert.ok(manifest.segments[1].times[0] - manifest.segments[0].times.at(-1) > 2500)
    assert.equal(messages.at(-2).value.status, 'complete', JSON.stringify(messages))
    for (const segment of manifest.segments) {
      const result = spawnSync(
        process.env.FANMAO_FFPROBE || 'ffprobe',
        [
          '-v',
          'error',
          '-count_frames',
          '-show_entries',
          'stream=nb_read_frames,width,height',
          '-of',
          'json',
          join(directory, segment.file),
        ],
        { encoding: 'utf8' },
      )
      assert.equal(result.status, 0, result.stderr)
      const stream = JSON.parse(result.stdout).streams[0]
      assert.equal(Number(stream.nb_read_frames), segment.times.length)
      assert.equal(stream.width, 64)
    }
    for (const m of messages.filter((m) => m.type === 'encoder' && m.pid))
      assert.throws(() => process.kill(m.pid, 0))
  } catch (error) {
    console.error('Video messages:', JSON.stringify(messages))
    throw error
  } finally {
    if (!exited) {
      worker.postMessage('stop')
      try {
        await until(() => exited, 2000)
      } catch {
        await worker.terminate()
      }
    }
    server.closeAllConnections()
    await new Promise((done) => server.close(done))
    await rm(directory, { recursive: true, force: true })
  }
})
test('receipt clock seeking hides gaps; validated media paths, range and malformed manifests', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'fanmao-video-range-'))
  const file = join(directory, 'segment-00001.mp4')
  await writeFile(file, Buffer.from('0123456789'))
  const manifest = {
    version: 1,
    fps: 12,
    segments: [{ file: 'segment-00001.mp4', times: [1000, 1100, 3000, 3100] }],
  }
  await writeFile(join(directory, 'video.json'), JSON.stringify(manifest))
  await readVideoManifest(directory)
  const video = { ...manifest, segments: manifest.segments.map((s) => ({ ...s, url: 'test' })) }
  assert.equal(videoFrameAt(video, 900), null)
  assert.equal(videoFrameAt(video, 1200).seconds, 1 / 12)
  assert.equal(videoFrameAt(video, 2200), null)
  assert.equal(videoFrameAt(video, 3000).frame, 2)
  assert.equal(videoFrameAt(video, 4000), null)
  const url = 'fanmao-video://recording/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa/segment-00001.mp4'
  const lookup = async (_id, name) => {
    assert.equal(name, 'segment-00001.mp4')
    return file
  }
  const response = await createVideoResponse(
    new Request(url, { headers: { Range: 'bytes=2-5' } }),
    lookup,
  )
  assert.equal(response.status, 206)
  assert.equal(await response.text(), '2345')
  assert.equal(
    (await createVideoResponse(new Request(url, { headers: { Range: 'bytes=999-' } }), lookup))
      .status,
    416,
  )
  assert.equal(
    (await createVideoResponse(new Request('fanmao-video://recording/escape/task.json'), lookup))
      .status,
    404,
  )
  manifest.segments[0].file = '../escape.mp4'
  await writeFile(join(directory, 'video.json'), JSON.stringify(manifest))
  await assert.rejects(readVideoManifest(directory))
  assert.equal((await stat(file)).size, 10)
  await rm(directory, { recursive: true, force: true })
})
