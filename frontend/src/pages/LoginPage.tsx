import { useActionState, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { AuthLayout } from '../components/auth/AuthLayout'
import { SsoButtons } from '../components/auth/SsoButtons'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { PasswordField } from '../components/ui/PasswordField'
import { ApiError } from '../data/api'
import { login, loginWithCode, useSession } from '../data/session'
import { useTurnstile } from '../hooks/useTurnstile'

type State = { error?: string; needCode?: boolean; needCaptcha?: boolean }

export default function LoginPage() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const client = useQueryClient()
  const { data: session } = useSession()
  const [email, setEmail] = useState('')
  const [captchaNeeded, setCaptchaNeeded] = useState(false)
  const captcha = useTurnstile(session?.captcha_site_key, captchaNeeded)

  const finish = async (name?: string) => {
    await client.invalidateQueries({ queryKey: ['session'] })
    navigate('/welcome', { state: { name, next: params.get('next') } })
  }

  // useActionState keeps the button in a pending state until the request ends: no double submits.
  const [state, submit, pending] = useActionState<State, FormData>(async (previous, form) => {
    try {
      if (previous.needCode || params.get('step') === '2fa') {
        const result = await loginWithCode(String(form.get('code')))
        await finish(result.welcome_name)
        return {}
      }
      const result = await login({ email: String(form.get('email')), password: String(form.get('password')), captcha: captcha.token })
      if (result.two_factor_required) return { needCode: true }
      await finish(result.welcome_name)
      return {}
    } catch (error) {
      const e = error as ApiError
      if (e.captchaRequired) { setCaptchaNeeded(true); captcha.reset() }
      return { error: e.message, needCode: previous.needCode }
    }
  }, { needCode: params.get('step') === '2fa' })

  const askCode = state.needCode
  return (
    <AuthLayout title={<>Broken code, quietly <span className="serif">mended.</span></>} copy="Sign in to see what changed since your last scan and which fixes are waiting for your review.">
      <div className="stack" style={{ gap: 6 }}>
        <h1>{askCode ? 'Enter your code' : 'Welcome back'}</h1>
        <p className="lead">{askCode ? 'Open your authenticator app and type the 6-digit code, or use a backup code.' : 'Sign in to your Tarmeem workspace.'}</p>
      </div>
      {(state.error || params.get('error')) && <div className="alert alert-error" role="alert">{state.error || params.get('error')}</div>}
      <form action={submit} className="stack" noValidate={false}>
        {askCode ? (
          <Field label="Authentication code" name="code" inputMode="numeric" autoComplete="one-time-code" placeholder="123 456" required autoFocus maxLength={20} />
        ) : (
          <>
            <Field label="Work email" name="email" type="email" autoComplete="email" placeholder="you@company.com" required autoFocus
              value={email} onChange={(e) => setEmail(e.target.value)} />
            <PasswordField label="Password" name="password" autoComplete="current-password" placeholder="Your password" required
              below={<Link to={`/forgot-password${email ? `?email=${encodeURIComponent(email)}` : ''}`} className="small" style={{ justifySelf: 'end' }}>Forgot password?</Link>} />
            {captcha.enabled && <div ref={captcha.box} />}
          </>
        )}
        <Button type="submit" variant="primary" wide loading={pending} loadingText={askCode ? 'Checking code' : 'Signing in'}>
          {askCode ? 'Verify and sign in' : 'Sign in'}
        </Button>
      </form>
      {!askCode && <SsoButtons providers={session?.sso ?? []} />}
      <p className="auth-switch">New to Tarmeem? <Link to="/signup">Create an account</Link></p>
    </AuthLayout>
  )
}
