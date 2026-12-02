import { NavLink } from 'react-router'
import { ClipboardCheck, Cpu, FolderGit2, Gauge, GitBranch, History, KeyRound, ListChecks, LogOut, ScanSearch, ScrollText, Settings, Users, X } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { BrandMark } from '../BrandMark'
import { useCan, useLogout, useSession, useSwitchWorkspace } from '../../data/session'
import { Select } from '../ui/Select'
import { useT } from '../../i18n/I18nProvider'
import { labelFor, ROLE_LABEL } from '../../i18n/labels'
import { tk } from '../../i18n/translate'

type Item = { to: string; label: string; icon: LucideIcon; end?: boolean; admin?: boolean }

// Grouped by what people do most (Hick's law: few, clear choices per group).
const GROUPS: { title: string; links: Item[] }[] = [
  { title: tk('Work'), links: [
    { to: '/app', label: tk('Home'), icon: Gauge, end: true },
    { to: '/app/scan', label: tk('Scan code'), icon: ScanSearch },
    { to: '/app/findings', label: tk('Findings'), icon: ListChecks },
    { to: '/app/reviews', label: tk('Fix reviews'), icon: ClipboardCheck },
    { to: '/app/scans', label: tk('Scan history'), icon: History },
  ] },
  { title: tk('Insights'), links: [{ to: '/app/engines', label: tk('Engines'), icon: Cpu }] },
  { title: tk('Workspace'), links: [
    { to: '/app/projects', label: tk('Projects'), icon: FolderGit2 },
    { to: '/app/integrations', label: tk('Repositories'), icon: GitBranch },
    { to: '/app/team', label: tk('Team'), icon: Users },
    { to: '/app/keys', label: tk('API keys'), icon: KeyRound, admin: true },
    { to: '/app/audit', label: tk('Audit log'), icon: ScrollText, admin: true },
  ] },
]

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { data } = useSession()
  const isAdmin = useCan('ADMIN')
  const logout = useLogout()
  const switcher = useSwitchWorkspace()
  const { t } = useT()
  const spaces = data?.workspaces ?? []
  return (
    <aside className={`sidebar ${open ? 'open' : ''}`} aria-label={t('Main navigation')}>
      <div className="spread"><BrandMark /><button className="btn btn-ghost btn-sm menu-toggle" onClick={onClose} aria-label={t('Close menu')}><X size={18} /></button></div>
      {spaces.length > 1 && (
        <Select label={t('Workspace')} value={String(data?.workspace?.id)} onChange={(v) => switcher.mutate(Number(v))}
          options={spaces.map((s) => ({ value: String(s.id), label: s.name, note: t(labelFor(ROLE_LABEL, s.role)) }))} />
      )}
      {GROUPS.map((group) => (
        <nav className="nav-group" key={group.title} aria-label={t(group.title)}>
          <p className="nav-group-title">{t(group.title)}</p>
          {group.links.filter((l) => !l.admin || isAdmin).map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className="nav-link" onClick={onClose} viewTransition><Icon size={17} aria-hidden /> {t(label)}</NavLink>
          ))}
        </nav>
      ))}
      <div className="sidebar-foot">
        <NavLink to="/app/settings" className="nav-link" onClick={onClose}><Settings size={17} aria-hidden /> {t('Settings')}</NavLink>
        <button className="nav-link btn-ghost" style={{ border: 0, background: 'none', cursor: 'pointer' }} onClick={() => logout.mutate()} disabled={logout.isPending}>
          <LogOut size={17} aria-hidden className="flip-rtl" /> {t('Sign out')}
        </button>
      </div>
    </aside>
  )
}
