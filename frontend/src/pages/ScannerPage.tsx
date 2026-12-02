import { useMemo, useState } from 'react'
import { Link } from 'react-router'
import { FileCode2, RotateCcw } from 'lucide-react'
import { CodeEditor } from '../components/scanner/CodeEditor'
import { FindingCard } from '../components/scanner/FindingCard'
import { EngineBadge, ErrorNote, PageHead, Skeleton } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { Select } from '../components/ui/Select'
import { useToast } from '../components/ui/Toast'
import { useRequestReview } from '../data/reviews'
import { Language, LANGUAGES, SAMPLES } from '../data/samples'
import { useRunScan } from '../data/scans'
import { useCan } from '../data/session'
import { useT } from '../i18n/I18nProvider'
import { labelFor, SEVERITY_LABEL } from '../i18n/labels'

const ORDER = { critical: 0, high: 1, medium: 2, low: 3, info: 4 }

export default function ScannerPage() {
  const [language, setLanguage] = useState<Language>('python')
  const [code, setCode] = useState(SAMPLES.python)
  const [filename, setFilename] = useState(LANGUAGES[0].file)
  const [open, setOpen] = useState<string | null>(null)
  const [severity, setSeverity] = useState('all')
  const scan = useRunScan()
  const review = useRequestReview()
  const toast = useToast()
  const canScan = useCan('DEVELOPER')
  const { t } = useT()

  const pick = (value: string) => {
    const lang = LANGUAGES.find((l) => l.id === value)!
    setLanguage(lang.id); setCode(SAMPLES[lang.id]); setFilename(lang.file); scan.reset()
  }

  const result = scan.data
  const findings = useMemo(() => (result?.vulnerabilities ?? [])
    .filter((f) => severity === 'all' || f.severity === severity)
    .sort((a, b) => ORDER[a.severity] - ORDER[b.severity] || a.line_start - b.line_start), [result, severity])
  const flagged = useMemo(() => new Set((result?.vulnerabilities ?? []).map((f) => f.line_start)), [result])
  const engines = useMemo(() => Object.entries(result?.engines ?? {}).filter(([, n]) => n > 0), [result])

  const sendToReview = () => review.mutate({ code, filename, scan_id: result?.scan_id }, {
    onSuccess: () => toast(t('Fix sent for review. An admin can approve it under Fix reviews.')),
    onError: (e) => toast(t(e.message), 'error'),
  })

  return (
    <div className="page">
      <PageHead title={t('Scan code')} intro={t('Pick a language to load a sample with real bugs, or paste your own file. Nothing you paste is ever run.')} />
      <div className="scanner-grid">
        <CodeEditor code={code} onChange={setCode} filename={filename} onFilename={setFilename} flagged={flagged} />
        <aside className="stack">
          <Select label={t('Language')} value={language} onChange={pick}
            options={LANGUAGES.map((l) => ({ value: l.id, label: l.label, color: l.color, note: l.engines }))} />
          <Button variant="primary" wide loading={scan.isPending} loadingText={t('Scanning')} disabled={!code.trim() || !canScan}
            onClick={() => scan.mutate({ code, filename, engine: language })}>{t('Scan code')}</Button>
          {!canScan && <p className="small muted">{t('Viewers can read results but not run scans.')}</p>}
          <Button variant="ghost" size="sm" onClick={() => pick(language)}><RotateCcw size={14} /> {t('Reset to sample')}</Button>
          <div className="panel small">
            <strong>{t('What happens')}</strong>
            <p className="muted">{t('Engines read the file, each finding gets a CWE, a severity and a suggested patch. A person approves fixes before anything changes.')}</p>
          </div>
        </aside>
      </div>

      <ErrorNote error={scan.error} />
      {scan.isPending && <div className="stack"><Skeleton height={60} /><Skeleton height={60} /><Skeleton height={60} /></div>}
      {result && (
        <section className="stack" aria-live="polite">
          <div className="spread">
            <div>
              <h2>{result.summary.total_findings ? t('{count} things to fix', { count: result.summary.total_findings }) : t('No problems found')}</h2>
              <p className="muted small">{t('Scanned in {ms} ms. Findings per engine (one finding can be confirmed by several):', { ms: Math.round(result.summary.duration_ms) })}</p>
              <div className="row" style={{ marginTop: 6 }}>{engines.map(([e, n]) => <span key={e} className="row" style={{ gap: 4 }}><EngineBadge engine={e} /><small className="muted">{n}</small></span>)}</div>
            </div>
            <div className="row">
              <select className="input" style={{ width: 160, minHeight: 38 }} aria-label={t('Filter by severity')} value={severity} onChange={(e) => setSeverity(e.target.value)}>
                <option value="all">{t('All severities')}</option>{['critical', 'high', 'medium', 'low'].map((s) => <option key={s} value={s}>{t(labelFor(SEVERITY_LABEL, s))}</option>)}
              </select>
              {result.is_vulnerable && <Button loading={review.isPending} loadingText={t('Sending')} onClick={sendToReview}>{t('Send fix for review')}</Button>}
            </div>
          </div>
          {findings.map((f) => (
            <FindingCard key={f.finding_id} finding={f} savedId={f.saved_id} open={open === f.finding_id}
              onToggle={() => setOpen(open === f.finding_id ? null : f.finding_id)} />
          ))}
          {result.patch.changes.length > 0 && (
            <details className="panel">
              <summary className="row" style={{ cursor: 'pointer' }}><FileCode2 size={16} /> {t('Full patched file ({count} automatic changes)', { count: result.patch.changes.length })}</summary>
              <ul className="small" dir="ltr">{result.patch.changes.map((c, i) => <li key={i}>{c.cwe_id}: {c.description}</li>)}</ul>
              <pre className="explain" dir="ltr" style={{ overflowX: 'auto' }}>{result.patched_code}</pre>
            </details>
          )}
          <p className="small muted">{t('See every finding across scans on the')} <Link to="/app/findings">{t('Findings')}</Link> {t('page.')}</p>
        </section>
      )}
    </div>
  )
}
