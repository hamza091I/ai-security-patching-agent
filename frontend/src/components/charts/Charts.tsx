// Tiny dependency-free charts. Bars carry their numbers in labels for screen readers.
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
