import { spawn } from 'node:child_process'
import assert from 'node:assert/strict'
import { mkdtemp, rm, mkdir, writeFile, readFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { tmpdir } from 'node:os'
import { test } from 'node:test'
import ts from 'typescript'
const videoModule = ts.transpileModule(await readFile('src/main/video-recorder.ts', 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
}).outputText
const videoUrl = `data:text/javascript;base64,${Buffer.from(videoModule).toString('base64')}`
let source = await readFile('src/main/bag-service.ts', 'utf8')
source = source.replace("'./video-recorder'", JSON.stringify(videoUrl))
source = source.replace(
  "import { terminalTaskStatuses } from '../shared/navigation'",
  "const terminalTaskStatuses = ['succeeded','failed','cancelled','timed_out','interrupted']",
)
const js = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
}).outputText
const { BagService } = await import(
  `data:text/javascript;base64,${Buffer.from(js).toString('base64')}`
)

test('real isolated rosbag recorder lifecycle, import/export, offline read and restart recovery', async () => {
  process.env.FISHBOT_DESKTOP_WS = '/tmp/fanmao-bag-no-board-config'
  process.env.FISHBOT_DOMAIN_ID = '187'
  process.env.ROS_LOCALHOST_ONLY = '1'
  const temp = await mkdtemp(join(tmpdir(), 'fanmao-bag-'))
  const service = new BagService(resolve('..'), join(temp, 'records'))
  const publisher = spawn(
    'bash',
    [
      '-c',
      'source "$1/tools/runtime-env.sh"; export ROS_DOMAIN_ID=187 ROS_LOCALHOST_ONLY=1; exec /usr/bin/python3 -u -c "$2"',
      'bag-test',
      resolve('..'),
      `
import time, rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import OccupancyGrid
rclpy.init()
node=rclpy.create_node('bag_synthetic_source')
scan_pub=node.create_publisher(LaserScan,'/scan',qos_profile_sensor_data)
map_pub=node.create_publisher(OccupancyGrid,'/map',QoSProfile(depth=1,reliability=ReliabilityPolicy.RELIABLE,durability=DurabilityPolicy.TRANSIENT_LOCAL))
grid=OccupancyGrid();grid.info.width=2;grid.info.height=2;grid.info.resolution=.05;grid.info.origin.orientation.w=1.;grid.data=[0,100,0,0]
map_pub.publish(grid)
scan=LaserScan();scan.range_min=.1;scan.range_max=10.;scan.angle_increment=.01;scan.ranges=[1.]*360
while rclpy.ok():
    scan_pub.publish(scan)
    rclpy.spin_once(node,timeout_sec=.05)
`,
    ],
    { stdio: ['ignore', 'ignore', 'pipe'] },
  )
  publisher.stderr.on('data', () => {})

  try {
    await service.configure(true, true)
    await service.start(
      {
        path: '/tmp/synthetic.yaml',
        timeout: 10,
        mapRevision: 'x',
        revision: 'x',
        target: { x: 1, y: 2, yaw: 0 },
      },
      null,
    )
    assert.equal((await service.state()).active.video.status, 'error')
    await assert.rejects(service.start({}, null), /上一份/)
    service.attach('synthetic-task')
    service.observe({
      task: { id: 'synthetic-task', status: 'paused', message: '合成暂停', recoveries: 1 },
    })
    assert.equal((await service.state()).active.events.length, 1)
    await new Promise((done) => setTimeout(done, 1200))
    await service.stop()
    const state = await service.state(),
      record = state.records[0]
    assert.equal(record.status, 'complete')
    assert.equal(state.active, null)
    const preview = await service.replay(record.id)
    assert.ok(preview.frames.every((frame) => frame.pose === null))
    assert.ok((preview.topics.find((t) => t.name === '/scan')?.count ?? 0) > 0)
    assert.equal(preview.map.width, 2)
    const exported = join(temp, 'exports')
    await mkdir(exported)
    const videoDir = join(temp, 'records', record.id, 'video')
    await mkdir(videoDir)
    const segmentBytes = Buffer.from('synthetic-video-transfer-fixture')
    await writeFile(join(videoDir, 'segment-00001.mp4'), segmentBytes)
    await writeFile(
      join(videoDir, 'video.json'),
      JSON.stringify({
        version: 1,
        fps: 12,
        segments: [
          { file: 'segment-00001.mp4', times: [record.createdAt, record.createdAt + 100] },
        ],
      }),
    )
    await service.transfer(record.id, exported)
    const imported = await service.transfer(null, join(exported, `fanmao-recording-${record.id}`))
    assert.notEqual(imported, record.id)
    const copy = (await service.state()).records.find((r) => r.id === imported)
    assert.equal(copy.events[0].message, record.events[0].message)
    assert.equal(copy.video.frames, 2)
    assert.deepEqual(
      await readFile(join(temp, 'records', imported, 'video', 'segment-00001.mp4')),
      segmentBytes,
    )
    assert.equal((await service.replay(imported)).video.segments.length, 1)
    await assert.rejects(service.remove('../../escape'), /录制结束/)
    await service.remove(imported)
    const recordPath = join(temp, 'records', record.id, 'task.json')
    await writeFile(recordPath, JSON.stringify({ ...record, status: 'recording' }))
    const restored = new BagService(resolve('..'), join(temp, 'records'))
    assert.equal((await restored.state()).records[0].status, 'interrupted')
    await restored.shutdown()
  } finally {
    publisher.kill('SIGTERM')
    await service.shutdown()
    await rm(temp, { recursive: true, force: true })
  }
})
