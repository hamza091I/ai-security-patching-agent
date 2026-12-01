import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { PublicLayout } from '../components/layout/PublicLayout'
import { verifyEmail } from '../data/account'

export default function VerifyEmailPage() {
  const [params] = useSearchParams()
  const [state, setState] = useState<'checking' | 'ok' | 'bad'>('checking')
  useEffect(() => { verifyEmail(params.get('token') ?? '').then(() => setState('ok'), () => setState('bad')) }, [params])
  return (
    <PublicLayout>
      <section className="stack" style={{ maxWidth: 520 }}>
        <h1>{state === 'ok' ? 'Email confirmed' : state === 'bad' ? 'This link expired' : 'Confirming your email'}</h1>
        <p className="muted">{state === 'ok' ? 'Thanks. Your account is fully set up.' : state === 'bad' ? 'Sign in and request a new confirmation email from Settings.' : 'One moment.'}</p>
        {state !== 'checking' && <Link className="btn btn-primary" to="/app">Go to workspace</Link>}
      </section>
    </PublicLayout>
  )
}
