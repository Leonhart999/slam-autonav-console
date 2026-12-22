import assert from 'node:assert/strict'
import test from 'node:test'
import { readdirSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'
import { loadSource } from './load-source.mjs'

const { robotMessages } = loadSource('../src/robot/messages.ts')

function flatten(value, prefix = '', out = new Set()) {
  for (const [key, item] of Object.entries(value)) {
    const name = prefix ? `${prefix}.${key}` : key
    if (item && typeof item === 'object') flatten(item, name, out)
    else out.add(name)
  }
  return out
}

const zh = flatten(robotMessages['zh-CN'])
const en = flatten(robotMessages.en)

test('robot UI messages: zh-CN and en have exactly the same keys', () => {
  assert.deepEqual([...zh].sort(), [...en].sort())
})

test('robot UI messages: dynamic key families are complete', () => {
  const families = {
    'control.source': ['discovery', 'config', 'cached', 'connection', 'unknown'],
    'control.service': ['owned', 'external', 'stopped', 'failed'],
    'control.battery': ['label', 'waiting', 'absent', 'ambiguous', 'invalid'],
    'rmap.status': ['idle', 'starting', 'running', 'stopping', 'stopped', 'error'],
    'regions.hint': ['pan', 'draw', 'edit', 'target'],
    'regions.kind': ['work', 'keepout', 'speed'],
    'tasks.stage': ['idle', 'preparing', 'starting_localization', 'localizing', 'starting_navigation',
      'ready', 'stopping', 'error'],
    'tasks.auto': ['idle', 'waiting', 'requesting', 'searching', 'review', 'failed'],
    'tasks.outcome': ['preparing', 'enabling', 'sending', 'running', 'dwell', 'pausing', 'paused',
      'route_blocked', 'cancelling', 'succeeded', 'cancelled', 'failed', 'timed_out', 'interrupted'],
    'rmon.kind': ['node', 'topic', 'service', 'action'],
    'diag.envStatus': ['idle', 'running', 'success', 'error'],
  }
  for (const [family, items] of Object.entries(families)) {
    for (const item of items) {
      assert.ok(zh.has(`${family}.${item}`), `missing zh ${family}.${item}`)
      assert.ok(en.has(`${family}.${item}`), `missing en ${family}.${item}`)
    }
  }
})

test('robot UI: every literal t(...) key used by robot components exists', () => {
  const root = fileURLToPath(new URL('..', import.meta.url))
  const files = [
    ...readdirSync(join(root, 'src/robot')).filter((f) => /\.(ts|vue)$/.test(f)).map((f) => join(root, 'src/robot', f)),
    ...readdirSync(join(root, 'src/views/robot')).filter((f) => f.endsWith('.vue')).map((f) => join(root, 'src/views/robot', f)),
  ]
  const missing = []
  for (const file of files) {
    const source = readFileSync(file, 'utf8')
    for (const match of source.matchAll(/\bt\('([A-Za-z0-9_.-]+)'\)/g)) {
      if (!zh.has(match[1])) missing.push(`${file.split('/').slice(-2).join('/')}: ${match[1]}`)
    }
  }
  assert.deepEqual(missing, [])
})
