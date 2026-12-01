import { useState } from 'react'
import { Link } from 'react-router'
import { Empty, ErrorNote, PageHead, Pager, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { useScans } from '../data/scans'

export default function ScansPage() {
  const [page, setPage] = useState(1)
  const { data, isPending, error } = useScans(page)
  return (
    <div className="page">
      <PageHead title="Scan history" intro="Every file your workspace has scanned, newest first." actions={<Link className="btn btn-primary btn-sm" to="/app/scan">New scan</Link>} />
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={10} /> : !data?.items.length ? <Empty title="No scans yet">Your scans will show up here.</Empty> : (
        <>
          <div className="table-wrap"><table className="table">
            <thead><tr><th>File</th><th>Language</th><th>Findings</th><th>Project</th><th>Time</th><th>When</th></tr></thead>
            <tbody>{data.items.map((s) => (
              <tr key={s.id}>
                <td><Link to={`/app/scans/${s.id}`}>{s.filename || `Scan #${s.id}`}</Link></td>
                <td>{s.language || 'unknown'}</td>
                <td>{s.finding_count ? <span className="badge sev-high">{s.finding_count}</span> : <span className="badge badge-ok">clean</span>}</td>
                <td className="muted">{s.project ?? 'none'}</td>
                <td className="muted">{s.duration_ms} ms</td>
                <td className="muted">{timeAgo(s.created_at)}</td>
              </tr>))}
            </tbody>
          </table></div>
          <Pager page={page} pages={data.pages} onPage={setPage} />
        </>
      )}
    </div>
  )
}
