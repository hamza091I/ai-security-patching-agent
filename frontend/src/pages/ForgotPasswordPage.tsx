import { useActionState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { AuthLayout } from '../components/auth/AuthLayout'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { requestReset } from '../data/session'

export default function ForgotPasswordPage() {
  const [params] = useSearchParams()
  const [state, submit, pending] = useActionState<{ sent?: boolean; error?: string }, FormData>(async (_p, form) => {
    try { await requestReset(String(form.get('email'))); return { sent: true } }
    catch (e) { return { error: (e as Error).message } }
  }, {})
  return (
    <AuthLayout title={<>Lost passwords get <span className="serif">mended</span> too.</>} copy="We'll email you a single-use link. It stops working once you set a new password.">
      <div className="stack" style={{ gap: 6 }}>
        <h1>Reset your password</h1>
        <p className="lead">Enter the email you sign in with.</p>
      </div>
      {state.sent ? (
        <div className="alert alert-ok" role="status">If that email has an account, a reset link is on its way. Check your inbox and spam folder.</div>
      ) : (
        <form action={submit} className="stack">
          {state.error && <div className="alert alert-error" role="alert">{state.error}</div>}
          <Field label="Email" name="email" type="email" autoComplete="email" placeholder="you@company.com" defaultValue={params.get('email') ?? ''} required autoFocus />
          <Button type="submit" variant="primary" wide loading={pending} loadingText="Sending link">Send reset link</Button>
        </form>
      )}
      <p className="auth-switch"><Link to="/login">Back to sign in</Link></p>
    </AuthLayout>
  )
}
