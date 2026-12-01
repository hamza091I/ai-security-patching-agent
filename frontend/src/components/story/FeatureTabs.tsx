import { useState } from 'react'
import { Segments } from '../charts/Segments'
import { MendRing } from '../visual/MendRing'

// The three steps of Tarmeem, each with one number that sums it up.
const STEPS = [
  { name: 'Scan', title: 'Findings that explain themselves.', text: 'Six engines read the file and agree on what is real. Each finding has a CWE, a line, and plain words.',
    number: '8 findings', counts: { critical: 3, high: 3, medium: 1, low: 1 }, note: 'Sample scan of orders.py' },
  { name: 'Fix', title: 'A patch for every finding.', text: 'Your exact line rewritten when we can, the safe pattern for your language when we can’t.',
    number: '100 types', counts: { critical: 22, high: 41, medium: 28, low: 9 }, note: 'Vulnerability types with a ready fix' },
  { name: 'Review', title: 'People approve, nothing auto-applies.', text: 'Fixes wait for an admin. Approving re-scans the patched file to prove it is actually cleaner.',
    number: '0 surprises', counts: { critical: 0, high: 0, medium: 0, low: 0 }, note: 'Changes made without a person saying yes' },
]

export function FeatureTabs() {
  const [index, setIndex] = useState(0)
  const step = STEPS[index]
  return (
    <section className="feature" aria-label="How Tarmeem works">
      <div className="stack" key={step.name} style={{ animation: 'card-in 0.5s var(--ease) both' }}>
        <span className="badge badge-dot" style={{ justifySelf: 'start' }}>{step.name}</span>
        <h2 style={{ fontSize: 'var(--text-2xl)' }}>{step.title}</h2>
        <p className="muted">{step.text}</p>
        <div className="big-number">{step.number}</div>
        <Segments counts={step.counts} />
        <small className="muted">{step.note}</small>
        <div className="dashes" role="tablist" aria-label="Steps">
          {STEPS.map((s, i) => <button key={s.name} role="tab" aria-label={s.name} aria-selected={i === index} aria-current={i === index} onClick={() => setIndex(i)} />)}
        </div>
      </div>
      <MendRing size={340} label="Decorative pixel ring. Drag to rotate." />
    </section>
  )
}
