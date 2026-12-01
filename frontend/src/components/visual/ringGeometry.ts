// Points on a torus (a ring), plus the 3D maths to turn and project them.
// Kept separate from the component so it can be unit tested.

export type Point = { x: number; y: number; z: number; nx: number; ny: number; nz: number }

export function torusPoints(major = 128, minor = 18, R = 1, r = 0.24): Point[] {
  const points: Point[] = []
  for (let i = 0; i < major; i++) {
    const u = (i / major) * Math.PI * 2
    for (let j = 0; j < minor; j++) {
      const v = (j / minor) * Math.PI * 2
      const cx = Math.cos(u), sx = Math.sin(u), cv = Math.cos(v), sv = Math.sin(v)
      points.push({ x: (R + r * cv) * cx, y: r * sv, z: (R + r * cv) * sx, nx: cv * cx, ny: sv, nz: cv * sx })
    }
  }
  return points
}

/** Rotate around X (tilt) then Y (spin). Returns [x, y, z]. */
export function rotate(x: number, y: number, z: number, tilt: number, spin: number): [number, number, number] {
  const cy = Math.cos(spin), sy = Math.sin(spin)
  const x1 = x * cy + z * sy
  const z1 = -x * sy + z * cy
  const ct = Math.cos(tilt), st = Math.sin(tilt)
  return [x1, y * ct - z1 * st, y * st + z1 * ct]
}

/** Simple perspective: things further away get smaller. */
export function project(x: number, y: number, z: number, size: number, distance = 3.2) {
  const scale = distance / (distance + z)
  return { sx: size / 2 + x * scale * size * 0.34, sy: size / 2 + y * scale * size * 0.34, scale }
}

export const easeOut = (t: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3)
