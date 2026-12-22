import assert from 'node:assert/strict'
import { readFile, mkdtemp, rm, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { test } from 'node:test'
import ts from 'typescript'
const js = ts.transpileModule(await readFile('src/main/patrol-service.ts', 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
}).outputText
const { PatrolService } = await import(
  `data:text/javascript;base64,${Buffer.from(js).toString('base64')}`
)
const plan = (name = '日常巡检') => ({
  id: '',
  name,
  enabled: true,
  goal: {
    path: '/map.yaml',
    mapRevision: 'm1',
    revision: 'r1',
    timeout: 180,
    totalTimeout: 1800,
    repeat: 1,
    waypoints: [
      { regionId: 'a', dwell: 5, capture: true },
      { regionId: 'park', dwell: 0 },
    ],
  },
  schedule: { kind: 'daily', times: ['09:00'], minutes: 1, at: '' },
  limit: 3,
  failure: 'abort',
  bag: true,
  video: false,
  count: 0,
  lastSlot: '',
  nextAt: null,
})
async function fixture(fn) {
  const dir = await mkdtemp(join(tmpdir(), 'fanmao-patrol-'))
  let now = new Date(2026, 9, 8, 8, 59, 59).getTime()
  let reason = ''
  let tasks = new Map()
  let starts = []
  let cancels = []
  let skips = []
  const file = join(dir, 'patrol.json')
  const deps = {
    check: () => reason,
    start: async (p) => {
      const id = `task-${starts.length + 1}`
      starts.push(p.name)
      tasks.set(id, {
        id,
        status: 'running',
        name: p.name,
        startedAt: now,
        endedAt: null,
        message: '执行中',
      })
      return id
    },
    task: (id) => tasks.get(id) ?? null,
    cancel: async (id) => {
      cancels.push(id)
      tasks.get(id).status = 'cancelled'
    },
    skip: async (id) => {
      skips.push(id)
      tasks.get(id).status = 'running'
    },
  }
  const s = new PatrolService(file, deps, () => now)
  try {
    await fn({
      s,
      file,
      deps,
      tasks,
      starts,
      cancels,
      skips,
      setTime: (v) => (now = v),
      advance: (v) => (now += v),
      setReason: (v) => (reason = v),
      clock: () => now,
    })
  } finally {
    s.stop()
    await rm(dir, { recursive: true, force: true })
  }
}
test('daily schedules deduplicate, serialize simultaneous plans, stop at limit, and persist disarmed', () =>
  fixture(async (f) => {
    f.s.save(plan('A'))
    f.s.save(plan('B'))
    f.s.arm(true)
    f.advance(1000)
    await f.s.tick()
    assert.deepEqual(f.starts, ['A'])
    f.advance(1000)
    await f.s.tick()
    assert.deepEqual(f.starts, ['A'])
    f.tasks.get('task-1').status = 'succeeded'
    f.advance(1000)
    await f.s.tick()
    assert.deepEqual(f.starts, ['A', 'B'])
    const restored = new PatrolService(f.file, f.deps, f.clock)
    assert.equal(restored.state().armed, false)
    assert.equal(restored.state().runs[0].status, 'interrupted')
    assert.equal(restored.state().plans.length, 2)
    restored.stop()
  }))
test('blocked startup records reason and never issues a goal; faults cancel own task and disarm', () =>
  fixture(async (f) => {
    const p = f.s.save(plan()).plans[0]
    f.setReason('雷达过期')
    assert.throws(() => f.s.arm(true), /雷达/)
    await f.s.run(p.id)
    assert.equal(f.s.state().runs[0].status, 'blocked')
    assert.equal(f.starts.length, 0)
    f.setReason('')
    await f.s.run(p.id)
    f.s.arm(true)
    f.setReason('定位失效')
    f.advance(1000)
    await f.s.tick()
    assert.deepEqual(f.cancels, ['task-1'])
    assert.equal(f.s.state().armed, false)
    f.advance(1000)
    await f.s.tick()
    assert.equal(f.s.state().runs[0].status, 'cancelled')
  }))
test('skip applies only after station failure checking finishes; sensor errors always cancel', () =>
  fixture(async (f) => {
    const p = f.s.save({ ...plan(), failure: 'skip' }).plans[0]
    await f.s.run(p.id)
    f.tasks.get('task-1').status = 'route_blocked'
    f.tasks.get('task-1').routeChecking = true
    await f.s.tick()
    assert.equal(f.cancels.length, 0)
    assert.equal(f.skips.length, 0)
    f.tasks.get('task-1').routeChecking = false
    await f.s.tick()
    assert.deepEqual(f.skips, ['task-1'])
    f.tasks.get('task-1').status = 'route_blocked'
    f.setReason('底盘断开')
    await f.s.tick()
    assert.equal(f.cancels.length, 1)
  }))
test('sleep/restart do not replay missed slots; malformed and corrupt data fail closed', () =>
  fixture(async (f) => {
    f.s.save(plan())
    f.s.arm(true)
    f.advance(120000)
    await f.s.tick()
    assert.equal(f.starts.length, 0)
    await f.s.tick()
    assert.equal(f.starts.length, 0)
    assert.throws(
      () => f.s.save({ ...plan(), schedule: { kind: 'daily', times: ['25:00'] } }),
      /无效/,
    )
    assert.throws(() => f.s.save({ ...plan(), video: true, bag: false }), /无效/)
    assert.throws(() => f.s.save({ ...plan(), goal: { ...plan().goal, waypoints: [] } }), /无效/)
    await writeFile(f.file, 'broken')
    const restored = new PatrolService(f.file, f.deps, f.clock)
    assert.ok(restored.state().error)
    assert.throws(() => restored.arm(true), /读取失败/)
    restored.stop()
  }))
test('interval and once schedules trigger once; explicit cancellation pauses scheduling', () =>
  fixture(async (f) => {
    f.s.save({ ...plan(), schedule: { kind: 'interval', minutes: 1, times: [], at: '' } })
    f.s.arm(true)
    f.advance(60000)
    await f.s.tick()
    assert.equal(f.starts.length, 1)
    await f.s.cancel()
    assert.equal(f.s.state().armed, false)
    await f.s.tick()
    f.s.save({
      ...plan('once'),
      schedule: {
        kind: 'once',
        at: new Date(f.clock() + 1000).toISOString(),
        times: [],
        minutes: 1,
      },
    })
    f.s.arm(true)
    f.advance(1000)
    await f.s.tick()
    assert.equal(f.starts.length, 2)
    f.tasks.get('task-2').status = 'succeeded'
    await f.s.tick()
    await f.s.tick()
    assert.equal(f.starts.length, 2)
  }))
test('concurrent manual starts cannot double-send and cancellation during startup is honored', () =>
  fixture(async (f) => {
    let release
    f.deps.start = async () => {
      await new Promise((r) => (release = r))
      f.tasks.set('delayed', { id: 'delayed', status: 'running' })
      return 'delayed'
    }
    const p = f.s.save(plan()).plans[0]
    const pending = f.s.run(p.id)
    await assert.rejects(f.s.run(p.id), /已有/)
    await f.s.cancel()
    release()
    await pending
    assert.deepEqual(f.cancels, ['delayed'])
    assert.equal(f.s.state().armed, false)
  }))
test('return parking appends a stop without mutating the route, deduplicates last stop and rejects excess stations', async () => {
  const js = ts.transpileModule(await readFile('src/shared/patrol-goal.ts', 'utf8'), {
    compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
  }).outputText
  const { patrolGoal } = await import(
    `data:text/javascript;base64,${Buffer.from(js).toString('base64')}`
  )
  const p = { ...plan(), parking: { regionId: 'start', name: '入口' } }
  const goal = patrolGoal(p)
  assert.equal(goal.waypoints.length, 3)
  assert.deepEqual(goal.waypoints.at(-1), { regionId: 'start', dwell: 0, capture: false })
  assert.equal(p.goal.waypoints.length, 2)
  assert.equal(
    patrolGoal({ ...p, parking: { regionId: 'park', name: '停车点' } }).waypoints.length,
    2,
  )
  assert.throws(
    () =>
      patrolGoal({
        ...p,
        goal: {
          ...p.goal,
          waypoints: Array.from({ length: 20 }, () => ({ regionId: 'a', dwell: 0 })),
        },
      }),
    /20/,
  )
})
test('waiting for recording finalization keeps the next plan queued', () =>
  fixture(async (f) => {
    let available = false
    f.deps.available = async () => available
    f.s.save(plan())
    f.s.arm(true)
    f.advance(1000)
    await f.s.tick()
    assert.equal(f.starts.length, 0)
    available = true
    f.advance(1000)
    await f.s.tick()
    assert.equal(f.starts.length, 1)
  }))
