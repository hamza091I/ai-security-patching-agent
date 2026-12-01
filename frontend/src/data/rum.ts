// Real user monitoring: send Core Web Vitals and JS errors to our server.
// Loaded after the page is idle so it never slows down the first paint.
const send = (name: string, value: number, extra: Record<string, string> = {}) => {
  const body = JSON.stringify({ name, value: Math.round(value * 1000) / 1000, page: location.pathname.slice(0, 200), ...extra })
  if (!navigator.sendBeacon?.('/api/v1/rum/', new Blob([body], { type: 'application/json' }))) {
    fetch('/api/v1/rum/', { method: 'POST', body, keepalive: true, headers: { 'Content-Type': 'application/json' } }).catch(() => {})
  }
}

export async function startRum() {
  const { onCLS, onFCP, onINP, onLCP, onTTFB } = await import('web-vitals')
  for (const metric of [onCLS, onFCP, onINP, onLCP, onTTFB]) metric((m) => send(m.name, m.value, { rating: m.rating }))
  window.addEventListener('error', (e) => send('JS_ERROR', 1, { detail: String(e.message).slice(0, 400) }))
}

export const reportError = (error: unknown) => send('JS_ERROR', 1, { detail: String(error).slice(0, 400) })
