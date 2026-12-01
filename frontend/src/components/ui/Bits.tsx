// Small display pieces used across many pages.
import { ReactNode } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'

export function Skeleton({ height = 16, width = '100%' }: { height?: number; width?: number | string }) {
  return <div className="skeleton" style={{ height, width }} aria-hidden />
}

export function SkeletonRows({ rows = 5, height = 44 }: { rows?: number; height?: number }) {
  return <div className="stack" aria-busy="true" aria-label="Loading">{Array.from({ length: rows }, (_, i) => <Skeleton key={i} height={height} />)}</div>
}

export function Severity({ level }: { level: string }) {
  const key = level.toLowerCase()
  return <span className={`badge badge-dot sev-${key}`}>{key.charAt(0).toUpperCase() + key.slice(1)}</span>
}

const ENGINE_NAMES: Record<string, string> = { ast: 'Python AST', bandit: 'Bandit', javascript: 'JS/TS rules', catalog: 'Catalog', iac: 'IaC', extended: 'Secrets & supply chain', legacy: 'Legacy' }
export const engineName = (id: string) => ENGINE_NAMES[id] ?? id

export function EngineBadge({ engine }: { engine: string }) {
  return <span className="badge engine-badge" title={`Found by the ${engineName(engine)} engine`}>{engine}</span>
}

export function Empty({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) {
  return <div className="empty"><h3>{title}</h3>{children && <p className="muted">{children}</p>}{action}</div>
}

export function PageHead({ title, intro, actions }: { title: string; intro?: string; actions?: ReactNode }) {
  return <header className="page-head"><div><h1>{title}</h1>{intro && <p>{intro}</p>}</div>{actions && <div className="row">{actions}</div>}</header>
}

export function Pager({ page, pages, onPage }: { page: number; pages: number; onPage: (p: number) => void }) {
  if (pages <= 1) return null
  return (
    <nav className="pager" aria-label="Pages">
      <button className="btn btn-sm" disabled={page <= 1} onClick={() => onPage(page - 1)} aria-label="Previous page"><ChevronLeft size={16} /></button>
      <span>Page {page} of {pages}</span>
      <button className="btn btn-sm" disabled={page >= pages} onClick={() => onPage(page + 1)} aria-label="Next page"><ChevronRight size={16} /></button>
    </nav>
  )
}

export function ErrorNote({ error }: { error: unknown }) {
  if (!error) return null
  return <div className="alert alert-error" role="alert">{error instanceof Error ? error.message : 'Something went wrong.'}</div>
}

export const timeAgo = (iso: string) => {
  const seconds = (Date.now() - new Date(iso).getTime()) / 1000
  const rtf = new Intl.RelativeTimeFormat('en', { numeric: 'auto' })
  if (seconds < 60) return 'just now'
  if (seconds < 3600) return rtf.format(-Math.round(seconds / 60), 'minute')
  if (seconds < 86400) return rtf.format(-Math.round(seconds / 3600), 'hour')
  return rtf.format(-Math.round(seconds / 86400), 'day')
}
