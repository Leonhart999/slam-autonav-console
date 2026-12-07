import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import test from 'node:test'
import { loadSource, loadSfc, mountSetup } from './load-source.mjs'

const vue = createRequire(import.meta.url)('vue')
const pose = { x: 1, y: 2, yaw: 0 }

test('all coordinate commands send the exact map and opaque instance as query preconditions', async () => {
  const calls = []
  const { api } = loadSource('../src/api.ts', { './http': { request: (...args) => calls.push(args) } })
  const target = { map: 'map & 2', instance: 'boot:17' }
  await api.setInitialPose(pose, target)
  await api.sendGoal(pose, target)
  await api.startMission([pose, pose], target)
  assert.deepEqual(calls.map(([, path]) => new URL(path, 'http://test').pathname),
    ['/api/navigation/initial_pose', '/api/navigation/goal', '/api/navigation/mission'])
  for (const [, path] of calls) {
    const params = new URL(path, 'http://test').searchParams
    assert.equal(params.get('expected_map'), target.map)
    assert.equal(params.get('expected_instance'), target.instance)
  }
  assert.equal(calls[2][2].goals.length, 2)
})

test('same-map replacement clears the preview; fresh picks retain their original target', async t => {
  const sent = []
  const api = { sendGoal: (...args) => sent.push(args), mappingPresets: async () => [],
    navigationVariants: async () => ({ variants: [], default: '' }) }
  const component = loadSfc('../src/views/NavigationView.vue', {
    vue, 'vue-i18n': { useI18n: () => ({ t: k => k }) }, 'vue-router': { useRoute: () => ({ query: {} }) },
    'element-plus': {}, '@element-plus/icons-vue': {}, '@/api': { api }, '@/i18n': {}, '@/messages': {},
    '@/stores/status': { useStatusStore: () => ({ connected: true }) },
    '@/navigation/useMapAssets': { useMapAssets: () => ({ image: vue.ref({}) }) },
    '@/navigation/useCostmaps': { useCostmaps: () => ({}) },
    '@/composables/useQuery': { useQuery: () => ({ error: vue.ref(null), run: async () => {} }) },
    ...Object.fromEntries(['NavGrid2D', 'NavScene3D', 'NavigationImportDialog', 'InfoTip', 'WaypointPanel',
      'MapScenePanel'].map(name => [`@/components/${name}.vue`, {}])),
  }, { window: { addEventListener() {}, removeEventListener() {}, setTimeout() {} }, document: { hidden: true } })
  const { state, app } = mountSetup(vue, component)
  t.after(() => app.unmount())
  state.maps = [{ name: 'a' }]
  state.statusFresh = true
  state.nav = { state: 'running', map: 'a', instance: 'boot:1', tf_ok: true, ready: true }
  state.toggleTool('goal')
  state.onPick('goal', pose)
  assert.equal(state.pickPreview.target.instance, 'boot:1')
  state.nav = { ...state.nav, instance: 'boot:2' }
  await state.confirmPick()
  assert.equal(state.pickPreview, null)
  assert.equal(sent.length, 0)
  state.toggleTool('goal')
  state.onPick('goal', pose)
  await state.confirmPick()
  assert.equal(sent[0][1].instance, 'boot:2')
  assert.equal(sent[0][1].map, 'a')
})
