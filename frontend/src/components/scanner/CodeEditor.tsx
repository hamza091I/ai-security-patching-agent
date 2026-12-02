import { useMemo, useRef } from 'react'
import { useT } from '../../i18n/I18nProvider'

type Props = { code: string; onChange: (code: string) => void; filename: string; onFilename: (name: string) => void; flagged: Set<number> }

/** A plain textarea with line numbers. Flagged lines turn red in the gutter. */
export function CodeEditor({ code, onChange, filename, onFilename, flagged }: Props) {
  const area = useRef<HTMLTextAreaElement>(null)
  const { t } = useT()
  const lines = useMemo(() => code.split('\n').length, [code])
  const bytes = useMemo(() => new Blob([code]).size, [code])
  const onKey = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key !== 'Tab') return
    e.preventDefault()
    const el = e.currentTarget
    const start = el.selectionStart
    onChange(code.slice(0, start) + '    ' + code.slice(el.selectionEnd))
    requestAnimationFrame(() => { el.selectionStart = el.selectionEnd = start + 4 })
  }
  return (
    <div className="editor" dir="ltr">
      <div className="editor-bar">
        <label className="sr-only" htmlFor="filename">{t('File name')}</label>
        <input id="filename" value={filename} onChange={(e) => onFilename(e.target.value)} spellCheck={false} maxLength={255} />
      </div>
      <div className="editor-body">
        <div className="editor-gutter" aria-hidden>
          {Array.from({ length: lines }, (_, i) => <div key={i} className={flagged.has(i + 1) ? 'hit' : ''}>{i + 1}</div>)}
        </div>
        <textarea ref={area} value={code} onChange={(e) => onChange(e.target.value)} onKeyDown={onKey}
          rows={Math.max(18, lines)} spellCheck={false} aria-label={t('Code to scan')} autoCapitalize="off" autoCorrect="off" />
      </div>
      <div className="editor-foot"><span>{t('{lines} lines, {kb} KB', { lines, kb: (bytes / 1024).toFixed(1) })}</span><span>{t('Read as text, never executed')}</span></div>
    </div>
  )
}
