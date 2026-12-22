import assert from 'node:assert/strict'
import { mkdtemp, mkdir, writeFile, readFile, rm } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { test } from 'node:test'
import ts from 'typescript'

const js = ts.transpileModule(await readFile('src/main/monitor-service.ts', 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
}).outputText
const { MonitorService } = await import(
  `data:text/javascript;base64,${Buffer.from(js).toString('base64')}`
)

test('monitor IPC selection validation, response, pending cleanup, failure recovery and process shutdown', async () => {
  const root = await mkdtemp(join(tmpdir(), 'fanmao-monitor-service-'))
  await mkdir(join(root, 'tools'))
  const script = join(root, 'tools/run-monitor.sh')
  await writeFile(
    script,
    `exec /usr/bin/python3 -u -c '
import json, sys
for line in sys.stdin:
    req = json.loads(line)
    print(json.dumps(dict(id=req["id"], result=dict(resources=[], capturedAt=1, graphAt=1, domainId=187, detail=None, sample=None, truncated=False, error=""))), flush=True)
'`,
  )
  const service = new MonitorService(root)
  try {
    await assert.rejects(service.read({ kind: 'topic', name: 'invalid' }, false), /无效资源/)
    const result = await service.read(null, true)
    assert.equal(result.domainId, 187)
    assert.equal(service.snapshot, result)
    service.stop()
    assert.equal(service.snapshot, null)
    await writeFile(script, 'exec sleep 60\n')
    const pending = service.read(null, false)
    await assert.rejects(service.read(null, false), /正在读取/)
    service.stop()
    await assert.rejects(pending, /退出运行监视/)
    await writeFile(script, 'echo "合成环境错误" >&2; exit 1\n')
    await assert.rejects(service.read(null, false), /运行监视已退出/)
  } finally {
    service.stop()
    await rm(root, { recursive: true, force: true })
  }
})
