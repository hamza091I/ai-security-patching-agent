import { useEffect, useRef, useState } from 'react'

/** True once the element scrolls near the screen. Used to load below-the-fold parts later. */
export function useInView<T extends Element>(margin = '200px') {
  const ref = useRef<T>(null)
  const [seen, setSeen] = useState(false)
  useEffect(() => {
    if (seen || !ref.current) return
    const observer = new IntersectionObserver(([entry]) => entry.isIntersecting && setSeen(true), { rootMargin: margin })
    observer.observe(ref.current)
    return () => observer.disconnect()
  }, [seen, margin])
  return { ref, seen }
}
