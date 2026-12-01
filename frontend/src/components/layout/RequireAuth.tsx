import { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router'
import { useSession } from '../../data/session'
import { SkeletonRows } from '../ui/Bits'

/** Sends visitors to sign up, and new accounts to onboarding, before showing app pages. */
export function RequireAuth({ children, allowNoWorkspace = false }: { children: ReactNode; allowNoWorkspace?: boolean }) {
  const { data, isPending } = useSession()
  const location = useLocation()
  if (isPending) return <div className="page"><SkeletonRows rows={6} /></div>
  if (!data?.authenticated) return <Navigate to={`/login?next=${encodeURIComponent(location.pathname)}`} replace />
  if (data.needs_onboarding && !allowNoWorkspace) return <Navigate to="/onboarding" replace />
  return <>{children}</>
}
