import { useT } from '../../i18n/I18nProvider'
// Small glass cards that float around the ring, like readings from a live scan.

function Spark({ points, color }: { points: number[]; color: string }) {
  const max = Math.max(...points)
  const d = points.map((p, i) => `${i ? 'L' : 'M'}${(i / (points.length - 1)) * 80},${22 - (p / max) * 18}`).join(' ')
  return <svg width="80" height="24" viewBox="0 0 80 24" aria-hidden><path d={d} fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" /></svg>
}

function Bars({ values, color }: { values: number[]; color: string }) {
  const max = Math.max(...values)
  return (
    <svg width="80" height="24" viewBox="0 0 80 24" aria-hidden>
      {values.map((v, i) => <rect key={i} x={i * 10 + 1} y={24 - (v / max) * 22} width="5" height={(v / max) * 22} rx="1.5" fill={color} />)}
    </svg>
  )
}

export function SignalCards() {
  const { t } = useT()
  return (
    <div className="signal-cards" aria-hidden>
      <div className="signal glass s1"><small><i style={{ background: 'var(--sev-critical)' }} />{t('Risk score')}</small><strong>{t('86 to 31')}</strong><Spark points={[86, 84, 71, 66, 52, 44, 39, 31]} color="var(--sev-critical)" /></div>
      <div className="signal glass s2"><small><i style={{ background: 'var(--lavender)' }} />{t('Fixed this week')}</small><strong>24</strong><Bars values={[3, 5, 2, 6, 4, 7, 9, 8]} color="var(--lavender)" /></div>
      <div className="signal glass s3"><small><i style={{ background: 'var(--ok)' }} />{t('Last scan')}</small><strong>{t('{ms} ms', { ms: 412 })}</strong><Spark points={[5, 9, 4, 12, 6, 8, 5, 7]} color="var(--ok)" /></div>
    </div>
  )
}
