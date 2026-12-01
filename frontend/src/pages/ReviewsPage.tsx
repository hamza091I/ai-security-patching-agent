import { useState } from 'react'
import { Check, X } from 'lucide-react'
import { Empty, ErrorNote, PageHead, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { useToast } from '../components/ui/Toast'
import { Review, useDecide, useReviews } from '../data/reviews'
import { useCan } from '../data/session'

const TABS = [['DRAFT', 'Waiting for review'], ['APPROVED', 'Approved'], ['REJECTED', 'Rejected']] as const

/** Human in the loop: every suggested fix waits here until an admin decides. Nothing is applied automatically. */
export default function ReviewsPage() {
  const [tab, setTab] = useState<string>('DRAFT')
  const { data, isPending, error } = useReviews(tab)
  return (
    <div className="page">
      <PageHead title="Fix reviews" intro="Suggested fixes wait here until someone approves them. Approving re-scans the patched file to check it really is cleaner." />
      <div className="tabs" role="tablist">
        {TABS.map(([value, label]) => <button key={value} role="tab" className="tab" aria-selected={tab === value} onClick={() => setTab(value)}>{label}</button>)}
      </div>
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} height={160} /> : !data?.items.length ? (
        <Empty title={tab === 'DRAFT' ? 'Nothing waiting' : 'Nothing here yet'}>{tab === 'DRAFT' ? 'After a scan, use "Send fix for review" to queue a fix.' : 'Decided fixes will appear here.'}</Empty>
      ) : data.items.map((item) => <ReviewItem key={item.id} item={item} />)}
    </div>
  )
}

function ReviewItem({ item }: { item: Review }) {
  const decide = useDecide()
  const canDecide = useCan('ADMIN')
  const toast = useToast()
  const [showFiles, setShowFiles] = useState(false)
  const act = (decision: 'APPROVE' | 'REJECT') => decide.mutate({ id: item.id, decision }, {
    onSuccess: (r) => toast(decision === 'APPROVE' ? `Approved. Regression check ${r.regression_status === 'PASSED' ? 'passed' : 'needs a look'}.` : 'Fix rejected.'),
    onError: (e) => toast(e.message, 'error'),
  })
  const result = item.regression_result ?? {}
  return (
    <article className="panel">
      <div className="spread">
        <div><h3>{item.filename}</h3><p className="small muted">Requested by {item.requested_by ?? 'someone'} {timeAgo(item.created_at)}{item.decided_by ? `, decided by ${item.decided_by}` : ''}</p></div>
        {item.status !== 'DRAFT' && <span className={`badge ${item.regression_status === 'PASSED' ? 'badge-ok' : 'sev-medium'}`}>Regression check: {item.regression_status.toLowerCase().replace('_', ' ')}</span>}
      </div>
      {item.changes.length > 0 ? (
        <ul className="small" style={{ margin: 0, paddingLeft: 18 }}>{item.changes.map((c, i) => <li key={i}><strong>{c.cwe_id}</strong> {c.description}</li>)}</ul>
      ) : <p className="small muted">No automatic changes; this fix needs manual work.</p>}
      {item.status !== 'DRAFT' && result.before_findings !== undefined && (
        <p className="small">Findings before: <strong>{result.before_findings}</strong>, after: <strong>{result.after_findings}</strong>. {result.requires_review ? 'A person should double-check this change.' : 'Clean re-scan.'}</p>
      )}
      <div><Button size="sm" onClick={() => setShowFiles((s) => !s)} aria-expanded={showFiles}>{showFiles ? 'Hide code' : 'Compare code'}</Button></div>
      {showFiles && (
        <div className="patch">
          <div className="before"><header>Current</header><pre>{item.original_code}</pre></div>
          <div className="after"><header>With the fix</header><pre>{item.proposed_patch}</pre></div>
        </div>
      )}
      {item.status === 'DRAFT' && (canDecide ? (
        <div className="row">
          <Button variant="primary" loading={decide.isPending && decide.variables?.decision === 'APPROVE'} loadingText="Checking" onClick={() => act('APPROVE')}><Check size={16} /> Approve fix</Button>
          <Button variant="danger" loading={decide.isPending && decide.variables?.decision === 'REJECT'} onClick={() => act('REJECT')}><X size={16} /> Reject</Button>
        </div>
      ) : <p className="small muted">An admin or owner needs to approve this.</p>)}
    </article>
  )
}
