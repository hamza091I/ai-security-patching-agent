import { useActionState, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { AuthLayout } from '../components/auth/AuthLayout'
import { PasswordStrength } from '../components/auth/PasswordStrength'
import { SsoButtons } from '../components/auth/SsoButtons'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { PasswordField } from '../components/ui/PasswordField'
import { ApiError } from '../data/api'
import { signup, useSession } from '../data/session'
import { useTurnstile } from '../hooks/useTurnstile'
import { useT } from '../i18n/I18nProvider'

type State = { error?: string; fields?: Record<string, string> }

export default function SignupPage() {
  const [params] = useSearchParams()
  const invite = params.get('invite') ?? ''
  const navigate = useNavigate()
  const client = useQueryClient()
  const { data: session } = useSession()
  const captcha = useTurnstile(session?.captcha_site_key)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const { t } = useT()

  const [state, submit, pending] = useActionState<State, FormData>(async () => {
    try {
      const result = await signup({ name, email, password, invite, captcha: captcha.token })
      await client.invalidateQueries({ queryKey: ['session'] })
      // New accounts confirm their email first; invited people already proved it.
      navigate(!result.email_verified ? '/check-email' : result.needs_onboarding ? '/onboarding' : '/welcome', { state: { name: name.split(' ')[0] } })
      return {}
    } catch (error) {
      captcha.reset()
      const e = error as ApiError
      return { error: e.message, fields: e.fields }
    }
  }, {})

  return (
    <AuthLayout title={<>{t('Find the bug, ship the')} <span className="serif">{t('fix.')}</span></>} copy={t('Scan Python, JavaScript, TypeScript and infrastructure files. Every finding comes with a patch you can read before it ships.')}>
      <div className="stack" style={{ gap: 6 }}>
        <h1>{invite ? t('Join your team') : t('Create your account')}</h1>
        <p className="lead">{invite ? t('Use the email address your invite was sent to.') : t('Free to start. You will name your workspace next.')}</p>
      </div>
      {state.error && !state.fields?.password && <div className="alert alert-error" role="alert">{t(state.error)}</div>}
      <form action={submit} className="stack">
        <Field label={t('Full name')} name="name" autoComplete="name" placeholder={t('Sara Ahmad')} required minLength={2} maxLength={120} autoFocus
          value={name} onChange={(e) => setName(e.target.value)} error={state.fields?.name && t(state.fields.name)} />
        <Field label={t('Work email')} dir="ltr" name="email" type="email" autoComplete="email" placeholder="you@company.com" required
          value={email} onChange={(e) => setEmail(e.target.value)} error={state.fields?.email && t(state.fields.email)} />
        <PasswordField label={t('Password')} name="password" autoComplete="new-password" placeholder={t('12+ characters')} required minLength={12}
          value={password} onChange={(e) => setPassword(e.target.value)} error={state.fields?.password && t(state.fields.password)}
          below={<PasswordStrength password={password} email={email} />} />
        {captcha.enabled && <div ref={captcha.box} />}
        <Button type="submit" variant="primary" wide loading={pending} loadingText={t('Creating your account')}>{t('Create account')}</Button>
        <p className="small muted">{t('By creating an account you agree to our')} <Link to="/terms">{t('Terms of Service')}</Link> {t('and')} <Link to="/privacy">{t('Privacy Policy')}</Link>{t(', and to only scan code you own or are allowed to test.')}</p>
      </form>
      <SsoButtons providers={session?.sso ?? []} />
      <p className="auth-switch">{t('Already have an account?')} <Link to="/login">{t('Sign in')}</Link></p>
    </AuthLayout>
  )
}
