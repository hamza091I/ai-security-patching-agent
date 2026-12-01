import { useState } from 'react'
import { Link } from 'react-router'
import { ClipboardCheck, Cpu, KeyRound, Layers, ScanSearch, ShieldCheck } from 'lucide-react'
import { PublicLayout } from '../components/layout/PublicLayout'

const CARDS = [
  { icon: ScanSearch, title: 'Six engines, one report', back: 'Python AST analysis, Bandit, JavaScript and TypeScript rules, an 80-pattern catalog, infrastructure checks and a secrets scanner all read your file. You get one deduplicated list, each finding tagged with the engine that caught it.' },
  { icon: Layers, title: 'A patch for every finding', back: 'All 100 vulnerability types we detect come with a fix. When we can rewrite your exact line we show it side by side; otherwise you get the safe pattern for that language.' },
  { icon: ClipboardCheck, title: 'People approve the fixes', back: "Nothing is changed automatically. Suggested fixes wait for an admin, and approving one re-scans the patched file to prove it's actually cleaner." },
  { icon: Cpu, title: 'Explanations in plain words', back: "Click 'Explain' on any finding and we stream a short, readable explanation: what's wrong, why it matters, and how to fix it, grounded in our security knowledge base." },
  { icon: KeyRound, title: 'Built like a bank vault', back: 'Argon2 passwords, two-factor sign-in, row-level security in Postgres so workspaces can never see each other, rate limits, audit logs and encrypted provider tokens.' },
  { icon: ShieldCheck, title: 'Fits how teams ship', back: 'Connect GitHub or GitLab and every push or pull request gets scanned, with results posted back as PR comments and SARIF. Or call the API from CI with a workspace key.' },
]

export default function AboutPage() {
  const [flipped, setFlipped] = useState<number | null>(null)
  return (
    <PublicLayout>
      <section className="stack" style={{ maxWidth: 720 }}>
        <h1 style={{ fontSize: 'clamp(2.2rem, 5vw, 3.6rem)' }}>We find security bugs and hand you the fix.</h1>
        <p className="muted" style={{ fontSize: 'var(--text-lg)' }}>Tarmeem means "repair" in Arabic. We started it because security scanners are great at shouting and bad at helping. Ours tells you what's wrong in plain words and shows you the corrected code.</p>
      </section>
      <section aria-label="What we do" className="stack">
        <p className="muted small">Click a card to read more.</p>
        <div className="flip-grid">
          {CARDS.map(({ icon: Icon, title, back }, i) => (
            <button key={title} className="flip" aria-pressed={flipped === i} onClick={() => setFlipped(flipped === i ? null : i)}>
              <div className="flip-inner">
                <div className="flip-face flip-front"><Icon size={28} aria-hidden /><h3>{title}</h3><span className="flip-hint">Tap to flip</span></div>
                <div className="flip-face flip-back" aria-hidden={flipped !== i}><strong>{title}</strong><p>{back}</p></div>
              </div>
            </button>
          ))}
        </div>
      </section>
      <section className="panel" style={{ justifyItems: 'start' }}>
        <h2>Try it on your own code</h2>
        <p className="muted">Free to start. Create a workspace in under a minute.</p>
        <Link to="/signup" className="btn btn-primary">Create account</Link>
      </section>
    </PublicLayout>
  )
}
