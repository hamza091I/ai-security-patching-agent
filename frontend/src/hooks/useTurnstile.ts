import { useEffect, useRef, useState } from 'react'

declare global {
  interface Window { turnstile?: { render: (el: HTMLElement, opts: Record<string, unknown>) => string; reset: (id: string) => void } }
}

/** Cloudflare Turnstile captcha. The script loads only on pages that need it, after the form renders. */
export function useTurnstile(siteKey: string | null | undefined, active = true) {
  const box = useRef<HTMLDivElement>(null)
  const [token, setToken] = useState('')
  const widget = useRef<string>('')
  useEffect(() => {
    if (!siteKey || !active || !box.current) return
    const draw = () => {
      if (window.turnstile && box.current && !widget.current) {
        widget.current = window.turnstile.render(box.current, { sitekey: siteKey, theme: 'dark', callback: setToken, 'expired-callback': () => setToken('') })
      }
    }
    if (window.turnstile) return draw()
    const script = document.createElement('script')
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit'
    script.async = true
    script.defer = true
    script.onload = draw
    document.head.appendChild(script)
  }, [siteKey, active])
  const reset = () => { if (widget.current) window.turnstile?.reset(widget.current); setToken('') }
  return { box, token, reset, enabled: Boolean(siteKey && active) }
}
