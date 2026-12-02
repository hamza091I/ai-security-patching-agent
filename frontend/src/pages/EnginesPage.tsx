import { Segments } from '../components/charts/Segments'
import { ErrorNote, PageHead, Skeleton, timeAgo } from '../components/ui/Bits'
import { useBenchmark, useEngines } from '../data/insights'
import { useT } from '../i18n/I18nProvider'

const pct = (v?: number) => (typeof v === 'number' ? `${Math.round(v * 100)}%` : 'n/a')

export default function EnginesPage() {
  const { data, isPending, error } = useEngines()
  const bench = useBenchmark()
  const { t } = useT()
  const metrics = (bench.data as any)?.metrics ?? {}
  return (
    <div className="page">
      <PageHead title={t('Detection engines')} intro={data ? t("{engines} engines with {rules} rules between them. Here's what each one has caught in this workspace.", { engines: data.engines.length, rules: data.total_rules }) : undefined} />
      <ErrorNote error={error} />
      {bench.data?.available && (
        <section className="panel">
          <h2>{t('Benchmark accuracy')}</h2>
          <p className="muted small">{t('Measured on our labelled test set of vulnerable and safe code ({count} cases).', { count: (bench.data as any).total_cases })}</p>
          <div className="grid-4">
            <div className="stat"><strong>{pct(metrics.precision)}</strong><span>{t('Precision: flagged issues that were real')}</span></div>
            <div className="stat"><strong>{pct(metrics.recall)}</strong><span>{t('Recall: real issues we caught')}</span></div>
            <div className="stat"><strong>{pct(metrics.f1 ?? metrics.f1_score)}</strong><span>{t('F1 score')}</span></div>
          </div>
        </section>
      )}
      <section className="grid-2">
        {isPending ? Array.from({ length: 6 }, (_, i) => <Skeleton key={i} height={220} />) : data!.engines.map((e) => (
          <article key={e.id} className="panel engine-card">
            <h3>{e.name} <code className="small muted" dir="ltr">{e.id}</code></h3>
            <p className="small muted">{t(e.description)}</p>
            <div className="grid-4" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
              <div className="stat"><strong>{e.findings}</strong><span>{t('found')}</span></div>
              <div className="stat"><strong>{e.open}</strong><span>{t('still open')}</span></div>
              <div className="stat"><strong>{e.rules}</strong><span>{t('rules')}</span></div>
            </div>
            <Segments counts={e.severity} />
            {e.top_cwes.length > 0 && (
              <div className="small"><strong>{t('Most common')}</strong>
                <ul style={{ margin: '6px 0 0', paddingInlineStart: 18 }}>{e.top_cwes.map((c) => <li key={c.cwe_id}>{c.title} (<span dir="ltr">{c.cwe_id}</span>): {c.count}</li>)}</ul>
              </div>
            )}
            <p className="small muted">{t('Languages: {list}.', { list: e.languages.join(', ') })} {e.last_seen ? t('Last finding {when}.', { when: timeAgo(e.last_seen) }) : t('No findings yet.')}</p>
          </article>
        ))}
      </section>
    </div>
  )
}
