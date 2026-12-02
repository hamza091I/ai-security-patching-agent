import { useEffect, useRef } from 'react'
import { easeOut, project, rotate, torusPoints } from './ringGeometry'
import { useT } from '../../i18n/I18nProvider'

/**
 * Tarmeem's hero object: a ring made of pixels. A few pixels are broken (red)
 * and get mended one by one (they flash white). Drag to spin it.
 * It assembles itself once when it appears, then turns slowly.
 */
export function MendRing({ size = 420, label }: { size?: number; label?: string }) {
  const { t } = useT()
  const canvas = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const el = canvas.current
    const ctx = el?.getContext('2d')
    if (!el || !ctx) return
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const ratio = Math.min(window.devicePixelRatio || 1, 2)
    el.width = size * ratio
    el.height = size * ratio
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0)

    const points = torusPoints()
    const state = points.map(() => ({ broken: Math.random() < 0.035, heal: 0, scatter: [(Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6] }))
    let tilt = 0.82, spin = 0.6, velocity = 0.004
    let dragging = false, lastX = 0, lastY = 0, raf = 0, frame = 0
    const born = performance.now()

    const draw = () => {
      ctx.clearRect(0, 0, size, size)
      const assemble = still ? 1 : easeOut((performance.now() - born) / 1400)
      const rows = points.map((p, i) => {
        const s = state[i].scatter
        const [x, y, z] = rotate(p.x + s[0] * (1 - assemble), p.y + s[1] * (1 - assemble), p.z + s[2] * (1 - assemble), tilt, spin)
        const [, , nz] = rotate(p.nx, p.ny, p.nz, tilt, spin)
        return { i, x, y, z, light: 0.35 + 0.65 * Math.max(0, -nz) }
      }).sort((a, b) => b.z - a.z)  // far pixels first, near ones on top
      for (const row of rows) {
        const { sx, sy, scale } = project(row.x, row.y, row.z, size)
        const cell = state[row.i]
        const px = Math.max(1.2, 3.3 * scale * (size / 380))
        if (cell.broken) {
          ctx.fillStyle = `rgba(238, 107, 130, ${0.55 + 0.35 * Math.random()})`
        } else if (cell.heal > 0) {
          ctx.fillStyle = `rgba(255, 255, 255, ${0.6 + cell.heal * 0.4})`
          ctx.shadowColor = 'rgba(255,255,255,0.8)'
          ctx.shadowBlur = 10 * cell.heal
        } else {
          const l = Math.round(150 + 105 * row.light)
          ctx.fillStyle = `rgba(${l - 20}, ${l - 26}, ${Math.min(255, l + 20)}, ${0.35 + 0.65 * row.light})`
        }
        ctx.fillRect(sx - px / 2, sy - px / 2, px, px)
        ctx.shadowBlur = 0
      }
    }

    const tick = () => {
      frame++
      if (!dragging) { spin += velocity; velocity += (0.004 - velocity) * 0.02 }
      if (frame % 24 === 0) {
        // Mend one broken pixel, break one somewhere else: the repair never stops.
        const broken = state.map((c, i) => (c.broken ? i : -1)).filter((i) => i >= 0)
        const fix = broken[Math.floor(Math.random() * broken.length)]
        if (fix !== undefined) { state[fix].broken = false; state[fix].heal = 1 }
        const next = state[Math.floor(Math.random() * state.length)]
        if (!next.heal) next.broken = true
      }
      for (const cell of state) if (cell.heal > 0) cell.heal = Math.max(0, cell.heal - 0.02)
      draw()
      raf = requestAnimationFrame(tick)
    }

    const down = (e: PointerEvent) => { dragging = true; lastX = e.clientX; lastY = e.clientY; el.setPointerCapture(e.pointerId) }
    const move = (e: PointerEvent) => {
      if (!dragging) return
      velocity = (e.clientX - lastX) * 0.01
      spin += velocity
      tilt = Math.min(1.5, Math.max(0.2, tilt + (e.clientY - lastY) * 0.006))
      lastX = e.clientX; lastY = e.clientY
      if (still) draw()
    }
    const up = () => { dragging = false }
    const key = (e: KeyboardEvent) => {
      if (e.key === 'ArrowLeft') spin -= 0.2
      else if (e.key === 'ArrowRight') spin += 0.2
      else return
      e.preventDefault(); draw()
    }
    const visibility = () => { cancelAnimationFrame(raf); if (!document.hidden && !still) raf = requestAnimationFrame(tick) }

    draw()
    if (!still) raf = requestAnimationFrame(tick)
    el.addEventListener('pointerdown', down)
    el.addEventListener('pointermove', move)
    el.addEventListener('pointerup', up)
    el.addEventListener('pointercancel', up)
    el.addEventListener('keydown', key)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      cancelAnimationFrame(raf)
      el.removeEventListener('pointerdown', down); el.removeEventListener('pointermove', move)
      el.removeEventListener('pointerup', up); el.removeEventListener('pointercancel', up)
      el.removeEventListener('keydown', key); document.removeEventListener('visibilitychange', visibility)
    }
  }, [size])

  return (
    <div className="mend-ring" style={{ width: size, height: size }}>
      <canvas ref={canvas} style={{ width: size, height: size }} tabIndex={0} role="img" aria-label={label ?? t('A ring of pixels being repaired. Drag to rotate.')} />
      <span className="drag-hint" aria-hidden>{t('Drag')}</span>
    </div>
  )
}
