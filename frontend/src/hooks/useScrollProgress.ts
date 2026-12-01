import { useEffect, useRef, useState } from 'react'

/**
 * How far an element has travelled through the screen: 0 when its top reaches
 * the bottom of the window, 1 when its bottom reaches the top. Only listens while visible.
 */
export function useScrollProgress<T extends HTMLElement>() {
  const ref = useRef<T>(null)
  const [progress, setProgress] = useState(0)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    let raf = 0
    const measure = () => {
      raf = 0
      const box = el.getBoundingClientRect()
      const total = box.height + window.innerHeight
      setProgress(Math.min(1, Math.max(0, (window.innerHeight - box.top) / total)))
    }
    const onScroll = () => { if (!raf) raf = requestAnimationFrame(measure) }
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { window.addEventListener('scroll', onScroll, { passive: true }); measure() }
      else window.removeEventListener('scroll', onScroll)
    })
    observer.observe(el)
    return () => { observer.disconnect(); window.removeEventListener('scroll', onScroll); cancelAnimationFrame(raf) }
  }, [])
  return { ref, progress }
}
