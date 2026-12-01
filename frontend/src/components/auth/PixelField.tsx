import { useEffect, useRef } from 'react'

/**
 * The sign-in background: a field of pixels where some are "broken" (dim,
 * flickering) and slowly get mended into place. It's what Tarmeem does to code.
 * Pauses when the tab is hidden and draws one still frame if motion is reduced.
 */
export function PixelField() {
  const canvas = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const el = canvas.current
    const ctx = el?.getContext('2d')
    if (!el || !ctx) return
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const SIZE = 14
    let cols = 0, rows = 0, frame = 0, raf = 0
    let cells: { broken: number; heal: number }[] = []

    const resize = () => {
      const ratio = Math.min(window.devicePixelRatio || 1, 2)
      el.width = el.clientWidth * ratio
      el.height = el.clientHeight * ratio
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0)
      cols = Math.ceil(el.clientWidth / SIZE)
      rows = Math.ceil(el.clientHeight / SIZE)
      cells = Array.from({ length: cols * rows }, () => ({ broken: Math.random() < 0.09 ? 1 : 0, heal: 0 }))
    }

    const draw = () => {
      ctx.clearRect(0, 0, el.clientWidth, el.clientHeight)
      for (let i = 0; i < cells.length; i++) {
        const x = (i % cols) * SIZE, y = Math.floor(i / cols) * SIZE
        const fade = Math.max(0, 1 - y / (rows * SIZE)) * 0.6 + 0.15  // brighter near the top
        const cell = cells[i]
        if (cell.broken) {
          const flicker = 0.25 + Math.random() * 0.35
          ctx.fillStyle = `rgba(224, 86, 107, ${flicker * fade})`
          ctx.fillRect(x + 4, y + 4, SIZE - 9, SIZE - 9)
        } else if (cell.heal > 0) {
          ctx.fillStyle = `rgba(238, 242, 248, ${cell.heal * fade})`
          ctx.fillRect(x + 2, y + 2, SIZE - 4, SIZE - 4)
          cell.heal = Math.max(0, cell.heal - 0.012)
        } else {
          ctx.fillStyle = `rgba(61, 77, 108, ${0.35 * fade})`
          ctx.fillRect(x + 2, y + 2, SIZE - 4, SIZE - 4)
        }
      }
    }

    const tick = () => {
      frame++
      if (!cells.length) { raf = requestAnimationFrame(tick); return }
      if (frame % 6 === 0) {
        // Mend one broken pixel and break another somewhere else.
        const broken = cells.map((c, i) => (c.broken ? i : -1)).filter((i) => i >= 0)
        const fix = broken[Math.floor(Math.random() * broken.length)]
        if (fix !== undefined) { cells[fix].broken = 0; cells[fix].heal = 1 }
        const breakAt = Math.floor(Math.random() * cells.length)
        if (cells[breakAt] && !cells[breakAt].heal) cells[breakAt].broken = 1
      }
      if (frame % 3 === 0) draw()
      raf = requestAnimationFrame(tick)
    }

    resize()
    draw()
    if (!still) raf = requestAnimationFrame(tick)
    const onVisibility = () => { cancelAnimationFrame(raf); if (!document.hidden && !still) raf = requestAnimationFrame(tick) }
    window.addEventListener('resize', resize)
    document.addEventListener('visibilitychange', onVisibility)
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', resize); document.removeEventListener('visibilitychange', onVisibility) }
  }, [])
  return <canvas ref={canvas} aria-hidden />
}
