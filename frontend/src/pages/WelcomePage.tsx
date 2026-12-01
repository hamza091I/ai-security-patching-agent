import { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router'
import { useSession } from '../data/session'
import { MendRing } from '../components/visual/MendRing'
import { PixelHorizon } from '../components/visual/PixelHorizon'

/** A short hello after signing in. The tiles assemble, then we move on to the workspace. */
export default function WelcomePage() {
  const navigate = useNavigate()
  const location = useLocation() as { state?: { name?: string; next?: string } }
  const { data } = useSession()
  const name = location.state?.name || data?.user?.name?.split(' ')[0] || 'there'
  useEffect(() => {
    if (!data) return
    const next = data.needs_onboarding ? '/onboarding' : location.state?.next?.startsWith('/app') ? location.state.next : '/app'
    const timer = window.setTimeout(() => navigate(next, { replace: true }), 2200)
    return () => window.clearTimeout(timer)
  }, [data, navigate, location.state])
  return (
    <main className="welcome" id="main">
      <PixelHorizon />
      <div className="welcome-body">
        {/* The ring pulls itself together from scattered pixels: the one moment on this screen. */}
        <MendRing size={260} label="Your workspace is getting ready." />
        <h1>Welcome, <span className="serif">{name}.</span></h1>
        <p>{data?.workspace ? `Opening ${data.workspace.name}` : 'Getting your workspace ready'}</p>
      </div>
    </main>
  )
}
