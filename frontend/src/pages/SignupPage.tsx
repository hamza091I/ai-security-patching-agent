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

  const [state, submit, pending] = useActionState<State, FormData>(async () => {
    try {
      const result = await signup({ name, email, password, invite, captcha: captcha.token })
      await client.invalidateQueries({ queryKey: ['session'] })
      navigate(result.needs_onboarding ? '/onboarding' : '/welcome', { state: { name: name.split(' ')[0] } })
      return {}
    } catch (error) {
      captcha.reset()
      const e = error as ApiError
      return { error: e.message, fields: e.fields }
    }
  }, {})

  return (
    <AuthLayout title={<>Find the bug, ship the <span className="serif">fix.</span></>} copy="Scan Python, JavaScript, TypeScript and infrastructure files. Every finding comes with a patch you can read before it ships.">
      <div className="stack" style={{ gap: 6 }}>
        <h1>{invite ? 'Join your team' : 'Create your account'}</h1>
        <p className="lead">{invite ? 'Use the email address your invite was sent to.' : 'Free to start. You will name your workspace next.'}</p>
      </div>
      {state.error && !state.fields?.password && <div className="alert alert-error" role="alert">{state.error}</div>}
      <form action={submit} className="stack">
        <Field label="Full name" name="name" autoComplete="name" placeholder="Sara Ahmad" required minLength={2} maxLength={120} autoFocus
          value={name} onChange={(e) => setName(e.target.value)} error={state.fields?.name} />
        <Field label="Work email" name="email" type="email" autoComplete="email" placeholder="you@company.com" required
          value={email} onChange={(e) => setEmail(e.target.value)} error={state.fields?.email} />
        <PasswordField label="Password" name="password" autoComplete="new-password" placeholder="12+ characters" required minLength={12}
          value={password} onChange={(e) => setPassword(e.target.value)} error={state.fields?.password}
          below={<PasswordStrength password={password} email={email} />} />
        {captcha.enabled && <div ref={captcha.box} />}
        <Button type="submit" variant="primary" wide loading={pending} loadingText="Creating your account">Create account</Button>
        <p className="small muted">By creating an account you agree to keep scanned code you own or are allowed to test.</p>
      </form>
      <SsoButtons providers={session?.sso ?? []} />
      <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
    </AuthLayout>
  )
}
