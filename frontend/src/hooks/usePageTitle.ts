import { useEffect } from 'react'
import { useLocation } from 'react-router'
import { useT } from '../i18n/I18nProvider'
import { tk } from '../i18n/translate'

// Browser tab titles, by page. Unknown pages just show the product name.
const TITLES: Record<string, string> = {
  '/login': tk('Sign in'), '/signup': tk('Create account'), '/about': tk('About'), '/contact': tk('Contact'),
  '/terms': tk('Terms of Service'), '/privacy': tk('Privacy Policy'), '/check-email': tk('Check your email'),
  '/forgot-password': tk('Reset your password'), '/onboarding': tk('Name your workspace'),
  '/app': tk('Home'), '/app/scan': tk('Scan code'), '/app/findings': tk('Findings'), '/app/reviews': tk('Fix reviews'),
  '/app/scans': tk('Scan history'), '/app/engines': tk('Engines'), '/app/projects': tk('Projects'),
  '/app/integrations': tk('Repositories'), '/app/team': tk('Team'), '/app/keys': tk('API keys'),
  '/app/audit': tk('Audit log'), '/app/settings': tk('Settings'),
}

/** Keeps the browser tab title in step with the page and the language. */
export function usePageTitle() {
  const { pathname } = useLocation()
  const { t } = useT()
  useEffect(() => {
    const page = TITLES[pathname]
    document.title = page ? `${t(page)} | Tarmeem` : 'Tarmeem'
  }, [pathname, t])
}
