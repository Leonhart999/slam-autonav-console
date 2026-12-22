import { get, type ClientRequest } from 'node:http'
import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process'
import { writeFile, rename, stat, rm } from 'node:fs/promises'
import { join } from 'node:path'
import { parentPort, workerData } from 'node:worker_threads'
import type { VideoManifest, VideoSegment, VideoStatus } from '../shared/bag-video'

// Receive from the shared local camera hub, encode outside the control thread.
const port = parentPort!
const fps = 12
const manifest: VideoManifest = { version: 1, fps, segments: [] }
let request: ClientRequest | null = null
let attempt = 0
let encoder: ChildProcessWithoutNullStreams | null = null
let segment: VideoSegment | null = null
let buffer = Buffer.alloc(0)
let stopping = false
let lastFrame = 0
let lastAccepted = 0
let waiting = false
let retry: NodeJS.Timeout | null = null
let finalizing: Promise<void> | null = null
let failed = false
let count = 0
let size = 0
let serial = 0
let status: VideoStatus['status'] = 'connecting'
let message = '正在连接摄像头'
let saveQueue = Promise.resolve()
function report() {
  port.postMessage({ type: 'state', value: { status, message, frames: count, size } })
}
function save() {
  const json = JSON.stringify(manifest)
  saveQueue = saveQueue
    .then(async () => {
      const path = join(workerData.directory, 'video.json')
      await writeFile(path + '.tmp', json)
      await rename(path + '.tmp', path)
    })
    .catch((error) => {
      failed = true
      status = 'error'
      message = `视频时间信息保存失败：${error.message}`
      report()
    })
  return saveQueue
}
async function finishSegment() {
  if (finalizing) return finalizing
  const child = encoder,
    current = segment
  encoder = null
  segment = null
  waiting = false
  if (!child || !current) return
  finalizing = (async () => {
    const code = await new Promise<number | null>((resolve) => {
      if (child.exitCode !== null || child.signalCode !== null) return resolve(child.exitCode)
      const timer = setTimeout(() => child.kill('SIGKILL'), 6000)
      child.once('close', (code) => {
        clearTimeout(timer)
        resolve(code)
      })
      child.stdin.end()
    })
    if (code === 0 && current.times.length) {
      manifest.segments.push(current)
      size += (await stat(join(workerData.directory, current.file))).size
      await save()
    } else {
      failed = true
      message = '视频分段编码失败，已保留其他可用片段'
      await rm(join(workerData.directory, current.file), { force: true })
    }
    port.postMessage({ type: 'encoder', pid: null })
  })().finally(() => {
    finalizing = null
  })
  return finalizing
}
function openEncoder() {
  const current: VideoSegment = {
    file: `segment-${String(++serial).padStart(5, '0')}.mp4`,
    times: [],
  }
  const child = spawn(
    workerData.ffmpeg || 'ffmpeg',
    [
      '-hide_banner',
      '-loglevel',
      'error',
      '-nostdin',
      '-y',
      '-f',
      'image2pipe',
      '-framerate',
      String(fps),
      '-vcodec',
      'mjpeg',
      '-i',
      'pipe:0',
      '-an',
      '-vf',
      "scale=w='min(640,iw)':h=-2, pad=ceil(iw/2)*2:ceil(ih/2)*2",
      '-c:v',
      'libx264',
      '-preset',
      'ultrafast',
      '-crf',
      '26',
      '-pix_fmt',
      'yuv420p',
      '-threads',
      '1',
      '-movflags',
      'frag_keyframe+empty_moov+default_base_moof',
      join(workerData.directory, current.file),
    ],
    { stdio: ['pipe', 'pipe', 'pipe'] },
  )
  encoder = child
  segment = current
  port.postMessage({ type: 'encoder', pid: child.pid })
  let diagnostic = ''
  child.stderr.on('data', (chunk) => {
    diagnostic = (diagnostic + chunk).slice(-600)
  })
  child.stdout.resume()
  child.stdin.on('error', () => {})
  child.stdin.on('drain', () => {
    if (encoder === child) waiting = false
  })
  child.on('error', (error) => {
    failed = true
    message = `视频编码器不可用：${error.message}`
    void stop()
  })
  child.on('close', (code) => {
    if (encoder === child && !stopping) {
      failed = true
      message = `视频编码器退出：${diagnostic || code}`
      void stop()
    }
  })
}
function accept(jpeg: Buffer) {
  const now = Date.now()
  lastFrame = now
  if (count >= 100000) {
    message = '视频已达到 100000 帧上限，结束视频录制；导航与 bag 继续执行'
    void stop()
    return
  }
  if (stopping || finalizing || waiting || now - lastAccepted < 1000 / fps) return
  if (!encoder) openEncoder()
  if (!encoder || !segment || encoder.stdin.destroyed) return
  lastAccepted = now
  // write(false) still accepts this frame; skip further frames until drain.
  waiting = !encoder.stdin.write(jpeg)
  segment.times.push(now)
  count++
  status = 'recording'
  message = ''
  if (segment.times.length >= fps * 120) void finishSegment()
}
function reconnect(reason: string) {
  if (stopping || retry) return
  attempt++
  request?.destroy()
  request = null
  buffer = Buffer.alloc(0)
  if (stopping || retry) return
  status = 'interrupted'
  message = reason + '，2秒后重试；导航与 bag 继续执行'
  report()
  retry = setTimeout(async () => {
    await finishSegment()
    retry = null
    if (!stopping) connect()
  }, 2000)
}
function connect() {
  const generation = ++attempt
  lastFrame = Date.now()
  request = get(
    {
      socketPath: workerData.socketPath,
      path: `/stream?ip=${encodeURIComponent(workerData.ip)}`,
      agent: false,
    },
    (response) => {
      if (generation !== attempt || stopping) {
        response.destroy()
        return
      }
      if (
        response.statusCode !== 200 ||
        !/^multipart\/x-mixed-replace\b/i.test(response.headers['content-type'] ?? '')
      ) {
        response.destroy()
        reconnect(`摄像头返回 HTTP ${response.statusCode}`)
        return
      }
      response.on('data', (chunk: Buffer) => {
        if (stopping || retry || generation !== attempt) return
        if (buffer.length + chunk.length > 1024 * 1024) return reconnect('视频单帧过大或格式异常')
        buffer = Buffer.concat([buffer, chunk])
        for (;;) {
          const start = buffer.indexOf(Buffer.from([0xff, 0xd8]))
          if (start < 0) {
            buffer = buffer.subarray(Math.max(0, buffer.length - 1))
            return
          }
          if (start) buffer = buffer.subarray(start)
          const end = buffer.indexOf(Buffer.from([0xff, 0xd9]), 2)
          if (end < 0) return
          const jpeg = buffer.subarray(0, end + 2)
          buffer = buffer.subarray(end + 2)
          accept(jpeg)
        }
      })
      response.on('end', () => {
        if (generation === attempt) reconnect('摄像头连接结束')
      })
      response.on('error', () => {
        if (generation === attempt) reconnect('摄像头连接中断')
      })
    },
  )
  request.on('error', () => {
    if (generation === attempt) reconnect('无法连接本地摄像头服务')
  })
  request.setTimeout(6000, () => {
    if (generation === attempt) reconnect('摄像头连接超时')
  })
}
const heartbeat = setInterval(() => {
  if (!stopping && !retry && Date.now() - lastFrame > 2500) reconnect('未收到近期视频帧')
  report()
}, 1000)
async function stop() {
  if (stopping) return
  stopping = true
  clearInterval(heartbeat)
  if (retry) clearTimeout(retry)
  request?.destroy()
  await finishSegment()
  await save()
  status = failed ? 'error' : count ? 'complete' : 'error'
  message ||= count ? '' : '本次任务未录到视频画面'
  report()
  port.postMessage({ type: 'closed' })
  port.close()
}
port.on('message', () => void stop())
connect()
report()
