import assert from 'node:assert/strict'
import { test } from 'node:test'
import { EventEmitter } from 'node:events'
import { execFileSync } from 'node:child_process'
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { resolve, join, extname } from 'node:path'
import { createServer } from 'node:http'
import ts from 'typescript'
import { chromium } from 'playwright'
import { installTaskFixture } from './task-fixture.mjs'

const dir = await mkdtemp(join(tmpdir(), 'fanmao-env-test-'))
const source = await readFile('src/main/environment-service.ts', 'utf8')
await writeFile(
  join(dir, 'service.mjs'),
  ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
  }).outputText,
)
const { EnvironmentService } = await import(join(dir, 'service.mjs'))
const root = resolve('..')
const missing = ['interfaces', 'agent', 'system', 'lidar', 'nav', 'ros'].map((action) => ({
  id: action,
  label: action,
  status: 'missing',
  action,
  detail: 'missing',
}))
const report = {
  supported: true,
  system: 'Ubuntu 22.04',
  workspace: '/tmp/test-workspace',
  checkedAt: '',
  items: missing,
}

test('install is serialized, orders dependencies, restores results and limits log output', async () => {
  const launches = []
  const launch = (...args) => {
    launches.push(args)
    return new EventEmitter()
  }
  const profile = join(dir, 'profile')
  const service = new EnvironmentService(root, profile, launch)
  service.check = async () => report
  const first = service.install()
  await assert.rejects(service.install(), /重复/)
  const job = await first
  assert.equal(job.status, 'running')
  assert.deepEqual(launches[0][1].slice(4), [
    'ros',
    'system',
    'nav',
    'agent',
    'lidar',
    'interfaces',
  ])
  const stateDir = launches[0][1][3]
  await writeFile(join(stateDir, 'started'), String(process.pid))
  await assert.rejects(service.install(), /重复/)
  assert.equal(service.busy, true)
  await writeFile(join(stateDir, 'install.log'), 'x'.repeat(50000))
  await writeFile(
    join(stateDir, 'progress.json'),
    JSON.stringify({ step: 4, total: 7, action: 'agent' }),
  )
  const snapshot = await service.state()
  assert.equal(snapshot.log.length, 24000)
  assert.deepEqual(snapshot.progress, { step: 4, total: 7, label: '底盘 Agent' })
  const activeRestore = new EnvironmentService(root, profile, launch)
  activeRestore.check = async () => report
  await Promise.all([activeRestore.state(), assert.rejects(activeRestore.install(), /重复/)])
  assert.equal(launches.length, 1)
  await writeFile(join(stateDir, 'result'), '1')
  assert.equal((await service.state()).status, 'error')
  const restored = new EnvironmentService(root, profile, launch)
  assert.equal((await restored.state()).status, 'error')
  await writeFile(join(stateDir, 'result'), '0')
  const completed = new EnvironmentService(root, profile, launch)
  assert.equal((await completed.state()).status, 'success')
  await rm(stateDir, { recursive: true })
})

test('unsupported, satisfied and busy robot plans never launch a terminal', async () => {
  let launches = 0
  const service = new EnvironmentService(root, undefined, () => {
    launches++
    return new EventEmitter()
  })
  service.check = async () => ({ ...report, supported: false })
  await assert.rejects(service.install(), /Ubuntu/)
  service.check = async () => ({ ...report, items: [] })
  await assert.rejects(service.install(), /无需安装/)
  service.check = async () => report
  await assert.rejects(
    service.install(() => {
      throw new Error('robot active')
    }),
    /robot active/,
  )
  assert.equal(launches, 0)
})

test('readonly checker reports real host and missing separate Agent without creating workspace', () => {
  const path = join(dir, 'missing-agent')
  const data = JSON.parse(
    execFileSync('/usr/bin/python3', [join(root, 'tools/check-desktop-environment.py')], {
      env: { ...process.env, FISHBOT_DESKTOP_WS: path },
      encoding: 'utf8',
    }),
  )
  assert.equal(data.items.length, 6)
  assert.equal(data.items.find((item) => item.id === 'agent').status, 'missing')
  assert.equal(data.workspace, path)
  assert.throws(() => execFileSync('test', ['-e', path]))
})

test('installer dry run preserves Agent parameters and never executes installation', async () => {
  const state = await mkdtemp(join(dir, 'dry-run-'))
  const workspace = join(dir, 'agent with spaces')
  await (await import('node:fs/promises')).mkdir(join(workspace, 'bin'), { recursive: true })
  await writeFile(
    join(workspace, 'bin/config.sh'),
    'FISHBOT_ROBOT_IP=192.168.1.42\nFISHBOT_AGENT_PORT=8999\nFISHBOT_DOMAIN_ID=17\n',
  )
  const output = execFileSync(
    '/bin/bash',
    [
      join(root, 'scripts/install-desktop-environment.sh'),
      '--dry-run',
      state,
      'ros',
      'system',
      'nav',
      'agent',
      'lidar',
      'interfaces',
    ],
    { env: { ...process.env, FISHBOT_DESKTOP_WS: workspace }, encoding: 'utf8' },
  )
  assert.match(output, /--skip-upgrade/)
  assert.match(output, /check-desktop-environment.py --verify/)
  assert.match(output, /--no-remove/)
  assert.match(output, /--mirror official/)
  assert.match(output, /--bundled/)
  assert.match(output, /--robot-ip 192.168.1.42 --port 8999 --domain-id 17/)
  await assert.rejects(readFile(join(state, 'result')))
  await assert.rejects(readFile(join(state, 'install.log')))
  assert.throws(() =>
    execFileSync('/bin/bash', [
      join(root, 'scripts/install-desktop-environment.sh'),
      '--dry-run',
      state,
      'arbitrary-command',
    ]),
  )
})

test(
  'environment UI reviews plan, tracks progress and refreshes after completion',
  { timeout: 60000 },
  async () => {
    const webRoot = resolve('out/renderer')
    const server = createServer(async (req, res) => {
      const file = resolve(webRoot, `.${req.url === '/' ? '/index.html' : req.url}`)
      if (!file.startsWith(webRoot + '/')) return res.writeHead(403).end()
      try {
        res.setHeader(
          'Content-Type',
          { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[extname(file)] ??
            'application/octet-stream',
        )
        res.end(await readFile(file))
      } catch {
        res.writeHead(404).end()
      }
    })
    await new Promise((done) => server.listen(0, '127.0.0.1', done))
    const browser = await chromium.launch({ headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 1280, height: 840 } })
      const errors = []
      page.on('pageerror', (error) => errors.push(error.message))
      await page.addInitScript(installTaskFixture)
      await page.addInitScript(
        ({ report }) => {
          window.envJob = { status: 'idle', message: '', log: '' }
          window.envReport = report
          window.envCalls = 0
          window.desktop.checkEnvironment = async () => window.envReport
          window.desktop.getEnvironmentInstallState = async () => window.envJob
          window.desktop.installEnvironment = async () => {
            window.envCalls++
            return (window.envJob = {
              status: 'running',
              message: '等待 sudo 验证',
              log: '模拟安装日志',
            })
          }
          const original = window.desktop.getRobotState
          window.desktop.getRobotState = async () => ({ ...(await original()), connected: false })
        },
        { report },
      )
      await page.goto(`http://127.0.0.1:${server.address().port}`)
      await page.getByRole('heading', { name: '运行诊断', exact: true }).waitFor()
      assert.equal(
        await page
          .getByRole('tab', { name: '运行环境', exact: true })
          .getAttribute('aria-selected'),
        'true',
      )
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '运行诊断', exact: true })
        .click()
      await page.getByRole('tab', { name: '运行环境', exact: true }).click()
      await page.getByText('6 项环境缺失或检查未通过', { exact: false }).waitFor()
      await page.getByRole('button', { name: '一键安装缺失环境', exact: true }).click()
      await page.getByLabel('安装计划').waitFor()
      await page.screenshot({ path: '/tmp/fanmao-environment-review.png', fullPage: true })
      assert.equal(await page.evaluate(() => window.envCalls), 0)
      await page.getByRole('button', { name: '确认并在终端安装', exact: true }).click()
      await page.getByText('模拟安装日志', { exact: true }).waitFor()
      assert.equal(
        await page.getByRole('button', { name: '安装中…', exact: true }).isDisabled(),
        true,
      )
      await page.waitForTimeout(1800)
      await page.evaluate(() => {
        window.envReport.items.forEach((item) => {
          item.status = 'ready'
        })
        window.envJob = { status: 'success', message: '安装完成', log: '完成' }
      })
      await page.getByText('所有软件环境检查通过', { exact: false }).waitFor()
      assert.equal(
        await page.getByRole('button', { name: '一键安装缺失环境', exact: true }).isDisabled(),
        true,
      )
      assert.deepEqual(errors, [])
    } finally {
      await browser.close()
      await new Promise((done) => server.close(done))
    }
  },
)

test.after(async () => {
  await rm(dir, { recursive: true, force: true })
})
