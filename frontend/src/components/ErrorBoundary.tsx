import { Component, ReactNode } from 'react'
import { reportError } from '../data/rum'
import { useT } from '../i18n/I18nProvider'

function BrokenPage() {
  const { t } = useT()
  return (
    <div className="page"><div className="empty">
      <h2>{t("This page didn't load properly.")}</h2>
      <p className="muted">{t("We've been notified. Reload the page to try again.")}</p>
      <button className="btn" onClick={() => window.location.reload()}>{t('Reload page')}</button>
    </div></div>
  )
}

/** If a page crashes, show a calm message instead of a blank screen, and report it to us. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { broken: boolean }> {
  state = { broken: false }
  static getDerivedStateFromError() { return { broken: true } }
  componentDidCatch(error: unknown) { reportError(error) }
  render() { return this.state.broken ? <BrokenPage /> : this.props.children }
}
