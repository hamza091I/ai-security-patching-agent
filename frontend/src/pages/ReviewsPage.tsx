import { useState } from 'react'
import { Check, X } from 'lucide-react'
import { Empty, ErrorNote, PageHead, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { useToast } from '../components/ui/Toast'
import { Review, useDecide, useReviews } from '../data/reviews'
import { useCan } from '../data/session'
import { useT } from '../i18n/I18nProvider'
import { tk } from '../i18n/translate'

const REGRESSION_LABEL: Record<string, string> = { PASSED: tk('passed'), FAILED: tk('failed'), NOT_RUN: tk('not run') }
const TABS = [['DRAFT', tk('Waiting for review')], ['APPROVED', tk('Approved')], ['REJECTED', tk('Rejected')]] as const

/** Human in the loop: every suggested fix waits here until an admin decides. Nothing is applied automatically. */
export default function ReviewsPage() {
  const [tab, setTab] = useState<string>('DRAFT')
  const { data, isPending, error } = useReviews(tab)
  const { t } = useT()
  return (
    <div className="page">
      <PageHead title={t('Fix reviews')} intro={t('Suggested fixes wait here until someone approves them. Approving re-scans the patched file to check it really is cleaner.')} />
      <div className="tabs" role="tablist">
        {TABS.map(([value, label]) => <button key={value} role="tab" className="tab" aria-selected={tab === value} onClick={() => setTab(value)}>{t(label)}</button>)}
      </div>
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} height={160} /> : !data?.items.length ? (
        <Empty title={tab === 'DRAFT' ? t('Nothing waiting') : t('Nothing here yet')}>{tab === 'DRAFT' ? t('After a scan, use "Send fix for review" to queue a fix.') : t('Decided fixes will appear here.')}</Empty>
      ) : data.items.map((item) => <ReviewItem key={item.id} item={item} />)}
    </div>
  )
}

function ReviewItem({ item }: { item: Review }) {
  const decide = useDecide()
  const canDecide = useCan('ADMIN')
  const toast = useToast()
  const [showFiles, setShowFiles] = useState(false)
  const { t } = useT()
  const act = (decision: 'APPROVE' | 'REJECT') => decide.mutate({ id: item.id, decision }, {
    onSuccess: (r) => toast(decision === 'REJECT' ? t('Fix rejected.') : r.regression_status === 'PASSED' ? t('Approved. Regression check passed.') : t('Approved. Regression check needs a look.')),
    onError: (e) => toast(t(e.message), 'error'),
  })
  const result = item.regression_result ?? {}
  return (
    <article className="panel">
      <div className="spread">
        <div><h3 dir="ltr">{item.filename}</h3><p className="small muted">{t('Requested by {who}', { who: item.requested_by ?? t('someone') })} {timeAgo(item.created_at)}{item.decided_by ? t(', decided by {who}', { who: item.decided_by }) : ''}</p></div>
        {item.status !== 'DRAFT' && <span className={`badge ${item.regression_status === 'PASSED' ? 'badge-ok' : 'sev-medium'}`}>{t('Regression check: {status}', { status: t(REGRESSION_LABEL[item.regression_status] || REGRESSION_LABEL.NOT_RUN) })}</span>}
      </div>
      {item.changes.length > 0 ? (
        <ul className="small" dir="ltr" style={{ margin: 0, paddingInlineStart: 18 }}>{item.changes.map((c, i) => <li key={i}><strong>{c.cwe_id}</strong> {c.description}</li>)}</ul>
      ) : <p className="small muted">{t('No automatic changes; this fix needs manual work.')}</p>}
      {item.status !== 'DRAFT' && result.before_findings !== undefined && (
        <p className="small">{t('Findings before: {before}, after: {after}.', { before: result.before_findings, after: result.after_findings })} {result.requires_review ? t('A person should double-check this change.') : t('Clean re-scan.')}</p>
      )}
      <div><Button size="sm" onClick={() => setShowFiles((s) => !s)} aria-expanded={showFiles}>{showFiles ? t('Hide code') : t('Compare code')}</Button></div>
      {showFiles && (
        <div className="patch" dir="ltr">
          <div className="before"><header>{t('Current')}</header><pre>{item.original_code}</pre></div>
          <div className="after"><header>{t('With the fix')}</header><pre>{item.proposed_patch}</pre></div>
        </div>
      )}
      {item.status === 'DRAFT' && (canDecide ? (
        <div className="row">
          <Button variant="primary" loading={decide.isPending && decide.variables?.decision === 'APPROVE'} loadingText={t('Checking')} onClick={() => act('APPROVE')}><Check size={16} /> {t('Approve fix')}</Button>
          <Button variant="danger" loading={decide.isPending && decide.variables?.decision === 'REJECT'} onClick={() => act('REJECT')}><X size={16} /> {t('Reject')}</Button>
        </div>
      ) : <p className="small muted">{t('An admin or owner needs to approve this.')}</p>)}
    </article>
  )
}
