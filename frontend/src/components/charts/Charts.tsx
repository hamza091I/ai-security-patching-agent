// Tiny dependency-free charts. Bars carry their numbers in labels for screen readers.
const SEV_COLORS: Record<string, string> = { critical: 'var(--sev-critical)', high: 'var(--sev-high)', medium: 'var(--sev-medium)', low: 'var(--sev-low)' }

export function SeverityBar({ counts }: { counts: Record<string, number> }) {
  const total = Object.values(counts).reduce((a, b) => a + b, 0)
  return (
    <div className="stack" style={{ gap: 10 }}>
      <div className="sev-bar" role="img" aria-label={Object.entries(counts).map(([k, v]) => `${v} ${k}`).join(', ')}>
        {total > 0 && Object.entries(counts).map(([k, v]) => v > 0 && <span key={k} style={{ width: `${(v / total) * 100}%`, background: SEV_COLORS[k] }} />)}
      </div>
      <div className="row small">
        {Object.entries(counts).map(([k, v]) => (
          <span key={k} className="row" style={{ gap: 6 }}><i className="lang-dot" style={{ background: SEV_COLORS[k] }} />{k} <strong>{v}</strong></span>
        ))}
      </div>
    </div>
  )
}

export function TrendBars({ days }: { days: { day: string; scans: number; vulnerable: number }[] }) {
  const max = Math.max(1, ...days.map((d) => d.scans))
  return (
    <div className="stack" style={{ gap: 8 }}>
      <div className="trend" role="img" aria-label={`Scans over the last ${days.length} days`}>
        {days.map((d) => (
          <div key={d.day} title={`${d.day}: ${d.scans} scans, ${d.vulnerable} with findings`}>
            <i style={{ height: `${((d.scans - d.vulnerable) / max) * 100}%` }} />
            <i className="bad" style={{ height: `${(d.vulnerable / max) * 100}%` }} />
          </div>
        ))}
      </div>
      <div className="spread small muted"><span>{days[0]?.day.slice(5)}</span><span>Red: scans with findings</span><span>Today</span></div>
    </div>
  )
}
