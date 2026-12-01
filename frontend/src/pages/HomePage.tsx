import { lazy, Suspense } from 'react'
import { Link } from 'react-router'
import { Check, Circle } from 'lucide-react'
import { TrendBars } from '../components/charts/Charts'
import { Segments } from '../components/charts/Segments'
import { MendRing } from '../components/visual/MendRing'
import { Empty, ErrorNote, Skeleton, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { useOverview } from '../data/insights'
import { useSession } from '../data/session'
import { useInView } from '../hooks/useInView'

const EngineSummary = lazy(() => import('../components/EngineSummary'))

export default function HomePage() {
  const { data: session } = useSession()
  const { data, isPending, error } = useOverview()
  const below = useInView<HTMLDivElement>()
  const first = session?.user?.name?.split(' ')[0]
  const stats = data?.stats
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening'
  const open = stats?.open_findings ?? 0

  const checklist = [
    { done: (stats?.scans ?? 0) > 0, label: 'Run your first scan', to: '/app/scan' },
    { done: (stats?.members ?? 0) > 1, label: 'Invite a teammate', to: '/app/team' },
    { done: (stats?.projects ?? 0) > 0, label: 'Connect a repository', to: '/app/integrations' },
    { done: Boolean(session?.user?.two_factor), label: 'Turn on two-factor sign-in', to: '/app/settings' },
  ]

  return (
    <div className="page">
      <header className="home-hero">
        <span className="badge badge-dot">{data?.workspace.name ?? 'Your workspace'}</span>
        <h1>{greeting}{first ? `, ${first}` : ''}. {isPending ? '' : open ? <><span className="serif">{open} {open === 1 ? 'thing needs' : 'things need'}</span> you.</> : <>All <span className="serif">quiet.</span></>}</h1>
        <p>Your latest scans, what's still open, and what to fix first.</p>
        <div className="row"><Link to="/app/scan" className="btn btn-primary">Scan code</Link><Link to="/app/findings" className="btn">See findings</Link></div>
      </header>
      <ErrorNote error={error} />
      <section className="grid-4" aria-label="Key numbers">
        {isPending ? Array.from({ length: 4 }, (_, i) => <Skeleton key={i} height={84} />) : <>
          <div className={`stat ${stats!.critical_findings ? 'alarm' : ''}`}><strong>{stats!.critical_findings}</strong><span>Critical findings open</span></div>
          <div className="stat"><strong>{stats!.open_findings}</strong><span>Open findings</span></div>
          <div className="stat"><strong>{stats!.resolved_findings}</strong><span>Fixed so far</span></div>
          <div className="stat"><strong>{stats!.scans}</strong><span>Scans run{stats!.queued_jobs ? `, ${stats!.queued_jobs} queued` : ''}</span></div>
        </>}
      </section>

      <section className="panel feature">
        <div className="stack">
          <span className="badge badge-dot" style={{ justifySelf: 'start' }}>Open findings</span>
          <h2>Where the risk is right now.</h2>
          <p className="muted small">Every open finding across your workspace, by how bad it is. Fix the red ones first.</p>
          {isPending ? <Skeleton height={72} width={200} /> : <div className="big-number">{open}</div>}
          {data && <Segments counts={data.severity} />}
        </div>
        <MendRing size={300} label="Decorative pixel ring. Drag to rotate." />
      </section>

      <section className="grid-2">
        <div className="panel">
          <div className="spread"><h2>Last 14 days</h2><Link to="/app/scans" className="small">Scan history</Link></div>
          {isPending ? <Skeleton height={140} /> : <TrendBars days={data!.trend} />}
        </div>
        <div className="panel">
          <div className="spread"><h2>Recent scans</h2><Link to="/app/scan" className="small">New scan</Link></div>
          {isPending ? <SkeletonRows rows={4} /> : data!.recent_scans.length === 0 ? (
            <Empty title="No scans yet" action={<Link className="btn btn-primary" to="/app/scan">Scan your first file</Link>}>Paste a file or try one of our samples. It takes a few seconds.</Empty>
          ) : (
            <div className="stack" style={{ gap: 4 }}>
              {data!.recent_scans.map((s) => (
                <Link key={s.id} to={`/app/scans/${s.id}`} className="spread nav-link" style={{ padding: '10px 8px' }}>
                  <span><strong>{s.filename || `Scan #${s.id}`}</strong> <small className="muted">{s.language}</small></span>
                  <span className="small muted">{s.finding_count ? `${s.finding_count} findings` : 'clean'}, {timeAgo(s.created_at)}</span>
                </Link>
              ))}
            </div>
          )}
        </div>
      </section>

      {checklist.some((c) => !c.done) && (
        <section className="panel" aria-label="Setup checklist">
          <h2>Finish setting up</h2>
          <div className="checklist">
            {checklist.map((c) => c.done
              ? <div key={c.label} className="done"><Check size={16} /> {c.label}</div>
              : <Link key={c.label} to={c.to}><Circle size={16} /> {c.label}</Link>)}
          </div>
        </section>
      )}

      {/* Below the fold: only fetched when the user scrolls near it. */}
      <div ref={below.ref}>
        {below.seen && <Suspense fallback={<Skeleton height={200} />}><EngineSummary /></Suspense>}
      </div>
    </div>
  )
}
