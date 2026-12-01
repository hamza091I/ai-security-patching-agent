import { Component, ReactNode } from 'react'
import { reportError } from '../data/rum'

/** If a page crashes, show a calm message instead of a blank screen, and report it to us. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { broken: boolean }> {
  state = { broken: false }
  static getDerivedStateFromError() { return { broken: true } }
  componentDidCatch(error: unknown) { reportError(error) }
  render() {
    if (!this.state.broken) return this.props.children
    return (
      <div className="page"><div className="empty">
        <h2>This page didn't load properly.</h2>
        <p className="muted">We've been notified. Reload the page to try again.</p>
        <button className="btn" onClick={() => window.location.reload()}>Reload page</button>
      </div></div>
    )
  }
}
