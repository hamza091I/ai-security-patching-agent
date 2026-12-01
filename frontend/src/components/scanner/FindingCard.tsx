import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { EngineBadge, Severity } from '../ui/Bits'
import { Button } from '../ui/Button'
import { Explain } from './Explain'
import type { Finding } from '../../data/scans'

const KIND_TEXT = { exact: 'Patched in your code', pattern: 'Recommended pattern', advice: 'Manual fix' }

export function FindingCard({ finding, savedId, open, onToggle }: { finding: Finding; savedId?: number; open: boolean; onToggle: () => void }) {
  const [explain, setExplain] = useState(false)
  const fix = finding.fix
  return (
    <article className="finding">
      <button className="finding-head" onClick={onToggle} aria-expanded={open}>
        {open ? <ChevronDown size={16} aria-hidden /> : <ChevronRight size={16} aria-hidden />}
        <span className="finding-title">
          <strong>{finding.type || finding.message}</strong>
          <small>Line {finding.line_start} &nbsp; {finding.cwe_id} &nbsp; {Math.round(finding.confidence * 100)}% confidence</small>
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
              <div className="spread small"><strong>{KIND_TEXT[fix.kind]}</strong><span className="muted">{fix.why}</span></div>
              <div className="patch">
                <div className="before"><header>Before, line {fix.line}</header><pre>{fix.before || '(no line)'}</pre></div>
                <div className="after"><header>Suggested</header><pre>{fix.after}</pre></div>
              </div>
            </div>
          )}
          {(!fix || !fix.after) && <p className="muted small">{finding.recommendation}</p>}
          {savedId && (explain ? <Explain findingId={savedId} /> :
            <div><Button size="sm" onClick={() => setExplain(true)}>Explain this finding</Button></div>)}
        </div>
      )}
    </article>
  )
}
