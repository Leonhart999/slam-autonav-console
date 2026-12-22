import assert from 'node:assert/strict'
import { test } from 'node:test'
import { mkdtemp, mkdir, readFile, readdir, writeFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { createRequire } from 'node:module'
import ts from 'typescript'
const root = await mkdtemp(join(tmpdir(), 'fishos-fleet-modules-'))
for (const folder of ['main/fleet', 'shared', 'main']) {
  await mkdir(join(root, folder), { recursive: true })
  const files =
    folder === 'main'
      ? ['robot-service.ts']
      : (await readdir(join('src', folder))).filter((f) => f.endsWith('.ts'))
  for (const file of files)
    await writeFile(
      join(root, folder, file.replace('.ts', '.js')),
      ts.transpileModule(await readFile(join('src', folder, file), 'utf8'), {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
      }).outputText,
    )
}
const require = createRequire(import.meta.url)
const { FleetService } = require(join(root, 'main/fleet/service.js'))
const { SimulatedVehicle } = require(join(root, 'main/fleet/adapters.js'))
const { clearOf, validateVehicle } = require(join(root, 'main/fleet/validation.js'))
async function fixture(fn) {
  const dir = await mkdtemp(join(tmpdir(), 'fishos-fleet-test-'))
  let now = 1000000
  const adapters = new Map()
  const factory = (v, i) => {
    const adapter = new SimulatedVehicle(v, i)
    adapters.set(v.id, adapter)
    return adapter
  }
  const s = new FleetService(
    join(dir, 'fleet.json'),
    factory,
    () => {},
    () => now,
  )
  const tick = async (n = 1, interval = 200) => {
    for (let i = 0; i < n; i++) {
      now += interval
      await s.tick()
    }
  }
  try {
    await fn({ s, tick, dir, factory, adapters, clock: () => now })
  } finally {
    await s.shutdown()
    await rm(dir, { recursive: true, force: true })
  }
}
async function demo(s) {
  await s.command({ type: 'demo' })
  await s.command({ type: 'dispatch', enabled: true })
}
async function enqueue(s, planId = 'relay', priority = 0) {
  return (await s.command({ type: 'enqueue', planId, priority })).runs[0].id
}
test('five concurrent vehicle assignments, priority queue and capacity', () =>
  fixture(async ({ s, tick }) => {
    await demo(s)
    for (let i = 0; i < 6; i++) await enqueue(s, 'independent', i === 5 ? 9 : 0)
    await tick()
    const st = s.state(),
      running = st.runs.filter((r) => r.status === 'running')
    assert.equal(running.length, 5)
    assert.equal(st.runs.filter((r) => r.status === 'queued').length, 1)
    assert.equal(st.runs[0].status, 'running')
    assert.equal(new Set(running.flatMap((r) => r.lanes.map((l) => l.vehicleId))).size, 5)
    await tick(300)
    assert.ok(s.state().runs.every((r) => r.status === 'succeeded'))
  }))
test('relay events stay within order; bay exclusive and B waits for both conditions', () =>
  fixture(async ({ s, tick }) => {
    await demo(s)
    const a = await enqueue(s),
      b = await enqueue(s)
    for (let i = 0; i < 450; i++) {
      await tick()
      const st = s.state()
      assert.ok(st.leases.length <= 1)
      for (const r of st.runs) {
        const lane = r.lanes.find((l) => l.laneId === 'outbound')
        if (lane?.cursor >= 3)
          assert.ok(r.signals.includes('货物就绪') && r.signals.includes('中转已腾空'))
      }
    }
    for (const id of [a, b]) {
      const st = s.state(),
        r = st.runs.find((r) => r.id === id)
      assert.equal(r.status, 'succeeded', r.message)
      assert.equal(
        st.events.filter((e) => e.runId === id && e.message === '事件：货物就绪').length,
        1,
      )
    }
    assert.equal(s.state().leases.length, 0)
  }))
test('pause stops navigation; resume repeats current step and excludes paused wait time', () =>
  fixture(async ({ s, tick }) => {
    await demo(s)
    const id = await enqueue(s, 'independent')
    await tick(3)
    await s.command({ type: 'run', id, action: 'pause' })
    await tick(10)
    assert.equal(s.state().runs[0].status, 'paused')
    assert.equal(s.state().runs[0].lanes[0].phase, 'ready')
    await s.command({ type: 'run', id, action: 'resume' })
    await tick(150)
    assert.equal(s.state().runs[0].status, 'succeeded')
    const p = s.state().plans.find((p) => p.id === 'independent')
    p.id = 'wait-test'
    p.lanes[0].steps = [{ id: 'wait', kind: 'wait', name: '装货', seconds: 5 }]
    await s.command({ type: 'plan-save', plan: p })
    const wid = await enqueue(s, p.id)
    await tick(8)
    const remaining = s.state().runs[0].lanes[0].remaining
    await s.command({ type: 'run', id: wid, action: 'pause' })
    await tick(40)
    await s.command({ type: 'run', id: wid, action: 'resume' })
    await tick()
    assert.ok(s.state().runs[0].lanes[0].remaining >= remaining - 0.3)
  }))
test('disconnect and restart retain uncertain occupancy and require explicit reconciliation', () =>
  fixture(async ({ s, tick, dir, factory, clock }) => {
    await demo(s)
    await enqueue(s)
    for (let i = 0; i < 100 && !s.state().leases.length; i++) await tick()
    assert.equal(s.state().leases.length, 1)
    const lease = s.state().leases[0]
    await s.command({ type: 'disconnect', id: lease.vehicleId })
    assert.equal(s.state().leases[0].uncertain, true)
    await assert.rejects(
      s.command({ type: 'release', resourceId: 'transfer', acknowledged: true }),
      /未知|未就绪|区域/,
    )
    await s.shutdown()
    const restarted = new FleetService(join(dir, 'fleet.json'), factory, () => {}, clock)
    assert.equal(restarted.state().enabled, false)
    assert.equal(restarted.state().leases[0].uncertain, true)
    assert.ok(restarted.state().runs.every((r) => r.status !== 'running'))
    await restarted.shutdown()
  }))
test('manual confirmation rejects stale IDs and repeated completion', () =>
  fixture(async ({ s, tick }) => {
    await demo(s)
    const p = s.state().plans.find((p) => p.id === 'independent')
    p.id = 'confirm'
    p.lanes[0].steps = [{ id: 'confirm', name: '确认装货', kind: 'confirm' }]
    await s.command({ type: 'plan-save', plan: p })
    const id = await enqueue(s, 'confirm')
    await tick(2)
    const lane = s.state().runs[0].lanes[0]
    await assert.rejects(
      s.command({ type: 'confirm', runId: id, laneId: lane.laneId, stepId: 'wrong' }),
      /失效/,
    )
    await s.command({ type: 'confirm', runId: id, laneId: lane.laneId, stepId: 'confirm' })
    await tick()
    assert.equal(s.state().runs[0].status, 'succeeded')
    await assert.rejects(
      s.command({ type: 'confirm', runId: id, laneId: lane.laneId, stepId: 'confirm' }),
      /失效/,
    )
  }))
test('invalid assignments, unmatched regions, mixed environments and duplicate real endpoints fail', () =>
  fixture(async ({ s }) => {
    await demo(s)
    const p = s.state().plans[0]
    p.lanes[1].vehicleId = 'missing'
    await assert.rejects(s.command({ type: 'plan-save', plan: p }), /不存在/)
    const invalid = s.state().plans[0]
    invalid.lanes[0].steps = invalid.lanes[0].steps.filter((x) => x.kind !== 'release')
    await assert.rejects(s.command({ type: 'plan-save', plan: invalid }), /释放/)
    const v = {
      id: 'real',
      name: 'real',
      mode: 'real',
      domainId: 11,
      agentPort: 18100,
      lidarPort: 18101,
      robotIp: '192.168.1.21',
      lidarIp: '192.168.1.22',
      workspace: '/tmp/ws',
    }
    await assert.rejects(s.command({ type: 'vehicle-save', vehicle: v }), /混合/)
    assert.throws(() => validateVehicle({ ...v, id: 'other' }, [v]), /重复/)
    assert.equal(
      clearOf(
        { x: 0, y: 0, yaw: 0 },
        {
          polygon: [
            [0, 0],
            [2, 0],
            [2, 2],
            [0, 2],
          ],
        },
      ),
      false,
    )
    assert.equal(
      clearOf(null, {
        polygon: [
          [0, 0],
          [2, 0],
          [2, 2],
          [0, 2],
        ],
      }),
      false,
    )
  }))
test('corrupt saved state remains intact and blocks dispatch', () =>
  fixture(async ({ s, dir, factory }) => {
    await s.shutdown()
    await writeFile(join(dir, 'fleet.json'), 'broken-json')
    const broken = new FleetService(join(dir, 'fleet.json'), factory)
    assert.match(broken.state().error, /保留原文件/)
    await assert.rejects(broken.command({ type: 'demo' }), /保留原文件/)
    await broken.shutdown()
    assert.equal(await readFile(join(dir, 'fleet.json'), 'utf8'), 'broken-json')
  }))
test.after(async () => {
  await rm(root, { recursive: true, force: true })
})

test('automatic role leaves a later explicitly assigned vehicle available', () =>
  fixture(async ({ s, tick }) => {
    await demo(s)
    const p = s.state().plans[0]
    p.id = 'mixed-selection'
    p.lanes[1].vehicleId = s.state().vehicles[0].id
    await s.command({ type: 'plan-save', plan: p })
    await enqueue(s, p.id)
    await tick()
    const run = s.state().runs[0]
    assert.equal(run.status, 'running')
    assert.equal(run.lanes[1].vehicleId, 'fishbot-001')
    assert.notEqual(run.lanes[0].vehicleId, 'fishbot-001')
  }))

test('real adapter requires observed device identities and passes bound map revisions', async () => {
  const { RealVehicle } = require(join(root, 'main/fleet/adapters.js'))
  const { initialRobotState } = require(join(root, 'shared/robot.js'))
  const v = {
    id: 'real-1',
    name: '真实1',
    mode: 'real',
    domainId: 11,
    agentPort: 18000,
    lidarPort: 18001,
    robotIp: '192.168.1.21',
    lidarIp: '192.168.1.22',
    workspace: '/tmp/nonexistent',
  }
  const a = new RealVehicle('/tmp/nonexistent', '/tmp/nonexistent', v)
  const state = structuredClone(initialRobotState)
  Object.assign(state, {
    bridge: 'ready',
    connected: true,
    config: {
      robotIp: v.robotIp,
      lidarIp: v.lidarIp,
      domainId: 11,
      robotIpSource: 'config',
      lidarIpSource: 'config',
    },
    odom: { fresh: true },
    scan: { fresh: true },
  })
  Object.assign(state.navigation, {
    status: 'ready',
    confirmed: true,
    canNavigate: true,
    blockReason: '',
    pose: { x: 1, y: 2, yaw: 0 },
  })
  a.robot.state = state
  let snapshot = a.snapshot()
  assert.equal(snapshot.connected, true, 'an unverified session can still be disconnected')
  assert.equal(snapshot.deviceStatus, 'waiting')
  assert.equal(snapshot.ready, false)
  await assert.rejects(
    a.navigate(
      { id: 'station', name: '站点', pose: { x: 3, y: 4, yaw: 0 } },
      { path: '/map', mapRevision: 'm', revision: 'r' },
      't',
    ),
    /身份/,
  )

  state.services.lidar = 'failed'
  state.scan.fresh = false
  snapshot = a.snapshot()
  assert.equal(snapshot.deviceStatus, 'failed')
  assert.equal(snapshot.connected, true)
  assert.equal(snapshot.ready, false)
  assert.match(snapshot.message, /雷达驱动已退出/)
  await assert.rejects(
    a.prepare({ path: '/map', mapRevision: 'm', revision: 'r' }, { x: 1, y: 2, yaw: 0 }),
    /雷达驱动已退出/,
  )

  state.services.lidar = 'owned'
  Object.assign(state.config, { robotIpSource: 'discovery', lidarIpSource: 'connection' })
  snapshot = a.snapshot()
  assert.equal(snapshot.deviceStatus, 'waiting')
  assert.match(snapshot.message, /等待有效的雷达数据/)
  state.scan = { fresh: false, valid: true, ageMs: 50, hz: 10, stampSkewMs: 300000 }
  snapshot = a.snapshot()
  assert.equal(snapshot.deviceStatus, 'waiting')
  assert.equal(snapshot.ready, false)
  assert.equal(snapshot.message, '雷达时间戳超前 ROS 时钟 300.00 秒')
  state.odom = { fresh: false, valid: true, ageMs: 20, hz: 20, stampSkewMs: -1250 }
  state.scan = { fresh: false, valid: true, ageMs: 720, hz: 0 }
  assert.equal(a.snapshot().message, '里程计时间戳滞后 ROS 时钟 1.25 秒；等待有效的雷达数据')
  state.odom = { fresh: true }
  state.scan = { fresh: true }
  assert.equal(a.snapshot().deviceStatus, 'online')
  assert.equal(a.snapshot().ready, true)
  const station = { id: 'station', name: '站点', pose: { x: 3, y: 4, yaw: 0 } }
  const map = { path: '/map', mapRevision: 'm', revision: 'r' }
  let goal
  a.robot.sendNavigationGoal = async (g) => {
    goal = g
    return 'native-task'
  }
  const blocked = '雷达近点小于 0.10 m，请检查周围障碍'
  Object.assign(state.navigation, { canNavigate: false, blockReason: blocked })
  assert.equal(a.snapshot().deviceStatus, 'online')
  assert.equal(a.snapshot().ready, false)
  assert.equal(a.snapshot().message, blocked)
  await assert.rejects(a.navigate(station, map), /雷达近点/)
  assert.equal(goal, undefined)
  Object.assign(state.navigation, { canNavigate: true, blockReason: '' })
  assert.equal(await a.navigate(station, map), 'native-task')
  assert.equal(goal.mapRevision, 'm')
  assert.equal(goal.revision, 'r')
  assert.equal(goal.target.x, 3)
  Object.assign(state.navigation, {
    canNavigate: false,
    task: { id: 'native-task', status: 'running', message: '执行中' },
  })
  assert.equal(a.snapshot().ready, true, 'the scheduler must keep tracking its own active goal')
  assert.equal(a.task('native-task').status, 'running')
  await assert.rejects(a.navigate(station, map), /正在执行车队导航任务/)
  state.navigation.blockReason = blocked
  assert.equal(a.snapshot().ready, false)
  assert.equal(a.snapshot().message, blocked)
  state.navigation.blockReason = ''
  state.navigation.task.id = 'foreign-task'
  assert.equal(a.snapshot().ready, false)
  assert.match(a.snapshot().message, /外部导航任务/)
  Object.assign(state.navigation.task, { id: 'native-task', status: 'succeeded' })
  assert.equal(a.task('native-task').status, 'succeeded')
  assert.equal(a.snapshot().ready, false, 'a finished goal cannot bypass the idle dispatch check')
  state.navigation.canNavigate = true
  assert.equal(a.snapshot().ready, true)
  state.config.robotIp = '192.168.1.99'
  assert.equal(a.snapshot().ready, false)
  state.bridge = 'error'
  state.connected = false
  state.blockReason = '设备服务无响应'
  assert.equal(a.snapshot().deviceStatus, 'failed')
  assert.equal(a.snapshot().message, '设备服务无响应')
  await a.shutdown()
})

test('real localization waits for asynchronous startup and supports reseeding the same map', async () => {
  const { RealVehicle } = require(join(root, 'main/fleet/adapters.js'))
  const { initialRobotState } = require(join(root, 'shared/robot.js'))
  const v = {
    id: 'real-localize',
    name: '定位车',
    mode: 'real',
    domainId: 11,
    agentPort: 18000,
    lidarPort: 18001,
    robotIp: '192.168.1.21',
    lidarIp: '192.168.1.22',
    workspace: '/tmp/nonexistent',
  }
  const a = new RealVehicle('/tmp/nonexistent', '/tmp/nonexistent', v),
    state = structuredClone(initialRobotState)
  Object.assign(state, {
    bridge: 'ready',
    connected: true,
    config: {
      robotIp: v.robotIp,
      lidarIp: v.lidarIp,
      domainId: 11,
      robotIpSource: 'discovery',
      lidarIpSource: 'connection',
    },
    odom: { fresh: true },
    scan: { fresh: true },
  })
  a.robot.state = state
  let starts = 0,
    seeds = 0
  a.robot.startNavigation = async () => {
    starts++
    state.navigation.status = 'starting_localization'
    state.navigation.mapPath = '/map'
    state.navigation.mapRevision = 'm'
    setTimeout(() => {
      state.navigation.status = 'localizing'
    }, 10)
  }
  a.robot.setInitialPose = async () => {
    assert.equal(state.navigation.status, 'localizing')
    seeds++
  }
  await a.prepare({ path: '/map', mapRevision: 'm', revision: 'r' }, { x: 1, y: 2, yaw: 0 })
  await a.prepare({ path: '/map', mapRevision: 'm', revision: 'r' }, { x: 2, y: 3, yaw: 0 })
  assert.equal(starts, 1)
  assert.equal(seeds, 2)
  await a.shutdown()
})

test('a queued order cannot be paused and resumed into a false completion', () =>
  fixture(async ({ s, tick }) => {
    await s.command({ type: 'demo' })
    const id = await enqueue(s)
    await assert.rejects(s.command({ type: 'run', id, action: 'pause' }), /运行中的订单/)
    await assert.rejects(s.command({ type: 'run', id, action: 'resume' }), /停车确认/)
    await tick()
    assert.equal(s.state().runs[0].status, 'queued')
  }))

test('custom map relay runs with simulated vehicles and preserves the legacy real workspace across restart', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'fishos-fleet-workspaces-'))
  const file = join(dir, 'fleet.json')
  let now = 1000000
  const factory = (vehicle, index) => {
    assert.equal(vehicle.mode, 'simulated', 'simulation must never create a real adapter')
    return new SimulatedVehicle(vehicle, index)
  }
  const service = () =>
    new FleetService(
      file,
      factory,
      () => {},
      () => now,
    )
  let s = service()
  try {
    const realVehicle = {
      id: 'fishbot-001',
      name: '实车配置',
      mode: 'real',
      domainId: 77,
      agentPort: 18100,
      lidarPort: 18101,
      robotIp: '192.168.1.21',
      lidarIp: '192.168.1.22',
      workspace: '/tmp/real-workspace',
    }
    const plan = {
      id: 'handoff',
      name: '场地接力',
      mode: 'simulated',
      timeout: 60,
      lanes: [
        {
          id: 'a',
          name: '入库',
          vehicleId: 'auto',
          steps: [
            { id: 'a1', name: '预约', kind: 'acquire', resourceId: 'transfer' },
            { id: 'a2', name: '送货', kind: 'navigate', stationId: 'transfer' },
            { id: 'a3', name: '退出', kind: 'navigate', stationId: 'parking' },
            { id: 'a4', name: '释放', kind: 'release', resourceId: 'transfer' },
            { id: 'a5', name: '通知', kind: 'emit', signal: '货物可取' },
          ],
        },
        {
          id: 'b',
          name: '出库',
          vehicleId: 'auto',
          steps: [
            { id: 'b1', name: '等交接', kind: 'await', signal: '货物可取' },
            { id: 'b2', name: '预约', kind: 'acquire', resourceId: 'transfer' },
            { id: 'b3', name: '取货', kind: 'navigate', stationId: 'transfer' },
            { id: 'b4', name: '配送', kind: 'navigate', stationId: 'outbound' },
            { id: 'b5', name: '释放', kind: 'release', resourceId: 'transfer' },
          ],
        },
      ],
    }
    const site = {
      path: '/tmp/custom/map.yaml',
      mapRevision: 'map-1',
      revision: 'regions-1',
      frame: {
        width: 100,
        height: 100,
        resolution: 0.1,
        origin: { x: 100, y: 200, yaw: 0 },
        image: '',
      },
      regions: [
        ['parking', 101],
        ['transfer', 104],
        ['outbound', 107],
      ].map(([id, x]) => ({
        id,
        name: id,
        kind: 'work',
        target: { x, y: 202, yaw: 0 },
        polygon: [
          [x - 0.5, 201.5],
          [x + 0.5, 201.5],
          [x + 0.5, 202.5],
          [x - 0.5, 202.5],
        ],
      })),
    }
    const legacy = s.state()
    delete legacy.mode
    legacy.vehicles = [realVehicle]
    legacy.map = { path: '/tmp/real/map.yaml', mapRevision: 'real-1', revision: 'real-1' }
    legacy.plans = [{ ...plan, mode: 'real', id: 'real-plan' }]
    await writeFile(file, JSON.stringify(legacy))
    s = service()
    assert.equal(s.state().mode, 'real')
    await s.command({ type: 'switch-mode', mode: 'simulated' })
    await assert.rejects(s.useMap(site, 'real'), /工作区已切换/)
    await assert.rejects(s.useMap({ ...site, regions: [] }), /停车位/)
    const imported = await s.useMap(site)
    assert.equal(imported.runtime.length, 5)
    assert.ok(imported.runtime.every((r) => r.ready && r.pose.x === 101))
    await s.command({ type: 'resources-set', ids: ['transfer'] })
    await s.command({ type: 'sim-place', id: 'fishbot-002', stationId: 'outbound' })
    assert.equal(s.state().runtime[1].pose.x, 107)
    await s.command({ type: 'plan-save', plan })
    await enqueue(s, plan.id)
    await assert.rejects(s.command({ type: 'switch-mode', mode: 'real' }), /结束/)
    await s.command({ type: 'dispatch', enabled: true })
    for (let i = 0; i < 150 && s.state().runs[0].status !== 'succeeded'; i++) {
      now += 200
      await s.tick()
    }
    assert.equal(s.state().runs[0].status, 'succeeded')
    assert.equal(new Set(s.state().runs[0].lanes.map((l) => l.vehicleId)).size, 2)
    assert.deepEqual(s.state().runs[0].signals, ['货物可取'])
    assert.equal(s.state().leases.length, 0)
    await s.shutdown()
    s = service()
    assert.equal(s.state().map.path, site.path)
    assert.equal(s.state().runs[0].status, 'succeeded')
    assert.ok(s.state().runtime.every((r) => !r.connected))
    const real = await s.command({ type: 'switch-mode', mode: 'real' })
    assert.deepEqual(real.vehicles, legacy.vehicles)
    assert.deepEqual(real.map, legacy.map)
    assert.deepEqual(real.plans, legacy.plans)
    assert.equal(real.enabled, false)
    await s.command({ type: 'switch-mode', mode: 'simulated' })
    await s.command({ type: 'sim-connect-all' })
    assert.ok(s.state().runtime.every((r) => r.ready))
    await s.command({ type: 'sim-disconnect-all' })
    const reloaded = await s.useMap(site)
    assert.equal(reloaded.plans[0].id, plan.id)
    assert.equal(reloaded.resources[0].id, 'transfer')
    await s.command({ type: 'clear-demo' })
    assert.deepEqual(
      (await s.command({ type: 'switch-mode', mode: 'real' })).vehicles,
      legacy.vehicles,
    )
  } finally {
    await s.shutdown()
    await rm(dir, { recursive: true, force: true })
  }
})

const recoveryPose = { x: 2.5, y: 7.2, yaw: 0 }
async function queueRealNavigation(s, assigned) {
  await s.useMap({
    path: '/tmp/recovery/map.yaml',
    mapRevision: 'm1',
    revision: 'r1',
    frame: { width: 100, height: 100, resolution: 0.1, origin: { x: 0, y: 0, yaw: 0 }, image: '' },
    regions: [
      {
        id: 'parking',
        name: '停车位',
        kind: 'work',
        target: recoveryPose,
        polygon: [
          [2, 7],
          [3, 7],
          [3, 8],
          [2, 8],
        ],
      },
    ],
  })
  for (const [i, id] of ['car-a', 'car-b'].entries()) {
    await s.command({
      type: 'vehicle-save',
      vehicle: {
        id,
        name: id,
        mode: 'real',
        domainId: 11 + i,
        agentPort: 18000 + i * 2,
        lidarPort: 18001 + i * 2,
        robotIp: `192.0.2.${1 + i * 2}`,
        lidarIp: `192.0.2.${2 + i * 2}`,
        workspace: '/tmp/recovery/workspace',
      },
    })
    await s.command({ type: 'connect', id })
  }
  const plan = {
    id: 'recovery',
    name: '定位恢复',
    mode: 'real',
    timeout: 120,
    lanes: assigned.map((vehicleId) => ({
      id: vehicleId,
      name: vehicleId,
      vehicleId,
      steps: [{ id: 'park', name: '到站', kind: 'navigate', stationId: 'parking' }],
    })),
  }
  await s.command({ type: 'plan-save', plan })
  await s.command({ type: 'dispatch', enabled: true })
  return enqueue(s, plan.id)
}

test('localization loss permits reseeding a paused order only after every vehicle stops', () =>
  fixture(async ({ s, tick, adapters }) => {
    const id = await queueRealNavigation(s, ['car-a', 'car-b'])
    await tick()
    const prepare = { type: 'prepare', id: 'car-a', pose: recoveryPose }
    const confirm = { type: 'localize-confirm', id: 'car-a' }
    assert.ok(s.state().runs[0].lanes.every((lane) => lane.phase === 'navigating'))
    await assert.rejects(s.command(prepare), /暂停/)
    await assert.rejects(s.command(confirm), /暂停/)

    const first = adapters.get('car-a')
    const second = adapters.get('car-b')
    const snapshot = first.snapshot.bind(first)
    let localized = false
    first.snapshot = () => ({ ...snapshot(), ready: localized })
    first.confirm = async () => {
      localized = true
    }
    const stopReported = Promise.withResolvers()
    const cancelSecond = second.cancel.bind(second)
    second.cancel = () => stopReported.promise.then(cancelSecond)
    await tick(2)
    const paused = s.state().runs[0]
    assert.equal(paused.status, 'paused')
    assert.deepEqual(
      paused.lanes.map((lane) => lane.phase),
      ['ready', 'stopping'],
    )
    await assert.rejects(s.command(prepare), /停车/)
    await assert.rejects(s.command(confirm), /停车/)

    stopReported.resolve()
    await stopReported.promise
    await tick()
    await assert.rejects(s.command({ type: 'navigation-stop', id: 'car-a' }), /结束/)
    await s.command(prepare)
    await assert.rejects(s.command({ type: 'run', id, action: 'resume' }), /就绪/)
    await s.command(confirm)
    assert.deepEqual(
      s.state().runs[0].lanes.map((lane) => lane.cursor),
      [0, 0],
    )
    await s.command({ type: 'run', id, action: 'resume' })
    await tick(12)
    assert.equal(s.state().runs[0].status, 'succeeded')
  }))

test('an outstanding localization command preserves dispatch ticks and defers actual clock jumps', () =>
  fixture(async ({ s, tick, adapters }) => {
    await queueRealNavigation(s, ['car-a'])
    await tick()
    const idleVehicle = adapters.get('car-b')
    const prepare = { type: 'prepare', id: 'car-b', pose: recoveryPose }
    const slowStartup = Promise.withResolvers()
    idleVehicle.prepare = () => slowStartup.promise
    const localizing = s.command(prepare)
    await tick(65)
    slowStartup.resolve()
    await localizing
    await tick()
    assert.equal(s.state().enabled, true)
    assert.equal(s.state().runs[0].status, 'running')

    const suspendedStartup = Promise.withResolvers()
    idleVehicle.prepare = () => suspendedStartup.promise
    const interrupted = s.command(prepare)
    await tick(1, 11000)
    await tick(2)
    suspendedStartup.resolve()
    await interrupted
    await tick()
    assert.equal(s.state().enabled, false)
    const paused = s.state().runs[0]
    assert.equal(paused.status, 'paused')
    assert.match(paused.message, /主机休眠或时间跳变/)
  }))
