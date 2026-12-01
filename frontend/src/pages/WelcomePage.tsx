import { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router'
import { useSession } from '../data/session'

/** A short hello after signing in. The tiles assemble, then we move on to the workspace. */
export default function WelcomePage() {
  const navigate = useNavigate()
  const location = useLocation() as { state?: { name?: string; next?: string } }
  const { data } = useSession()
  const name = location.state?.name || data?.user?.name?.split(' ')[0] || 'there'
  useEffect(() => {
    if (!data) return
    const next = data.needs_onboarding ? '/onboarding' : location.state?.next?.startsWith('/app') ? location.state.next : '/app'
    const timer = window.setTimeout(() => navigate(next, { replace: true }), 1700)
    return () => window.clearTimeout(timer)
  }, [data, navigate, location.state])
  return (
    <main className="welcome" id="main">
      <div>
        <div className="welcome-mark" aria-hidden>
          {Array.from({ length: 16 }, (_, i) => <i key={i} className={i === 5 || i === 10 ? 'seam' : ''} style={{ animationDelay: `${i * 35}ms` }} />)}
        </div>
        <h1>Welcome, {name}</h1>
        <p>{data?.workspace ? `Opening ${data.workspace.name}` : 'Getting your workspace ready'}</p>
      </div>
    </main>
  )
}
