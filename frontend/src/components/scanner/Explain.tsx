import { useEffect, useRef, useState } from 'react'
import { streamText } from '../../data/stream'
import { useT } from '../../i18n/I18nProvider'

/** Streams a plain-words explanation of a saved finding, piece by piece. */
export function Explain({ findingId }: { findingId: number }) {
  const [text, setText] = useState('')
  const { t } = useT()
  const [state, setState] = useState<'loading' | 'done' | 'error'>('loading')
  const started = useRef(false)
  useEffect(() => {
    if (started.current) return
    started.current = true
    const controller = new AbortController()
    streamText(`/findings/${findingId}/explain/`, (piece) => setText((t) => t + piece), controller.signal)
      .then(() => setState('done'), () => setState('error'))
    return () => controller.abort()
  }, [findingId])
  if (state === 'error' && !text) return <div className="alert alert-error">{t("The explanation couldn't load. Try again in a moment.")}</div>
  return <div className="explain" dir="ltr" aria-live="polite">{renderMarkdown(text)}{state === 'loading' && <span className="cursor" aria-hidden />}</div>
}

/** Turns the few markdown bits we use (## headings, ``` code) into elements. Never uses innerHTML. */
function renderMarkdown(text: string) {
  return text.split(/```/).map((part, i) => i % 2
    ? <pre key={i} className="patch-code" style={{ margin: '8px 0', padding: 12, background: 'var(--ink-700)', borderRadius: 8, overflowX: 'auto' }}>{part.replace(/^\w*\n/, '').trim()}</pre>
    : <span key={i}>{part.split('\n').map((line, j) => line.startsWith('## ')
        ? <strong key={j} style={{ display: 'block', color: 'var(--steel-50)', marginTop: j ? 10 : 0 }}>{line.slice(3)}</strong>
        : <span key={j}>{line}{'\n'}</span>)}</span>)
}
