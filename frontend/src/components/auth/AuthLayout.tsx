import { ReactNode, useRef } from 'react'
import { Link, useLocation } from 'react-router'
import { BrandMark } from '../BrandMark'
import { MendRing } from '../visual/MendRing'
import { PixelHorizon } from '../visual/PixelHorizon'
import { SignalCards } from '../visual/SignalCards'
import { useT } from '../../i18n/I18nProvider'
import { LanguageSwitch } from '../LanguageSwitch'
import { usePageMotion } from '../../hooks/usePageMotion'

/**
 * Sign in / sign up: pixel dusk across the whole screen, the form in a glass card
 * on the left (where the eye lands first), and the pixel ring being repaired on the right.
 */
export function AuthLayout({ children, title, copy }: { children: ReactNode; title: ReactNode; copy: string }) {
  const onSignup = useLocation().pathname.startsWith('/signup')
  const { t } = useT()
  const grid = useRef<HTMLDivElement>(null)
  usePageMotion(grid)
  return (
    <div className="auth">
      <PixelHorizon />
      <header className="auth-nav">
        <BrandMark to="/" />
        <nav aria-label="Site">
          <Link to="/about">{t('About')}</Link>
          <Link to="/contact">{t('Contact')}</Link>
          <LanguageSwitch />
          <Link className="btn btn-sm" to={onSignup ? '/login' : '/signup'}>{onSignup ? t('Sign in') : t('Create account')}</Link>
        </nav>
      </header>
      <div className="auth-grid" ref={grid}>
        <main id="main" className="auth-card glass">{children}</main>
        <aside className="auth-stage">
          <span className="badge badge-dot">{t('Tarmeem security')}</span>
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
