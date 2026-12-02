import { useActionState, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { AuthLayout } from '../components/auth/AuthLayout'
import { PasswordStrength } from '../components/auth/PasswordStrength'
import { Button } from '../components/ui/Button'
import { PasswordField } from '../components/ui/PasswordField'
import { ApiError } from '../data/api'
import { confirmReset } from '../data/session'
import { useT } from '../i18n/I18nProvider'

export default function ResetPasswordPage() {
  const [params] = useSearchParams()
  const [password, setPassword] = useState('')
  const { t } = useT()
  const [state, submit, pending] = useActionState<{ done?: boolean; error?: string; field?: string }, FormData>(async () => {
    try {
      await confirmReset({ uid: params.get('uid') ?? '', token: params.get('token') ?? '', password })
      return { done: true }
    } catch (e) {
      const error = e as ApiError
      return { error: error.message, field: error.fields.password }
    }
  }, {})
  return (
    <AuthLayout title={<>{t('A fresh')} <span className="serif">{t('start.')}</span></>} copy={t("Choose a long password you don't use anywhere else. All your other sessions will be signed out.")}>
      <h1>{t('Choose a new password')}</h1>
      {state.done ? (
        <><div className="alert alert-ok" role="status">{t('Password updated. You can sign in now.')}</div>
          <Link className="btn btn-primary btn-wide" to="/login">{t('Sign in')}</Link></>
      ) : (
        <form action={submit} className="stack">
          {state.error && !state.field && <div className="alert alert-error" role="alert">{t(state.error)}</div>}
          <PasswordField label={t('New password')} name="password" autoComplete="new-password" placeholder={t('12+ characters')} required minLength={12}
            value={password} onChange={(e) => setPassword(e.target.value)} error={state.field && t(state.field)} below={<PasswordStrength password={password} email="" />} />
          <Button type="submit" variant="primary" wide loading={pending} loadingText={t('Saving')}>{t('Save new password')}</Button>
        </form>
      )}
    </AuthLayout>
  )
}
