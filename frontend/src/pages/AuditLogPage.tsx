import { useState } from 'react'
import { Empty, ErrorNote, PageHead, Pager, SkeletonRows } from '../components/ui/Bits'
import { useAuditLog } from '../data/insights'
import { useT } from '../i18n/I18nProvider'

const describe = (action: string) => action.replace(/[._]/g, ' ')

export default function AuditLogPage() {
  const [page, setPage] = useState(1)
  const { data, isPending, error } = useAuditLog(page)
  const { t } = useT()
  return (
    <div className="page">
      <PageHead title={t('Audit log')} intro={t('Who did what, and when. Kept for compliance; nobody can edit it from the app.')} />
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={10} /> : !data?.items.length ? <Empty title={t('Nothing logged yet')} /> : (
        <>
          <div className="table-wrap"><table className="table">
            <thead><tr><th>{t('When')}</th><th>{t('Who')}</th><th>{t('What')}</th><th>{t('Details')}</th><th>IP</th></tr></thead>
            <tbody>{data.items.map((row) => (
              <tr key={row.id}>
                <td className="muted">{new Date(row.at).toLocaleString()}</td><td>{row.actor}</td><td>{describe(row.action)}</td>
                <td className="muted" dir="ltr"><code className="small">{Object.entries(row.metadata).map(([k, v]) => `${k}=${String(v)}`).join(' ').slice(0, 90)}</code></td>
                <td className="muted">{row.ip ?? ''}</td>
              </tr>))}
            </tbody>
          </table></div>
          <Pager page={page} pages={data.pages} onPage={setPage} />
        </>
      )}
    </div>
  )
}
