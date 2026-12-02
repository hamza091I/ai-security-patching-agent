import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { PublicLayout } from '../components/layout/PublicLayout'
import { verifyEmail } from '../data/account'
import { useSession } from '../data/session'
import { useT } from '../i18n/I18nProvider'

/** Opened from the link in the confirmation email. */
export default function VerifyEmailPage() {
  const { t } = useT()
  const [params] = useSearchParams()
  const client = useQueryClient()
  const { data } = useSession()
  const [state, setState] = useState<'checking' | 'ok' | 'bad'>('checking')
  const once = useRef(false)

  useEffect(() => {
    if (once.current) return
    once.current = true  // a token works once; don't send it twice in dev double-render
    verifyEmail(params.get('token') ?? '').then(
      () => { setState('ok'); client.invalidateQueries({ queryKey: ['session'] }) },
      () => setState('bad'))
  }, [params, client])

  const next = !data?.authenticated ? '/login' : data.needs_onboarding ? '/onboarding' : '/app'
  return (
    <PublicLayout>
      <section className="stack" style={{ maxWidth: 520 }}>
        <h1>{state === 'ok' ? t('Email confirmed') : state === 'bad' ? t('This link expired') : t('Confirming your email')}</h1>
        <p className="muted">{state === 'ok' ? t('Thanks. Your account is ready.') : state === 'bad' ? t('Sign in and we will send you a new link.') : t('One moment.')}</p>
        {state !== 'checking' && <div><Link className="btn btn-primary" to={state === 'ok' ? next : '/check-email'}>{state === 'ok' ? t('Continue') : t('Get a new link')}</Link></div>}
      </section>
    </PublicLayout>
  )
}
