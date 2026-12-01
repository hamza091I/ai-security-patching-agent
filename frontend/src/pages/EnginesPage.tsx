import { SeverityBar } from '../components/charts/Charts'
import { ErrorNote, PageHead, Skeleton, timeAgo } from '../components/ui/Bits'
import { useBenchmark, useEngines } from '../data/insights'

const pct = (v?: number) => (typeof v === 'number' ? `${Math.round(v * 100)}%` : 'n/a')

export default function EnginesPage() {
  const { data, isPending, error } = useEngines()
  const bench = useBenchmark()
  const metrics = (bench.data as any)?.metrics ?? {}
  return (
    <div className="page">
      <PageHead title="Detection engines" intro={data ? `${data.engines.length} engines with ${data.total_rules} rules between them. Here's what each one has caught in this workspace.` : undefined} />
      <ErrorNote error={error} />
      {bench.data?.available && (
        <section className="panel">
          <h2>Benchmark accuracy</h2>
          <p className="muted small">Measured on our labelled test set of vulnerable and safe code ({(bench.data as any).total_cases} cases).</p>
          <div className="grid-4">
            <div className="stat"><strong>{pct(metrics.precision)}</strong><span>Precision: flagged issues that were real</span></div>
            <div className="stat"><strong>{pct(metrics.recall)}</strong><span>Recall: real issues we caught</span></div>
            <div className="stat"><strong>{pct(metrics.f1 ?? metrics.f1_score)}</strong><span>F1 score</span></div>
          </div>
        </section>
      )}
      <section className="grid-2">
        {isPending ? Array.from({ length: 6 }, (_, i) => <Skeleton key={i} height={220} />) : data!.engines.map((e) => (
          <article key={e.id} className="panel engine-card">
            <h3>{e.name} <code className="small muted">{e.id}</code></h3>
            <p className="small muted">{e.description}</p>
            <div className="grid-4" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
              <div className="stat"><strong>{e.findings}</strong><span>found</span></div>
              <div className="stat"><strong>{e.open}</strong><span>still open</span></div>
              <div className="stat"><strong>{e.rules}</strong><span>rules</span></div>
            </div>
            <SeverityBar counts={e.severity} />
            {e.top_cwes.length > 0 && (
              <div className="small"><strong>Most common</strong>
                <ul style={{ margin: '6px 0 0', paddingLeft: 18 }}>{e.top_cwes.map((c) => <li key={c.cwe_id}>{c.title} ({c.cwe_id}): {c.count}</li>)}</ul>
              </div>
            )}
            <p className="small muted">Languages: {e.languages.join(', ')}. {e.last_seen ? `Last finding ${timeAgo(e.last_seen)}.` : 'No findings yet.'}</p>
          </article>
        ))}
      </section>
    </div>
  )
}
