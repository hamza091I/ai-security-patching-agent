import { RefObject, useLayoutEffect } from 'react'

/**
 * Smooth entrance and scroll reveals with GSAP + ScrollTrigger.
 *
 * GSAP loads from cdnjs in index.html (with an integrity hash). If it didn't load,
 * or the person asked their system for less motion, nothing moves and the page looks
 * exactly the same. Elements that show up later (data, lazy pages) are picked up too.
 */

// What slides in as soon as a page opens.
const ENTRANCE = '.hero > *, .home-hero > *, .page-head, .auth-card > *, .auth-stage > :not(.ring-stage)'
// What rises into view as you scroll down to it.
const ON_SCROLL = '.panel, .stat, .flip, .marquee, .feature, .checklist > *, .legal section'
const SEEN = 'motionSeen'

export function usePageMotion(container: RefObject<HTMLElement | null>) {
  useLayoutEffect(() => {
    const root = container.current
    const { gsap, ScrollTrigger } = window
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (!root || !gsap || !ScrollTrigger || still) return
    gsap.registerPlugin(ScrollTrigger)
    const ctx = gsap.context(() => {}, root)

    const fresh = (selector: string) => Array.from(root.querySelectorAll<HTMLElement>(selector)).filter((el) => {
      if (el.dataset[SEEN]) return false
      el.dataset[SEEN] = '1'
      return true
    })

    const animateNew = () => ctx.add(() => {
      const first = fresh(ENTRANCE)
      if (first.length) {
        gsap.from(first, { opacity: 0, y: 18, duration: 0.6, ease: 'power3.out', stagger: 0.06, clearProps: 'opacity,transform' })
      }
      const later = fresh(ON_SCROLL)
      if (!later.length) return
      gsap.set(later, { opacity: 0, y: 28 })
      ScrollTrigger.batch(later, {
        start: 'top 92%',
        once: true,
        onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, duration: 0.7, ease: 'power3.out', stagger: 0.08, clearProps: 'opacity,transform' }),
      })
      ScrollTrigger.refresh()
    })

    animateNew()
    // MutationObserver callbacks run before the next paint, so new content never flashes.
    const watcher = new MutationObserver(animateNew)
    watcher.observe(root, { childList: true, subtree: true })
    return () => { watcher.disconnect(); ctx.revert() }
  }, [container])
}
