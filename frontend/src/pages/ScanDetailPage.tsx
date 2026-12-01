import { Link, useNavigate, useParams } from 'react-router'
import { EngineBadge, ErrorNote, PageHead, Severity, SkeletonRows } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { useDeleteScan, useScan } from '../data/scans'
import { useCan } from '../data/session'

export default function ScanDetailPage() {
  const { id = '' } = useParams()
  const navigate = useNavigate()
  const { data, isPending, error } = useScan(id)
  const remove = useDeleteScan()
  const canDelete = useCan('ADMIN')
  if (isPending) return <div className="page"><SkeletonRows rows={8} /></div>
  if (error) return <div className="page"><ErrorNote error={error} /><Link to="/app/scans">Back to history</Link></div>
  return (
    <div className="page">
      <PageHead title={data.filename || `Scan #${data.id}`} intro={`${data.language} file, ${data.findings.length} findings, scanned ${new Date(data.created_at).toLocaleString()}`}
        actions={canDelete && <Button variant="danger" size="sm" loading={remove.isPending} onClick={() => remove.mutate(data.id, { onSuccess: () => navigate('/app/scans') })}>Delete scan</Button>} />
      <section className="grid-2">
        <div className="panel"><h3>Original</h3><pre className="explain" style={{ overflowX: 'auto' }}>{data.original_code}</pre></div>
        <div className="panel"><h3>Patched proposal</h3><pre className="explain" style={{ overflowX: 'auto' }}>{data.patched_code}</pre></div>
      </section>
      <section className="stack">
        {data.findings.map((f: any) => (
          <div key={f.id} className="panel" style={{ gap: 8 }}>
            <div className="spread"><strong>{f.vulnerability_type}</strong><span className="row"><EngineBadge engine={f.engine || 'legacy'} /><Severity level={f.severity} /></span></div>
            <p className="small muted">{f.cwe_id}, line {f.line_number}: {f.description}</p>
            {f.fix_snippet && <pre className="explain">{f.fix_snippet}</pre>}
          </div>
        ))}
      </section>
    </div>
  )
}
