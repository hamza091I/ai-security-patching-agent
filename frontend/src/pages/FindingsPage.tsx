import { useRef, useState } from 'react'
import { useSearchParams } from 'react-router'
import { useVirtualizer } from '@tanstack/react-virtual'
import { Download } from 'lucide-react'
import { EngineBadge, Empty, ErrorNote, PageHead, Pager, Severity, SkeletonRows } from '../components/ui/Bits'
import { useToast } from '../components/ui/Toast'
import { FindingFilters, useFindings, useUpdateFinding } from '../data/findings'
import { useCan } from '../data/session'
import { useDebounce } from '../hooks/useDebounce'
import { useT } from '../i18n/I18nProvider'
import { labelFor, SEVERITY_LABEL, STATUS_LABEL } from '../i18n/labels'

const STATUSES = Object.entries(STATUS_LABEL)

export default function FindingsPage() {
  const [params] = useSearchParams()
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState(params.get('severity') ?? '')
  const [status, setStatus] = useState('')
  const [engine, setEngine] = useState('')
  const [page, setPage] = useState(1)
  // Wait until typing pauses before asking the server (one request instead of one per key).
  const q = useDebounce(search, 300)
  const filters: FindingFilters = { q, severity, status, engine, page }
  const { data, isPending, error, isFetching } = useFindings(filters)
  const update = useUpdateFinding(filters)
  const canEdit = useCan('DEVELOPER')
  const { t } = useT()
  const toast = useToast()
  const scroller = useRef<HTMLDivElement>(null)
  const rows = data?.items ?? []
  // Only the rows on screen are rendered, so 100 rows (or 10,000) scroll smoothly.
  const virtual = useVirtualizer({ count: rows.length, getScrollElement: () => scroller.current, estimateSize: () => 64, overscan: 8 })

  const setFilter = (fn: (v: string) => void) => (e: React.ChangeEvent<HTMLSelectElement>) => { fn(e.target.value); setPage(1) }

  return (
    <div className="page">
      <PageHead title={t('Findings')} intro={t('Every issue across your scans. Change a status and it saves right away.')}
        actions={<><a className="btn btn-sm" href="/api/v1/reports/export/?type=csv"><Download size={15} /> CSV</a>
          <a className="btn btn-sm" href="/api/v1/reports/export/?type=sarif"><Download size={15} /> SARIF</a></>} />
      <div className="filters">
        <input className="input" type="search" placeholder={t('Search by CWE, title or file')} aria-label={t('Search findings')} value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }} />
        <select className="input" aria-label={t('Severity')} value={severity} onChange={setFilter(setSeverity)}>
          <option value="">{t('Any severity')}</option>{['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map((s) => <option key={s} value={s}>{t(labelFor(SEVERITY_LABEL, s.toLowerCase()))}</option>)}
        </select>
        <select className="input" aria-label={t('Status')} value={status} onChange={setFilter(setStatus)}>
          <option value="">{t('Any status')}</option>{STATUSES.map(([v, l]) => <option key={v} value={v}>{t(l)}</option>)}
        </select>
        <select className="input" aria-label={t('Engine')} value={engine} onChange={setFilter(setEngine)}>
          <option value="">{t('Any engine')}</option>{['ast', 'bandit', 'javascript', 'catalog', 'iac', 'extended'].map((e) => <option key={e} value={e}>{e}</option>)}
        </select>
      </div>
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={8} height={56} /> : rows.length === 0 ? (
        <Empty title={q || severity || status || engine ? t('Nothing matches these filters') : t('No findings yet')}>
          {q || severity || status || engine ? t('Try clearing a filter.') : t('Run a scan and the issues it finds will be listed here.')}
        </Empty>
      ) : (
        <>
          <div className="spread small muted"><span>{t('{count} findings', { count: data!.total })}{isFetching ? t(', updating') : ''}</span></div>
          <div className="virtual-list" ref={scroller} role="table" aria-label={t('Findings')} aria-rowcount={rows.length}>
            <div style={{ height: virtual.getTotalSize(), position: 'relative' }}>
              {virtual.getVirtualItems().map((item) => {
                const f = rows[item.index]
                return (
                  <div key={f.id} role="row" className="finding-row" style={{ position: 'absolute', top: 0, left: 0, right: 0, height: item.size, transform: `translateY(${item.start}px)` }}>
                    <Severity level={f.severity} />
                    <div><strong title={f.description}>{f.type}</strong><small dir="ltr">{f.cwe_id}, {f.file || `scan ${f.scan_id}`}:{f.line}</small></div>
                    <EngineBadge engine={f.engine || 'legacy'} />
                    <select className="input" style={{ minHeight: 36 }} aria-label={t('Status of {name}', { name: f.type })} value={f.status} disabled={!canEdit}
                      onChange={(e) => update.mutate({ id: f.id, status: e.target.value }, { onError: (err) => toast(t(err.message), 'error') })}>
                      {STATUSES.map(([v, l]) => <option key={v} value={v}>{t(l)}</option>)}
                    </select>
                  </div>
                )
              })}
            </div>
          </div>
          <Pager page={page} pages={data!.pages} onPage={setPage} />
        </>
      )}
    </div>
  )
}
