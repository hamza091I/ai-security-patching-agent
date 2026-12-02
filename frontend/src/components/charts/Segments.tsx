import { useT } from '../../i18n/I18nProvider'
import { labelFor, SEVERITY_LABEL } from '../../i18n/labels'
// A row of coloured segments sized by count, with a small legend (like a sleep-stage bar).
const COLORS: Record<string, string> = { critical: 'var(--sev-critical)', high: 'var(--sev-high)', medium: 'var(--sev-medium)', low: 'var(--sev-low)' }

export function Segments({ counts }: { counts: Record<string, number> }) {
  const { t } = useT()
  const entries = Object.entries(counts)
  const total = entries.reduce((sum, [, n]) => sum + n, 0)
  return (
    <div className="stack" style={{ gap: 10 }}>
      <div className="segments" role="img" aria-label={entries.map(([k, n]) => `${n} ${t(labelFor(SEVERITY_LABEL, k))}`).join(', ')}>
        {total === 0 ? <span style={{ flexGrow: 1, background: 'var(--glass-line)' }} />
          : entries.map(([k, n]) => n > 0 && <span key={k} style={{ flexGrow: n, background: COLORS[k] }} />)}
      </div>
      <div className="segment-legend">{entries.map(([k, n]) => <span key={k}><i style={{ background: COLORS[k] }} />{t(labelFor(SEVERITY_LABEL, k))} {n}</span>)}</div>
    </div>
  )
}
