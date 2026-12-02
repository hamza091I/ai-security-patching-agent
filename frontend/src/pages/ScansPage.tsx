import { useState } from 'react'
import { Link } from 'react-router'
import { Empty, ErrorNote, PageHead, Pager, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { useScans } from '../data/scans'
import { useT } from '../i18n/I18nProvider'

export default function ScansPage() {
  const [page, setPage] = useState(1)
  const { data, isPending, error } = useScans(page)
  const { t } = useT()
  return (
    <div className="page">
      <PageHead title={t('Scan history')} intro={t('Every file your workspace has scanned, newest first.')} actions={<Link className="btn btn-primary btn-sm" to="/app/scan">{t('New scan')}</Link>} />
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={10} /> : !data?.items.length ? <Empty title={t('No scans yet')}>{t('Your scans will show up here.')}</Empty> : (
        <>
          <div className="table-wrap"><table className="table">
            <thead><tr><th>{t('File')}</th><th>{t('Language')}</th><th>{t('Findings')}</th><th>{t('Project')}</th><th>{t('Time')}</th><th>{t('When')}</th></tr></thead>
            <tbody>{data.items.map((s) => (
              <tr key={s.id}>
                <td><Link to={`/app/scans/${s.id}`}>{s.filename || t('Scan #{id}', { id: s.id })}</Link></td>
                <td>{s.language || t('unknown')}</td>
                <td>{s.finding_count ? <span className="badge sev-high">{s.finding_count}</span> : <span className="badge badge-ok">{t('clean')}</span>}</td>
                <td className="muted">{s.project ?? t('none')}</td>
                <td className="muted">{t('{ms} ms', { ms: s.duration_ms })}</td>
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
