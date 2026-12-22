import { get, type ClientRequest } from 'node:http'
import { parentPort, workerData } from 'node:worker_threads'

// Video I/O and bounded JPEG parsing run outside Electron's control/IPC loop.
const port = parentPort!
const limit = 1024 * 1024
let buffer = Buffer.alloc(0)
let waiting = false
let lastSent = 0
let sequence = 0
let ended = false
let request: ClientRequest | null = null
port.on('message', () => {
  waiting = false
})
const fail = (message: string) => {
  if (ended) return
  ended = true
  port.postMessage({ type: 'error', message })
  request?.destroy()
}
function startStream(): void {
  request = get(
    {
      socketPath: workerData.socketPath,
      path: `/stream?ip=${encodeURIComponent(workerData.ip)}`,
      agent: false,
    },
    (response) => {
      if (
        response.statusCode !== 200 ||
        !/^multipart\/x-mixed-replace\b/i.test(response.headers['content-type'] ?? '')
      ) {
        response.destroy()
        fail(`摄像头未返回 MJPEG 视频流（HTTP ${response.statusCode}）`)
        return
      }
      response.on('data', (chunk: Buffer) => {
        if (ended) return
        if (buffer.length + chunk.length > limit) {
          fail('摄像头单帧过大或数据格式异常')
          return
        }
        buffer = Buffer.concat([buffer, chunk])
        for (;;) {
          const start = buffer.indexOf(Buffer.from([0xff, 0xd8]))
          if (start < 0) {
            buffer = buffer.subarray(Math.max(0, buffer.length - 1))
            return
          }
          if (start > 0) buffer = buffer.subarray(start)
          const end = buffer.indexOf(Buffer.from([0xff, 0xd9]), 2)
          if (end < 0) return
          const jpeg = buffer.subarray(0, end + 2)
          buffer = buffer.subarray(end + 2)
          if (!waiting && Date.now() - lastSent >= 66) {
            waiting = true
            lastSent = Date.now()
            port.postMessage({
              type: 'frame',
              sequence: ++sequence,
              image: `data:image/jpeg;base64,${jpeg.toString('base64')}`,
            })
          }
        }
      })
      response.on('end', () => fail('摄像头视频连接已结束，请重连'))
      response.on('error', () => fail('摄像头视频连接中断，请重连'))
    },
  )
  request.setTimeout(5000, () => fail('摄像头连接超时，请检查网络并重连'))
  request.on('error', () => fail('无法连接摄像头，请检查地址、供电和网络'))
}

// The ROS camera service owns the upstream connection and orientation.
if (workerData.socketPath) startStream()
else fail('摄像头服务未启动，请重启客户端加载 ROS 工作空间')
