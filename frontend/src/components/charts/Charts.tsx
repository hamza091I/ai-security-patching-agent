import { useT } from '../../i18n/I18nProvider'
// Tiny dependency-free charts. Bars carry their numbers in labels for screen readers.
export function TrendBars({ days }: { days: { day: string; scans: number; vulnerable: number }[] }) {
  const { t } = useT()
  const max = Math.max(1, ...days.map((d) => d.scans))
  return (
    <div className="stack" style={{ gap: 8 }}>
      <div className="trend" dir="ltr" role="img" aria-label={t('Scans over the last {count} days', { count: days.length })}>
        {days.map((d) => (
          <div key={d.day} title={t('{day}: {scans} scans, {vulnerable} with findings', { day: d.day, scans: d.scans, vulnerable: d.vulnerable })}>
            <i style={{ height: `${((d.scans - d.vulnerable) / max) * 100}%` }} />
            <i className="bad" style={{ height: `${(d.vulnerable / max) * 100}%` }} />
          </div>
        ))}
      </div>
      <div className="spread small muted"><span>{days[0]?.day.slice(5)}</span><span>{t('Red: scans with findings')}</span><span>{t('Today')}</span></div>
    </div>
  )
}
