import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import ts from 'typescript'

const source = await readFile('src/shared/calibration.ts', 'utf8')
const js = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.ESNext },
}).outputText
const { createSample, appendSample, recommendation, parseCalibrationHistory } = await import(
  `data:text/javascript;base64,${Buffer.from(js).toString('base64')}`
)
const pose = (x = 0, y = 0, yaw = 0) => ({ x, y, yaw, linear: 0, angular: 0 })
const geometry = { wheel_diameter: 65, wheel_distance: 180 }
function straight() {
  let sample = createSample('distance', geometry, pose(10, 20, Math.PI / 2), 1000, 'test')
  for (let i = 1; i <= 10; i++)
    sample = appendSample(sample, pose(10, 20 + i * 0.105, Math.PI / 2), 1000 + i * 100)
  return { ...sample, status: 'complete', endedAt: 2000 }
}
test('distance correction uses initial robot heading, physical measurement and firmware precision', () => {
  const sample = straight()
  const result = recommendation(sample, 1)
  assert.ok(Math.abs(sample.distance - 1.05) < 1e-8)
  assert.equal(result.key, 'wheel_diameter')
  assert.equal(result.value, 62)
  assert.ok(Math.abs(result.error - 5) < 1e-8)
  assert.deepEqual(parseCalibrationHistory(JSON.stringify([sample])), [sample])
  assert.throws(() => recommendation({ ...sample, status: 'interrupted' }, 1), /有效采集/)
  assert.throws(() => recommendation(sample, 0.5), /20%/)
  assert.throws(() => recommendation({ ...sample, travel: 3 }, 1), /折返/)
})
test('rotation unwraps across ±π and full revolutions, clockwise and counterclockwise', () => {
  for (const sign of [-1, 1]) {
    let sample = createSample('rotation', geometry, pose(), 1000, 'turn')
    for (let i = 1; i <= 24; i++) {
      const angle = (sign * i * 2 * Math.PI) / 24
      sample = appendSample(
        sample,
        pose(0, 0, Math.atan2(Math.sin(angle), Math.cos(angle))),
        1000 + i * 100,
      )
    }
    sample = { ...sample, status: 'complete', endedAt: 3400 }
    assert.ok(Math.abs(Math.abs(sample.angle) - 2 * Math.PI) < 1e-8)
    assert.equal(recommendation(sample, 360).value, 180)
    assert.ok(Math.abs(recommendation(sample, 350).value - 185.1) < 0.01)
    assert.throws(() => recommendation({ ...sample, totalAngle: 20 }, 360), /反向/)
  }
})
test('odom reset, gaps, invalid data, oversized corrections and corrupt records are rejected', () => {
  const sample = createSample('distance', geometry, pose(), 1000, 'invalid')
  assert.throws(() => appendSample(sample, pose(2), 1100), /跳变/)
  assert.throws(() => appendSample(sample, pose(), 3000), /中断/)
  assert.throws(() => appendSample(sample, pose(NaN), 1100), /跳变/)
  assert.throws(() => parseCalibrationHistory('{bad'))
  assert.throws(() => parseCalibrationHistory(JSON.stringify([{ id: 'bad' }])), /无效/)
  assert.throws(() => recommendation(straight(), NaN), /测量值/)
  const drift = { ...straight(), kind: 'drift', lateral: -0.015 }
  assert.equal(recommendation(drift, -0.02).key, null)
  assert.ok(Math.abs(recommendation(drift, -0.02).error - 0.005) < 1e-8)
})
