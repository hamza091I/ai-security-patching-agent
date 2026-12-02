import { useEffect, useState } from 'react'
import { Navigate } from 'react-router'
import { MailCheck } from 'lucide-react'
import { AuthLayout } from '../components/auth/AuthLayout'
import { Button } from '../components/ui/Button'
import { ApiError } from '../data/api'
import { resendVerification, useLogout, useSession } from '../data/session'
import { useT } from '../i18n/I18nProvider'

const WAIT_SECONDS = 60

/** Shown after sign up until the person clicks the link in their email. */
export default function CheckEmailPage() {
  const { t } = useT()
  const { data, refetch } = useSession()
  const logout = useLogout()
  const [wait, setWait] = useState(0)
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null)
  const [busy, setBusy] = useState(false)

  // Count down so people can't hammer the resend button.
  useEffect(() => {
    if (!wait) return
    const timer = window.setTimeout(() => setWait((w) => w - 1), 1000)
    return () => window.clearTimeout(timer)
  }, [wait])

  // If they confirm in another tab, notice it and move on.
  useEffect(() => {
    const onFocus = () => { refetch() }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [refetch])

  if (data && !data.authenticated) return <Navigate to="/login" replace />
  if (data?.user?.email_verified) return <Navigate to={data.needs_onboarding ? '/onboarding' : '/app'} replace />

  const resend = async () => {
    setBusy(true); setNote(null)
    try {
      await resendVerification()
      setNote({ ok: true, text: t('We sent a new link. It can take a minute to arrive.') })
      setWait(WAIT_SECONDS)
    } catch (e) {
      setNote({ ok: false, text: t((e as ApiError).message) })
    } finally { setBusy(false) }
  }

  return (
    <AuthLayout title={<>{t('One last step to')} <span className="serif">{t('get in.')}</span></>} copy={t('Confirming your email keeps your workspace safe and lets us send you reset links and alerts.')}>
      <div className="stack" style={{ gap: 6 }}>
        <MailCheck size={32} aria-hidden />
        <h1>{t('Check your email')}</h1>
        <p className="lead">{t('We sent a confirmation link to')} <strong dir="ltr">{data?.user?.email}</strong>. {t('Open it to start using Tarmeem.')}</p>
      </div>
      {note && <div className={`alert ${note.ok ? 'alert-ok' : 'alert-error'}`} role="status">{note.text}</div>}
      <Button variant="primary" wide loading={busy} loadingText={t('Sending link')} disabled={wait > 0} onClick={resend}>
        {wait > 0 ? t('Send again in {seconds}s', { seconds: wait }) : t('Send the link again')}
      </Button>
      <p className="small muted">{t("Can't find it? Check your spam folder.")}</p>
      <p className="auth-switch">{t('Wrong email?')} <button type="button" className="text-link" onClick={() => logout.mutate()}>{t('Sign out and start over')}</button></p>
    </AuthLayout>
  )
}
