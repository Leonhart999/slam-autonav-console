import test from 'node:test'
import assert from 'node:assert/strict'
import { loadSource } from './load-source.mjs'

const { gridExtent, containsPoint, initialHeading, headingFromDrag, viewportPoint } =
  loadSource('../src/navigation/gridGeometry.ts')
const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} ≠ ${expected}`)

const grid = { origin: [2, 3, Math.PI / 2], width: 10, height: 4, resolution: 0.5 }

test('fit centers the rotated grid and encloses it', () => {
  const { cx, cy, width, height } = gridExtent(grid)
  close(cx, 1)
  close(cy, 5.5)
  close(width, 2)
  close(height, 5)
})

test('bounds use the rotated map rather than its axis-aligned dimensions', () => {
  assert.equal(containsPoint(grid, { x: 1, y: 5 }), true)
  assert.equal(containsPoint(grid, { x: 3, y: 4 }), false)
  assert.equal(containsPoint(grid, { x: 1, y: 8.1 }), false)
  assert.equal(containsPoint(grid, { x: NaN, y: 5 }), false)
})

test('a click faces the goal, but poses and close goals keep the robot heading', () => {
  const robot = { x: 1, y: 2, yaw: 0.25 }
  close(initialHeading({ x: 1, y: 3 }, robot, true), Math.PI / 2)
  close(initialHeading({ x: 1, y: 3 }, robot, false), 0.25)
  close(initialHeading({ x: 1, y: 2.01 }, robot, true), 0.25)
  close(initialHeading({ x: 1, y: 3 }, null, true), 0)
})

test('small pointer jitter preserves heading, and a drag overrides it', () => {
  const start = { x: 1, y: 2 }
  close(headingFromDrag(start, { x: 1, y: 2.02 }, 100, 0.25), 0.25)
  close(headingFromDrag(start, { x: 1, y: 1 }, 100, 0.25), -Math.PI / 2)
})

test('125% interface zoom maps pointer coordinates to layout pixels', () => {
  const p = viewportPoint({ x: 135, y: 82.5 }, { left: 10, top: 20, width: 500, height: 250 }, 400, 200)
  close(p.x, 100)
  close(p.y, 50)
})
