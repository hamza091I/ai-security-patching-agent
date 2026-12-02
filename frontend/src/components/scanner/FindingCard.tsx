import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { EngineBadge, Severity } from '../ui/Bits'
import { Button } from '../ui/Button'
import { Explain } from './Explain'
import type { Finding } from '../../data/scans'
import { useT } from '../../i18n/I18nProvider'
import { tk } from '../../i18n/translate'

const KIND_TEXT = { exact: tk('Patched in your code'), pattern: tk('Recommended pattern'), advice: tk('Manual fix') }

export function FindingCard({ finding, savedId, open, onToggle }: { finding: Finding; savedId?: number; open: boolean; onToggle: () => void }) {
  const [explain, setExplain] = useState(false)
  const { t } = useT()
  const fix = finding.fix
  return (
    <article className="finding">
      <button className="finding-head" onClick={onToggle} aria-expanded={open}>
        {open ? <ChevronDown size={16} aria-hidden /> : <ChevronRight size={16} aria-hidden className="flip-rtl" />}
        <span className="finding-title">
          <strong>{finding.type || finding.message}</strong>
          <small>{t('Line {line}', { line: finding.line_start })} &nbsp; <span dir="ltr">{finding.cwe_id}</span> &nbsp; {t('{pct}% confidence', { pct: Math.round(finding.confidence * 100) })}</small>
        </span>
        <span className="row" style={{ gap: 6 }}>
          {(finding.detected_by?.length ? finding.detected_by : [finding.engine]).map((e) => <EngineBadge key={e} engine={e} />)}
          <Severity level={finding.severity} />
        </span>
      </button>
      {open && (
        <div className="finding-body">
          <p className="small">{finding.message}</p>
          {fix && fix.after && (
            <div className="stack" style={{ gap: 8 }}>
              <div className="spread small"><strong>{t(KIND_TEXT[fix.kind])}</strong><span className="muted">{t(fix.why)}</span></div>
              <div className="patch" dir="ltr">
                <div className="before"><header>{t('Before, line {line}', { line: fix.line })}</header><pre>{fix.before || t('(no line)')}</pre></div>
                <div className="after"><header>{t('Suggested')}</header><pre>{fix.after}</pre></div>
              </div>
            </div>
          )}
          {(!fix || !fix.after) && <p className="muted small">{finding.recommendation}</p>}
          {savedId && (explain ? <Explain findingId={savedId} /> :
            <div><Button size="sm" onClick={() => setExplain(true)}>{t('Explain this finding')}</Button></div>)}
        </div>
      )}
    </article>
  )
}
