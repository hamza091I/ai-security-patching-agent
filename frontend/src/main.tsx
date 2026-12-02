import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import { QueryClientProvider } from '@tanstack/react-query'
// Self-hosted fonts, only the weights we use (no third-party font requests).
import '@fontsource-variable/instrument-sans/wght.css'
import '@fontsource/instrument-serif/latin-400-italic.css'
import '@fontsource/jetbrains-mono/latin-400.css'
// Arabic fonts: the browser only downloads them when Arabic text is on screen.
import '@fontsource/ibm-plex-sans-arabic/arabic-400.css'
import '@fontsource/ibm-plex-sans-arabic/arabic-500.css'
import '@fontsource/ibm-plex-sans-arabic/arabic-600.css'
import '@fontsource/amiri/arabic-400.css'
import './styles/tokens.css'
import './styles/base.css'
import './styles/controls.css'
import './styles/layout.css'
import './styles/pages.css'
import './styles/visual.css'
import { App } from './App'
import { ErrorBoundary } from './components/ErrorBoundary'
import { ToastProvider } from './components/ui/Toast'
import { queryClient } from './data/queryClient'
import { startRum } from './data/rum'
import { I18nProvider } from './i18n/I18nProvider'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <I18nProvider>
          <ToastProvider>
            <BrowserRouter><App /></BrowserRouter>
          </ToastProvider>
        </I18nProvider>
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
