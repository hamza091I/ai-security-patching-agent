import { Suspense, useRef, useState } from 'react'
import { Link, Outlet } from 'react-router'
import { Menu } from 'lucide-react'
import { Sidebar } from './Sidebar'
import { useSession } from '../../data/session'
import { ErrorBoundary } from '../ErrorBoundary'
import { SkeletonRows } from '../ui/Bits'
import { useT } from '../../i18n/I18nProvider'
import { LanguageSwitch } from '../LanguageSwitch'
import { usePageMotion } from '../../hooks/usePageMotion'

export function AppShell() {
  const [open, setOpen] = useState(false)
  const { data } = useSession()
  const { t } = useT()
  const main = useRef<HTMLElement>(null)
  usePageMotion(main)
  const initials = (data?.user?.name ?? '?').slice(0, 2).toUpperCase()
  return (
    <div className="shell">
      <a href="#main" className="skip-link">{t('Skip to content')}</a>
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="main">
        <header className="topbar">
          <button className="btn btn-ghost btn-sm menu-toggle" onClick={() => setOpen(true)} aria-label={t('Open menu')}><Menu size={18} /></button>
          <span className="muted small hide-on-phone">{data?.workspace?.name}</span>
          <span className="spacer" />
          <LanguageSwitch />
          <Link to="/app/scan" className="btn btn-primary btn-sm">{t('Scan code')}</Link>
          <Link to="/app/settings" className="avatar" aria-label={t('Account settings')} title={data?.user?.email}>{initials}</Link>
        </header>
        <main id="main" ref={main}>
          <ErrorBoundary>
            <Suspense fallback={<div className="page"><SkeletonRows rows={6} /></div>}><Outlet /></Suspense>
          </ErrorBoundary>
        </main>
      </div>
    </div>
  )
}
