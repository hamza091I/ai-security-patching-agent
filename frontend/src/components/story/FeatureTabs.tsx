import { useState } from 'react'
import { Segments } from '../charts/Segments'
import { MendRing } from '../visual/MendRing'
import { tk } from '../../i18n/translate'
import { useT } from '../../i18n/I18nProvider'

// The three steps of Tarmeem, each with one number that sums it up.
const STEPS = [
  { name: tk('Scan'), title: tk('Findings that explain themselves.'), text: tk('Six engines read the file and agree on what is real. Each finding has a CWE, a line, and plain words.'),
    number: tk('8 findings'), counts: { critical: 3, high: 3, medium: 1, low: 1 }, note: tk('Sample scan of orders.py') },
  { name: tk('Fix'), title: tk('A patch for every finding.'), text: tk('Your exact line rewritten when we can, the safe pattern for your language when we can’t.'),
    number: tk('100 types'), counts: { critical: 22, high: 41, medium: 28, low: 9 }, note: tk('Vulnerability types with a ready fix') },
  { name: tk('Review'), title: tk('People approve, nothing auto-applies.'), text: tk('Fixes wait for an admin. Approving re-scans the patched file to prove it is actually cleaner.'),
    number: tk('0 surprises'), counts: { critical: 0, high: 0, medium: 0, low: 0 }, note: tk('Changes made without a person saying yes') },
]

export function FeatureTabs() {
  const { t } = useT()
  const [index, setIndex] = useState(0)
  const step = STEPS[index]
  return (
    <section className="feature" aria-label={t('How Tarmeem works')}>
      <div className="stack" key={step.name} style={{ animation: 'card-in 0.5s var(--ease) both' }}>
        <span className="badge badge-dot" style={{ justifySelf: 'start' }}>{t(step.name)}</span>
        <h2 style={{ fontSize: 'var(--text-2xl)' }}>{t(step.title)}</h2>
        <p className="muted">{t(step.text)}</p>
        <div className="big-number">{t(step.number)}</div>
        <Segments counts={step.counts} />
        <small className="muted">{t(step.note)}</small>
        <div className="dashes" role="tablist" aria-label={t('Steps')}>
          {STEPS.map((s, i) => <button key={s.name} role="tab" aria-label={t(s.name)} aria-selected={i === index} aria-current={i === index} onClick={() => setIndex(i)} />)}
        </div>
      </div>
      <MendRing size={340} label={t('Decorative pixel ring. Drag to rotate.')} />
    </section>
  )
}
