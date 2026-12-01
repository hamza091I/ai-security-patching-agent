import { describe, expect, it } from 'vitest'
import { project, rotate, torusPoints } from './ringGeometry'

describe('ring geometry', () => {
  it('builds a ring of pixels', () => {
    expect(torusPoints(10, 4)).toHaveLength(40)
  })
  it('rotating keeps the distance from the centre', () => {
    const [x, y, z] = rotate(1, 0.2, 0.3, 0.7, 1.9)
    expect(Math.hypot(x, y, z)).toBeCloseTo(Math.hypot(1, 0.2, 0.3), 6)
  })
  it('puts the centre of the ring in the middle of the canvas', () => {
    const p = project(0, 0, 0, 400)
    expect(p.sx).toBe(200)
    expect(p.sy).toBe(200)
  })
})
