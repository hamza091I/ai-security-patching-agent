import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import { QueryClientProvider } from '@tanstack/react-query'
// Self-hosted fonts, only the weights we use (no third-party font requests).
import '@fontsource-variable/bricolage-grotesque/wght.css'
import '@fontsource/ibm-plex-sans/latin-400.css'
import '@fontsource/ibm-plex-sans/latin-500.css'
import '@fontsource/ibm-plex-sans/latin-600.css'
import '@fontsource/jetbrains-mono/latin-400.css'
import './styles/tokens.css'
import './styles/base.css'
import './styles/controls.css'
import './styles/layout.css'
import './styles/pages.css'
import { App } from './App'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ToastProvider } from './components/ui/Toast'
import { queryClient } from './data/queryClient'
import { startRum } from './data/rum'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <ToastProvider>
          <BrowserRouter><App /></BrowserRouter>
        </ToastProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  </StrictMode>,
)

// Start real user monitoring after the page has fully loaded and the browser is idle,
// so its download never competes with what the user is waiting for.
const idle = window.requestIdleCallback ?? ((fn: () => void) => window.setTimeout(fn, 1500))
const later = () => idle(() => { startRum() }, { timeout: 5000 })
if (document.readyState === 'complete') later()
else window.addEventListener('load', later, { once: true })
