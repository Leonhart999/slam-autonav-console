import { createReadStream } from 'node:fs'
import { stat } from 'node:fs/promises'
import { Readable } from 'node:stream'

// Serve only registered recording segments. No arbitrary renderer file access.
export async function createVideoResponse(
  request: Request,
  lookup: (id: string, file: string) => Promise<string>,
): Promise<Response> {
  try {
    const url = new URL(request.url)
    const match = /^\/([a-f0-9-]{36})\/(segment-\d{5}\.mp4)$/.exec(url.pathname)
    if (url.hostname !== 'recording' || !match || !['GET', 'HEAD'].includes(request.method))
      return new Response(null, { status: 404 })
    const file = await lookup(match[1], match[2])
    const { size } = await stat(file)
    const headers = new Headers({
      'Content-Type': 'video/mp4',
      'Accept-Ranges': 'bytes',
      'Cache-Control': 'no-store',
      'Access-Control-Allow-Origin': '*',
    })
    let start = 0,
      end = size - 1,
      status = 200
    const range = request.headers.get('range')
    if (range) {
      const bounds = /^bytes=(\d*)-(\d*)$/.exec(range)
      if (!bounds || (!bounds[1] && !bounds[2]))
        return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } })
      start = bounds[1] ? Number(bounds[1]) : Math.max(0, size - Number(bounds[2]))
      end = bounds[1] && bounds[2] ? Math.min(size - 1, Number(bounds[2])) : size - 1
      if (
        !Number.isSafeInteger(start) ||
        !Number.isSafeInteger(end) ||
        start > end ||
        start >= size
      )
        return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } })
      status = 206
      headers.set('Content-Range', `bytes ${start}-${end}/${size}`)
    }
    headers.set('Content-Length', String(end - start + 1))
    const stream =
      request.method === 'HEAD'
        ? null
        : (Readable.toWeb(createReadStream(file, { start, end })) as ReadableStream<Uint8Array>)
    return new Response(stream, { status, headers })
  } catch {
    return new Response(null, { status: 404 })
  }
}
