import { FormEvent, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { PasswordStrength } from '../components/auth/PasswordStrength'
import { PageHead } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { CopyBox } from '../components/ui/CopyBox'
import { Field } from '../components/ui/Field'
import { PasswordField } from '../components/ui/PasswordField'
import { useToast } from '../components/ui/Toast'
import { changePassword, confirmTwoFactor, deleteAccount, disableTwoFactor, startTwoFactor } from '../data/account'
import { useSession } from '../data/session'
import { useT } from '../i18n/I18nProvider'

export default function SettingsPage() {
  const { data } = useSession()
  const client = useQueryClient()
  const toast = useToast()
  const { t } = useT()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [busy, setBusy] = useState('')
  const [setup, setSetup] = useState<{ secret: string; qr: string } | null>(null)
  const [code, setCode] = useState('')
  const [backup, setBackup] = useState<string[]>([])

  const run = async (name: string, work: () => Promise<void>) => {
    setBusy(name)
    try { await work() } catch (e) { toast(t((e as Error).message), 'error') } finally { setBusy('') }
  }
  const savePassword = (e: FormEvent) => { e.preventDefault(); run('password', async () => { await changePassword(current, next); setCurrent(''); setNext(''); toast(t('Password changed. Other devices were signed out.')) }) }
  const confirm2fa = (e: FormEvent) => { e.preventDefault(); run('2fa', async () => { setBackup((await confirmTwoFactor(code)).backup_codes); setSetup(null); setCode(''); client.invalidateQueries({ queryKey: ['session'] }) }) }

  return (
    <div className="page" style={{ maxWidth: 760 }}>
      <PageHead title={t('Settings')} intro={data?.user?.email} />
      <section className="panel">
        <h2>{t('Two-factor sign-in')}</h2>
        <p className="muted small">{t('Ask for a code from your phone each time you sign in. Stops anyone who only has your password.')}</p>
        {backup.length > 0 && (<div className="stack"><div className="alert alert-ok">{t('Two-factor is on. Save these backup codes somewhere safe; each works once.')}</div><CopyBox value={backup.join('  ')} /></div>)}
        {data?.user?.two_factor && !backup.length ? (
          <form className="row" onSubmit={(e) => { e.preventDefault(); run('2fa-off', async () => { await disableTwoFactor(code); setCode(''); client.invalidateQueries({ queryKey: ['session'] }); toast(t('Two-factor turned off.')) }) }}>
            <span className="badge badge-ok">{t('On')}</span>
            <input className="input" style={{ width: 160 }} inputMode="numeric" dir="ltr" placeholder={t('Current code')} aria-label={t('Current code')} value={code} onChange={(e) => setCode(e.target.value)} required />
            <Button type="submit" variant="danger" loading={busy === '2fa-off'}>{t('Turn off')}</Button>
          </form>
        ) : setup ? (
          <form className="stack" onSubmit={confirm2fa}>
            <div className="row" style={{ alignItems: 'flex-start' }}>
              <img className="qr" src={setup.qr} alt={t('QR code for your authenticator app')} />
              <div className="stack small"><p>{t('1. Scan this with Google Authenticator, 1Password or Authy.')}</p><p>{t('2. Or type this key by hand:')}</p><CopyBox value={setup.secret} /></div>
            </div>
            <Field label={t('6-digit code from the app')} dir="ltr" inputMode="numeric" autoComplete="one-time-code" placeholder="123456" value={code} onChange={(e) => setCode(e.target.value)} required maxLength={6} />
            <div><Button type="submit" variant="primary" loading={busy === '2fa'} loadingText={t('Checking')}>{t('Turn on two-factor')}</Button></div>
          </form>
        ) : !data?.user?.two_factor && <div><Button loading={busy === 'setup'} onClick={() => run('setup', async () => setSetup(await startTwoFactor()))}>{t('Set up two-factor')}</Button></div>}
      </section>

      {data?.user?.has_password && (
        <form className="panel" onSubmit={savePassword}>
          <h2>{t('Change password')}</h2>
          <PasswordField label={t('Current password')} autoComplete="current-password" value={current} onChange={(e) => setCurrent(e.target.value)} required />
          <PasswordField label={t('New password')} autoComplete="new-password" value={next} onChange={(e) => setNext(e.target.value)} required minLength={12} below={<PasswordStrength password={next} email={data.user.email} />} />
          <div><Button type="submit" loading={busy === 'password'} loadingText={t('Saving')}>{t('Change password')}</Button></div>
        </form>
      )}

      <section className="panel">
        <h2>{t('Your data')}</h2>
        <p className="muted small">{t('Download everything we hold about you, or delete your account. Deleting is permanent.')}</p>
        <div className="row">
          <a className="btn" href="/api/v1/me/data/">{t('Download my data')}</a>
          <Button variant="danger" loading={busy === 'delete'} onClick={() => {
            const password = data?.user?.has_password ? prompt(t('Type your password to delete your account for good.')) : ''
            if (password !== null) run('delete', async () => { await deleteAccount(password); window.location.assign('/signup') })
          }}>{t('Delete my account')}</Button>
        </div>
      </section>
    </div>
  )
}
