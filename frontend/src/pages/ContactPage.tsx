import { FormEvent, useState } from 'react'
import { Clock, Mail, ShieldCheck } from 'lucide-react'
import { PublicLayout } from '../components/layout/PublicLayout'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { ApiError } from '../data/api'
import { sendContact } from '../data/account'
import { useSession } from '../data/session'
import { useTurnstile } from '../hooks/useTurnstile'
import { useT } from '../i18n/I18nProvider'
import { tk } from '../i18n/translate'

const EMAIL = 'tarmeem.official@gmail.com'
const TOPICS = [['sales', tk('Pricing and plans')], ['support', tk('Help with my account')], ['security', tk('Report a security issue')], ['partnership', tk('Partnership')], ['other', tk('Something else')]]

export default function ContactPage() {
  const { data: session } = useSession()
  const captcha = useTurnstile(session?.captcha_site_key)
  const { t } = useT()
  const [form, setForm] = useState({ name: '', email: '', company: '', topic: 'sales', message: '', website: '' })
  const [state, setState] = useState<{ busy?: boolean; done?: string; error?: string; fields?: Record<string, string> }>({})
  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => setForm({ ...form, [key]: e.target.value })

  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setState({ busy: true })
    try { setState({ done: t((await sendContact({ ...form, captcha: captcha.token })).message) }) }
    catch (err) { captcha.reset(); const error = err as ApiError; setState({ error: t(error.message), fields: error.fields }) }
  }

  return (
    <PublicLayout>
      <section className="grid-2" style={{ alignItems: 'start' }}>
        <div className="stack">
          <h1>{t('Talk to us')}</h1>
          <p className="muted">{t('Questions about plans, a bug, or a security report: send a message and a person will answer.')}</p>
          <div className="panel stack small">
            <div className="row"><Mail size={18} aria-hidden /><a href={`mailto:${EMAIL}`} dir="ltr">{EMAIL}</a></div>
            <div className="row"><Clock size={18} aria-hidden /><span>{t('We reply within one business day (Sunday to Thursday).')}</span></div>
            <div className="row"><ShieldCheck size={18} aria-hidden /><span>{t('Found a vulnerability in Tarmeem? Pick "Report a security issue". We respond to those first.')}</span></div>
          </div>
        </div>
        <div className="panel">
          {state.done ? <div className="alert alert-ok" role="status">{state.done}</div> : (
            <form className="stack" onSubmit={submit}>
              <h2>{t('Send a message')}</h2>
              {state.error && !state.fields && <div className="alert alert-error" role="alert">{state.error}</div>}
              <Field label={t('Your name')} value={form.name} onChange={set('name')} placeholder={t('Sara Ahmad')} required minLength={2} autoComplete="name" error={state.fields?.name && t(state.fields.name)} />
              <Field label={t('Email')} dir="ltr" type="email" value={form.email} onChange={set('email')} placeholder="you@company.com" required autoComplete="email" error={state.fields?.email && t(state.fields.email)} />
              <Field label={t('Company (optional)')} value={form.company} onChange={set('company')} placeholder={t('Acme')} autoComplete="organization" />
              <label className="field"><span>{t("What's it about?")}</span>
                <select className="input" value={form.topic} onChange={set('topic')}>{TOPICS.map(([v, l]) => <option key={v} value={v}>{t(l)}</option>)}</select>
              </label>
              <label className="field"><span>{t('Message')}</span>
                <textarea className="input" value={form.message} onChange={set('message')} placeholder={t('Tell us a bit about what you need.')} required minLength={10} maxLength={4000} rows={5} />
                {state.fields?.message && <small className="field-error">{t(state.fields.message)}</small>}
              </label>
              {/* Hidden from people; bots fill it in and get ignored. */}
              <input className="sr-only" tabIndex={-1} autoComplete="off" aria-hidden name="website" value={form.website} onChange={set('website')} />
              {captcha.enabled && <div ref={captcha.box} />}
              <Button type="submit" variant="primary" wide loading={state.busy} loadingText={t('Sending')}>{t('Send message')}</Button>
            </form>
          )}
        </div>
      </section>
    </PublicLayout>
  )
}
