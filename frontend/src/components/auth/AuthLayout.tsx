import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router'
import { BrandMark } from '../BrandMark'
import { MendRing } from '../visual/MendRing'
import { PixelHorizon } from '../visual/PixelHorizon'
import { SignalCards } from '../visual/SignalCards'

/**
 * Sign in / sign up: pixel dusk across the whole screen, the form in a glass card
 * on the left (where the eye lands first), and the pixel ring being repaired on the right.
 */
export function AuthLayout({ children, title, copy }: { children: ReactNode; title: ReactNode; copy: string }) {
  const onSignup = useLocation().pathname.startsWith('/signup')
  return (
    <div className="auth">
      <PixelHorizon />
      <header className="auth-nav">
        <BrandMark to="/" />
        <nav aria-label="Site">
          <Link to="/about">About</Link>
          <Link to="/contact">Contact</Link>
          <Link className="btn btn-sm" to={onSignup ? '/login' : '/signup'}>{onSignup ? 'Sign in' : 'Create account'}</Link>
        </nav>
      </header>
      <div className="auth-grid">
        <main id="main" className="auth-card glass">{children}</main>
        <aside className="auth-stage">
          <span className="badge badge-dot">Tarmeem security</span>
          <h2>{title}</h2>
          <p>{copy}</p>
          <div className="ring-stage">
            <MendRing size={380} />
            <SignalCards />
          </div>
        </aside>
      </div>
    </div>
  )
}
