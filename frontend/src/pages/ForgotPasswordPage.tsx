import { useActionState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { AuthLayout } from '../components/auth/AuthLayout'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { requestReset } from '../data/session'
import { useT } from '../i18n/I18nProvider'

export default function ForgotPasswordPage() {
  const [params] = useSearchParams()
  const { t } = useT()
  const [state, submit, pending] = useActionState<{ sent?: boolean; error?: string }, FormData>(async (_p, form) => {
    try { await requestReset(String(form.get('email'))); return { sent: true } }
    catch (e) { return { error: (e as Error).message } }
  }, {})
  return (
    <AuthLayout title={<>{t('Lost passwords get')} <span className="serif">{t('mended')}</span> {t('too.')}</>} copy={t("We'll email you a single-use link. It stops working once you set a new password.")}>
      <div className="stack" style={{ gap: 6 }}>
        <h1>{t('Reset your password')}</h1>
        <p className="lead">{t('Enter the email you sign in with.')}</p>
      </div>
      {state.sent ? (
        <div className="alert alert-ok" role="status">{t('If that email has an account, a reset link is on its way. Check your inbox and spam folder.')}</div>
      ) : (
        <form action={submit} className="stack">
          {state.error && <div className="alert alert-error" role="alert">{t(state.error)}</div>}
          <Field label={t('Email')} dir="ltr" name="email" type="email" autoComplete="email" placeholder="you@company.com" defaultValue={params.get('email') ?? ''} required autoFocus />
          <Button type="submit" variant="primary" wide loading={pending} loadingText={t('Sending link')}>{t('Send reset link')}</Button>
        </form>
      )}
      <p className="auth-switch"><Link to="/login">{t('Back to sign in')}</Link></p>
    </AuthLayout>
  )
}
