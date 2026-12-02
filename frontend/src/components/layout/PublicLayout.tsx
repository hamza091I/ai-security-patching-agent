import { ReactNode, useRef } from 'react'
import { Link } from 'react-router'
import { BrandMark } from '../BrandMark'
import { useSession } from '../../data/session'
import { useT } from '../../i18n/I18nProvider'
import { LanguageSwitch } from '../LanguageSwitch'
import { usePageMotion } from '../../hooks/usePageMotion'

export function PublicLayout({ children }: { children: ReactNode }) {
  const { data } = useSession()
  const { t } = useT()
  const main = useRef<HTMLElement>(null)
  usePageMotion(main)
  return (
    <div className="public">
      <header className="auth-nav public-nav-bar">
        <BrandMark to={data?.authenticated ? '/app' : '/'} />
        <nav aria-label="Site">
          <Link to="/about">{t('About')}</Link>
          <Link to="/contact">{t('Contact')}</Link>
          <LanguageSwitch />
          {data?.authenticated
            ? <Link className="btn btn-sm" to="/app">{t('Open workspace')}</Link>
            : <><Link to="/login">{t('Sign in')}</Link><Link className="btn btn-sm" to="/signup">{t('Create account')}</Link></>}
        </nav>
      </header>
      <main id="main" ref={main}>{children}</main>
      <footer>
        <span>{t('Tarmeem. Find it, fix it, prove it.')}</span>
        <nav className="row" aria-label={t('Legal')}><Link to="/terms">{t('Terms of Service')}</Link><Link to="/privacy">{t('Privacy Policy')}</Link><a href="mailto:tarmeem.official@gmail.com" dir="ltr">tarmeem.official@gmail.com</a></nav>
      </footer>
    </div>
  )
}
