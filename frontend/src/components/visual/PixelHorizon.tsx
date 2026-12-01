import { useEffect, useRef } from 'react'

const CELL = 8

/** A ridge line made from a few sine waves, so the mountains look natural but stay the same every time. */
function ridge(col: number, cols: number, height: number, seed: number) {
  const t = col / cols
  return height * (0.5 + 0.22 * Math.sin(t * 7 + seed) + 0.12 * Math.sin(t * 17 + seed * 2) + 0.06 * Math.sin(t * 41 + seed * 3))
}

/**
 * Full-screen dusk made of pixels: a few stars, two mountain ranges, and broken
 * pixels along the ridges that keep getting mended. Pauses when the tab is hidden.
 */
export function PixelHorizon() {
  const canvas = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const el = canvas.current
    const ctx = el?.getContext('2d')
    if (!el || !ctx) return
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    let cols = 0, rows = 0, raf = 0, frame = 0
    let far: number[] = [], near: number[] = []
    let stars: { c: number; r: number; a: number }[] = []
    let broken = new Map<number, number>()   // cell index -> 1 broken, or heal glow 0..1 (negative)

    const resize = () => {
      const ratio = Math.min(window.devicePixelRatio || 1, 2)
      el.width = el.clientWidth * ratio
      el.height = el.clientHeight * ratio
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0)
      cols = Math.ceil(el.clientWidth / CELL)
      rows = Math.ceil(el.clientHeight / CELL)
      far = Array.from({ length: cols }, (_, c) => Math.round(rows * 0.42 + ridge(c, cols, rows * 0.22, 1.3)))
      near = Array.from({ length: cols }, (_, c) => Math.round(rows * 0.62 + ridge(c, cols, rows * 0.2, 4.1)))
      stars = Array.from({ length: Math.round(cols * rows * 0.006) }, () => ({ c: Math.floor(Math.random() * cols), r: Math.floor(Math.random() * rows * 0.5), a: Math.random() }))
      broken = new Map()
      for (let i = 0; i < cols * 0.25; i++) breakOne()
    }

    const breakOne = () => {
      const c = Math.floor(Math.random() * cols)
      const onNear = Math.random() < 0.6
      const r = (onNear ? near[c] : far[c]) + Math.floor(Math.random() * 3)
      broken.set(r * cols + c, 1)
    }

    const draw = () => {
      ctx.clearRect(0, 0, el.clientWidth, el.clientHeight)
      for (const s of stars) {
        ctx.fillStyle = `rgba(220, 216, 255, ${0.15 + 0.5 * s.a})`
        ctx.fillRect(s.c * CELL + 3, s.r * CELL + 3, 2, 2)
      }
      for (let c = 0; c < cols; c++) {
        for (let r = far[c]; r < rows; r++) {
          const inNear = r >= near[c]
          const depth = (r - (inNear ? near[c] : far[c])) / rows
          ctx.fillStyle = inNear ? `rgba(12, 12, 28, ${0.94 - depth * 0.2})` : `rgba(34, 30, 60, ${0.5 - depth * 0.45})`
          ctx.fillRect(c * CELL, r * CELL, CELL - 1, CELL - 1)
        }
        // A soft lit edge on each ridge, like the last light of the evening.
        ctx.fillStyle = 'rgba(184, 177, 255, 0.18)'
        ctx.fillRect(c * CELL, far[c] * CELL, CELL - 1, CELL - 1)
        ctx.fillStyle = 'rgba(184, 177, 255, 0.10)'
        ctx.fillRect(c * CELL, near[c] * CELL, CELL - 1, CELL - 1)
      }
      for (const [index, value] of broken) {
        const c = index % cols, r = Math.floor(index / cols)
        ctx.fillStyle = value > 0 ? `rgba(238, 107, 130, ${0.35 + Math.random() * 0.4})` : `rgba(255, 255, 255, ${-value})`
        ctx.fillRect(c * CELL + 1, r * CELL + 1, CELL - 3, CELL - 3)
      }
    }

    const tick = () => {
      frame++
      if (frame % 20 === 0) {
        const keys = [...broken.entries()].filter(([, v]) => v > 0).map(([k]) => k)
        const fix = keys[Math.floor(Math.random() * keys.length)]
        if (fix !== undefined) broken.set(fix, -1)   // mended: starts glowing white
        breakOne()
      }
      for (const [k, v] of broken) if (v < 0) { const next = v + 0.02; if (next >= 0) broken.delete(k); else broken.set(k, next) }
      for (const s of stars) s.a = Math.min(1, Math.max(0, s.a + (Math.random() - 0.5) * 0.04))
      if (frame % 2 === 0) draw()
      raf = requestAnimationFrame(tick)
    }

    resize(); draw()
    if (!still) raf = requestAnimationFrame(tick)
    const onResize = () => { resize(); draw() }
    const onVisibility = () => { cancelAnimationFrame(raf); if (!document.hidden && !still) raf = requestAnimationFrame(tick) }
    window.addEventListener('resize', onResize)
    document.addEventListener('visibilitychange', onVisibility)
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', onResize); document.removeEventListener('visibilitychange', onVisibility) }
  }, [])
  return <canvas ref={canvas} className="pixel-horizon" aria-hidden />
}
