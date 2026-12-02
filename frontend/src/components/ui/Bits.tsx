// Small display pieces used across many pages.
import { ReactNode } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { useT } from '../../i18n/I18nProvider'
import { currentLang } from '../../i18n/translate'
import { labelFor, SEVERITY_LABEL } from '../../i18n/labels'

export function Skeleton({ height = 16, width = '100%' }: { height?: number; width?: number | string }) {
  return <div className="skeleton" style={{ height, width }} aria-hidden />
}

export function SkeletonRows({ rows = 5, height = 44 }: { rows?: number; height?: number }) {
  const { t } = useT()
  return <div className="stack" aria-busy="true" aria-label={t('Loading')}>{Array.from({ length: rows }, (_, i) => <Skeleton key={i} height={height} />)}</div>
}

export function Severity({ level }: { level: string }) {
  const { t } = useT()
  const key = level.toLowerCase()
  return <span className={`badge badge-dot sev-${key}`}>{t(labelFor(SEVERITY_LABEL, key))}</span>
}

// Engine names stay in English in both languages: they are product names.
const ENGINE_NAMES: Record<string, string> = { ast: 'Python AST', bandit: 'Bandit', javascript: 'JS/TS rules', catalog: 'Catalog', iac: 'IaC', extended: 'Secrets & supply chain', legacy: 'Legacy' }
export const engineName = (id: string) => ENGINE_NAMES[id] ?? id

export function EngineBadge({ engine }: { engine: string }) {
  const { t } = useT()
  return <span className="badge engine-badge" dir="ltr" title={t('Found by the {name} engine', { name: engineName(engine) })}>{engine}</span>
}

export function Empty({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) {
  return <div className="empty"><h3>{title}</h3>{children && <p className="muted">{children}</p>}{action}</div>
}

export function PageHead({ title, intro, actions }: { title: string; intro?: string; actions?: ReactNode }) {
  return <header className="page-head"><div><h1>{title}</h1>{intro && <p>{intro}</p>}</div>{actions && <div className="row">{actions}</div>}</header>
}

export function Pager({ page, pages, onPage }: { page: number; pages: number; onPage: (p: number) => void }) {
  const { t } = useT()
  if (pages <= 1) return null
  return (
    <nav className="pager" aria-label={t('Pages')}>
      <button className="btn btn-sm" disabled={page <= 1} onClick={() => onPage(page - 1)} aria-label={t('Previous page')}><ChevronLeft size={16} className="flip-rtl" /></button>
      <span>{t('Page {page} of {pages}', { page, pages })}</span>
      <button className="btn btn-sm" disabled={page >= pages} onClick={() => onPage(page + 1)} aria-label={t('Next page')}><ChevronRight size={16} className="flip-rtl" /></button>
    </nav>
  )
}

export function ErrorNote({ error }: { error: unknown }) {
  const { t } = useT()
  if (!error) return null
  return <div className="alert alert-error" role="alert">{t(error instanceof Error ? error.message : 'Something went wrong.')}</div>
}

export const timeAgo = (iso: string) => {
  const seconds = (Date.now() - new Date(iso).getTime()) / 1000
  const lang = currentLang()
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: 'auto' })
  if (seconds < 60) return lang === 'ar' ? 'الآن' : 'just now'
  if (seconds < 3600) return rtf.format(-Math.round(seconds / 60), 'minute')
  if (seconds < 86400) return rtf.format(-Math.round(seconds / 3600), 'hour')
  return rtf.format(-Math.round(seconds / 86400), 'day')
}
