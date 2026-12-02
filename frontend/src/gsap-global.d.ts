// GSAP 3.12.5 + ScrollTrigger come from cdnjs (see index.html) and live on window.
// Only the parts usePageMotion uses are typed here. They may be missing if the CDN didn't load.
type MotionTargets = Element | Element[]
type MotionVars = Record<string, unknown>

interface GsapContext { add(fn: () => void): void; revert(): void }

interface Gsap {
  registerPlugin(...plugins: unknown[]): void
  context(fn: () => void, scope?: Element): GsapContext
  from(targets: MotionTargets, vars: MotionVars): unknown
  to(targets: MotionTargets, vars: MotionVars): unknown
  set(targets: MotionTargets, vars: MotionVars): unknown
}

interface ScrollTriggerStatic {
  batch(targets: Element[], vars: { start?: string; once?: boolean; onEnter?: (batch: Element[]) => void }): unknown
  refresh(): void
}

interface Window { gsap?: Gsap; ScrollTrigger?: ScrollTriggerStatic }
