import { FormEvent, useState } from 'react'
import { Clock, Mail, ShieldCheck } from 'lucide-react'
import { PublicLayout } from '../components/layout/PublicLayout'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { ApiError } from '../data/api'
import { sendContact } from '../data/account'
import { useSession } from '../data/session'
import { useTurnstile } from '../hooks/useTurnstile'

const EMAIL = 'tarmeem.official@gmail.com'
const TOPICS = [['sales', 'Pricing and plans'], ['support', 'Help with my account'], ['security', 'Report a security issue'], ['partnership', 'Partnership'], ['other', 'Something else']]

export default function ContactPage() {
  const { data: session } = useSession()
  const captcha = useTurnstile(session?.captcha_site_key)
  const [form, setForm] = useState({ name: '', email: '', company: '', topic: 'sales', message: '', website: '' })
  const [state, setState] = useState<{ busy?: boolean; done?: string; error?: string; fields?: Record<string, string> }>({})
  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => setForm({ ...form, [key]: e.target.value })

  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setState({ busy: true })
    try { setState({ done: (await sendContact({ ...form, captcha: captcha.token })).message }) }
    catch (err) { captcha.reset(); const error = err as ApiError; setState({ error: error.message, fields: error.fields }) }
  }

  return (
    <PublicLayout>
      <section className="grid-2" style={{ alignItems: 'start' }}>
        <div className="stack">
          <h1>Talk to us</h1>
          <p className="muted">Questions about plans, a bug, or a security report: send a message and a person will answer.</p>
          <div className="panel stack small">
            <div className="row"><Mail size={18} aria-hidden /><a href={`mailto:${EMAIL}`}>{EMAIL}</a></div>
            <div className="row"><Clock size={18} aria-hidden /><span>We reply within one business day (Sunday to Thursday).</span></div>
            <div className="row"><ShieldCheck size={18} aria-hidden /><span>Found a vulnerability in Tarmeem? Pick "Report a security issue". We respond to those first.</span></div>
          </div>
        </div>
        <div className="panel">
          {state.done ? <div className="alert alert-ok" role="status">{state.done}</div> : (
            <form className="stack" onSubmit={submit}>
              <h2>Send a message</h2>
              {state.error && !state.fields && <div className="alert alert-error" role="alert">{state.error}</div>}
              <Field label="Your name" value={form.name} onChange={set('name')} placeholder="Sara Ahmad" required minLength={2} autoComplete="name" error={state.fields?.name} />
              <Field label="Email" type="email" value={form.email} onChange={set('email')} placeholder="you@company.com" required autoComplete="email" error={state.fields?.email} />
              <Field label="Company (optional)" value={form.company} onChange={set('company')} placeholder="Acme" autoComplete="organization" />
              <label className="field"><span>What's it about?</span>
                <select className="input" value={form.topic} onChange={set('topic')}>{TOPICS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
              </label>
              <label className="field"><span>Message</span>
                <textarea className="input" value={form.message} onChange={set('message')} placeholder="Tell us a bit about what you need." required minLength={10} maxLength={4000} rows={5} />
                {state.fields?.message && <small className="field-error">{state.fields.message}</small>}
              </label>
              {/* Hidden from people; bots fill it in and get ignored. */}
              <input className="sr-only" tabIndex={-1} autoComplete="off" aria-hidden name="website" value={form.website} onChange={set('website')} />
              {captcha.enabled && <div ref={captcha.box} />}
              <Button type="submit" variant="primary" wide loading={state.busy} loadingText="Sending">Send message</Button>
            </form>
          )}
        </div>
      </section>
    </PublicLayout>
  )
}
