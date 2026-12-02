import { FormEvent, useState } from 'react'
import { useSearchParams } from 'react-router'
import { Empty, ErrorNote, PageHead, SkeletonRows } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { CopyBox } from '../components/ui/CopyBox'
import { Field } from '../components/ui/Field'
import { useToast } from '../components/ui/Toast'
import { useCan } from '../data/session'
import { startOAuth, useAddIntegration, useIntegrations, useSync } from '../data/workspace'
import { useT } from '../i18n/I18nProvider'
import { tk } from '../i18n/translate'

const DONE = tk('Done.')
const RESULT_TEXT: Record<string, string> = { connected: tk('Repository connected.'), denied: tk('Access was not granted on the provider side.'), expired: tk('That connection link expired. Try again.'), failed: tk("The provider didn't accept the connection. Try again.") }

export default function IntegrationsPage() {
  const [params] = useSearchParams()
  const { data, isPending, error } = useIntegrations()
  const add = useAddIntegration()
  const sync = useSync()
  const isAdmin = useCan('ADMIN')
  const toast = useToast()
  const { t } = useT()
  const [provider, setProvider] = useState('GITHUB')
  const [url, setUrl] = useState('')
  const [branch, setBranch] = useState('main')
  const result = params.get('result')

  const submit = (e: FormEvent) => {
    e.preventDefault()
    add.mutate({ provider, repository_url: url, default_branch: branch }, { onSuccess: () => { setUrl(''); toast(t('Repository added. Connect it to start scanning.')) } })
  }
  const connect = async (id: number) => {
    try { window.location.assign((await startOAuth(id)).authorization_url) } catch (e) { toast(t((e as Error).message), 'error') }
  }

  return (
    <div className="page">
      <PageHead title={t('Repositories')} intro={t('Connect GitHub or GitLab. Pushes and pull requests get scanned automatically and results come back as PR comments.')} />
      {result && <div className={`alert ${result === 'connected' ? 'alert-ok' : 'alert-error'}`} role="status">{t(RESULT_TEXT[result] || DONE)}</div>}
      {isAdmin && (
        <form className="panel" onSubmit={submit}>
          <h2>{t('Add a repository')}</h2>
          <div className="grid-2">
            <label className="field"><span>{t('Provider')}</span>
              <select className="input" value={provider} onChange={(e) => setProvider(e.target.value)}><option value="GITHUB">GitHub</option><option value="GITLAB">GitLab</option></select>
            </label>
            <Field label={t('Repository link')} dir="ltr" type="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://github.com/acme/payments" required />
            <Field label={t('Main branch')} dir="ltr" value={branch} onChange={(e) => setBranch(e.target.value)} placeholder="main" required pattern="[\w./-]+" />
          </div>
          <ErrorNote error={add.error} />
          <div><Button type="submit" variant="primary" loading={add.isPending} loadingText={t('Adding')}>{t('Add repository')}</Button></div>
        </form>
      )}
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} height={90} /> : !data?.items.length ? <Empty title={t('No repositories yet')}>{t('Add one above to scan every push.')}</Empty> :
        data.items.map((item) => (
          <article key={item.id} className="panel">
            <div className="spread">
              <div><h3 dir="ltr">{item.repository_url.replace('https://', '')}</h3><p className="small muted">{t('{provider}, branch {branch}, {count} deliveries', { provider: item.provider === 'GITHUB' ? 'GitHub' : 'GitLab', branch: item.default_branch, count: item.events_count })}{item.last_event_status ? t(', last {status}', { status: item.last_event_status.toLowerCase() }) : ''}</p></div>
              <span className={`badge ${item.status === 'ACTIVE' ? 'badge-ok' : 'sev-medium'}`}>{item.status === 'ACTIVE' ? t('Connected') : t('Not connected')}</span>
            </div>
            <div className="field"><span>{t("Webhook address (paste into the provider's webhook settings)")}</span><CopyBox value={item.webhook_url} /></div>
            <div className="row">
              {item.status !== 'ACTIVE' && isAdmin && <Button onClick={() => connect(item.id)}>{t('Connect {provider} account', { provider: item.provider === 'GITHUB' ? 'GitHub' : 'GitLab' })}</Button>}
              {item.status === 'ACTIVE' && <Button loading={sync.isPending && sync.variables === item.id} loadingText={t('Queuing')}
                onClick={() => sync.mutate(item.id, { onSuccess: (r: any) => toast(t('Queued {count} files for scanning.', { count: r.file_count })), onError: (e) => toast(t(e.message), 'error') })}>{t('Scan branch now')}</Button>}
            </div>
          </article>
        ))}
    </div>
  )
}
