import { useMemo, useRef } from 'react'

type Props = { code: string; onChange: (code: string) => void; filename: string; onFilename: (name: string) => void; flagged: Set<number> }

/** A plain textarea with line numbers. Flagged lines turn red in the gutter. */
export function CodeEditor({ code, onChange, filename, onFilename, flagged }: Props) {
  const area = useRef<HTMLTextAreaElement>(null)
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
    <div className="editor">
      <div className="editor-bar">
        <label className="sr-only" htmlFor="filename">File name</label>
        <input id="filename" value={filename} onChange={(e) => onFilename(e.target.value)} spellCheck={false} maxLength={255} />
      </div>
      <div className="editor-body">
        <div className="editor-gutter" aria-hidden>
          {Array.from({ length: lines }, (_, i) => <div key={i} className={flagged.has(i + 1) ? 'hit' : ''}>{i + 1}</div>)}
        </div>
        <textarea ref={area} value={code} onChange={(e) => onChange(e.target.value)} onKeyDown={onKey}
          rows={Math.max(18, lines)} spellCheck={false} aria-label="Code to scan" autoCapitalize="off" autoCorrect="off" />
      </div>
      <div className="editor-foot"><span>{lines} lines, {(bytes / 1024).toFixed(1)} KB</span><span>Read as text, never executed</span></div>
    </div>
  )
}
