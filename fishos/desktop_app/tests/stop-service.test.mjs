// Real RobotService pipe protocol with a synthetic Python bridge; never starts ROS.
import assert from 'node:assert/strict'
import { mkdtemp, mkdir, readFile, readdir, writeFile, rm } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import ts from 'typescript'

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

test('explicit stop waits for the bridge reply and surfaces rejection/offline errors', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'fanmao-stop-'))
  let service
  try {
    await mkdir(join(dir, 'main'))
    await mkdir(join(dir, 'shared'))
    await mkdir(join(dir, 'tools'))
    await writeFile(join(dir, 'package.json'), '{"type":"commonjs"}')
    const sources = [
      'main/robot-service.ts',
      ...(await readdir('src/shared')).map((f) => `shared/${f}`),
    ]
    for (const path of sources.filter((f) => f.endsWith('.ts'))) {
      const source = await readFile(join('src', path), 'utf8')
      const compiled = ts.transpileModule(source, {
        compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS },
      })
      await writeFile(join(dir, path.replace(/\.ts$/, '.js')), compiled.outputText)
    }
    const require = createRequire(import.meta.url)
    const { RobotService } = require(join(dir, 'main/robot-service.js'))
    const { initialRobotState } = require(join(dir, 'shared/robot.js'))
    await writeFile(
      join(dir, 'state.json'),
      JSON.stringify({ ...initialRobotState, bridge: 'ready' }),
    )
    await writeFile(join(dir, 'tools/run-backend.sh'), 'exec /usr/bin/python3 -u tools/fake.py\n')
    await writeFile(
      join(dir, 'tools/fake.py'),
      `
import json, sys, time
state = json.load(open('state.json'))
print(json.dumps(dict(type='state', state=state)), flush=True)
for line in sys.stdin:
    request = json.loads(line)
    if request['method'] == 'shutdown':
        break
    if request['method'] != 'stop' or 'id' not in request:
        continue
    time.sleep(0.15)
    try:
        error = open('error.txt').read()
    except FileNotFoundError:
        error = ''
    print(json.dumps(dict(type='reply', id=request['id'], result=None, error=error)), flush=True)
`,
    )
    service = new RobotService(
      dir,
      () => {},
      () => {},
    )
    await assert.rejects(service.stopAndConfirm(), /设备服务尚未就绪/)
    service.start()
    const deadline = Date.now() + 3000
    while (service.state.bridge !== 'ready' && Date.now() < deadline) await delay(10)
    assert.equal(service.state.bridge, 'ready')
    let confirmed = false
    const stop = service.stopAndConfirm().then(() => {
      confirmed = true
    })
    await delay(30)
    assert.equal(confirmed, false, 'IPC must not acknowledge merely writing the request')
    await stop
    assert.equal(confirmed, true)
    await writeFile(join(dir, 'error.txt'), '模拟停止失败')
    await assert.rejects(service.stopAndConfirm(), /模拟停止失败/)
    await rm(join(dir, 'error.txt'))
    await service.stopAndConfirm()
  } finally {
    if (service) await service.shutdown()
    await rm(dir, { recursive: true, force: true })
  }
})
