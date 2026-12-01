import { FormEvent, useState } from 'react'
import { useSearchParams } from 'react-router'
import { Empty, ErrorNote, PageHead, SkeletonRows } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { CopyBox } from '../components/ui/CopyBox'
import { Field } from '../components/ui/Field'
import { useToast } from '../components/ui/Toast'
import { useCan } from '../data/session'
import { startOAuth, useAddIntegration, useIntegrations, useSync } from '../data/workspace'

const RESULT_TEXT: Record<string, string> = { connected: 'Repository connected.', denied: 'Access was not granted on the provider side.', expired: 'That connection link expired. Try again.', failed: "The provider didn't accept the connection. Try again." }

export default function IntegrationsPage() {
  const [params] = useSearchParams()
  const { data, isPending, error } = useIntegrations()
  const add = useAddIntegration()
  const sync = useSync()
  const isAdmin = useCan('ADMIN')
  const toast = useToast()
  const [provider, setProvider] = useState('GITHUB')
  const [url, setUrl] = useState('')
  const [branch, setBranch] = useState('main')
  const result = params.get('result')

  const submit = (e: FormEvent) => {
    e.preventDefault()
    add.mutate({ provider, repository_url: url, default_branch: branch }, { onSuccess: () => { setUrl(''); toast('Repository added. Connect it to start scanning.') } })
  }
  const connect = async (id: number) => {
    try { window.location.assign((await startOAuth(id)).authorization_url) } catch (e) { toast((e as Error).message, 'error') }
  }

  return (
    <div className="page">
      <PageHead title="Repositories" intro="Connect GitHub or GitLab. Pushes and pull requests get scanned automatically and results come back as PR comments." />
      {result && <div className={`alert ${result === 'connected' ? 'alert-ok' : 'alert-error'}`} role="status">{RESULT_TEXT[result] ?? 'Done.'}</div>}
      {isAdmin && (
        <form className="panel" onSubmit={submit}>
          <h2>Add a repository</h2>
          <div className="grid-2">
            <label className="field"><span>Provider</span>
              <select className="input" value={provider} onChange={(e) => setProvider(e.target.value)}><option value="GITHUB">GitHub</option><option value="GITLAB">GitLab</option></select>
            </label>
            <Field label="Repository link" type="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://github.com/acme/payments" required />
            <Field label="Main branch" value={branch} onChange={(e) => setBranch(e.target.value)} placeholder="main" required pattern="[\w./-]+" />
          </div>
          <ErrorNote error={add.error} />
          <div><Button type="submit" variant="primary" loading={add.isPending} loadingText="Adding">Add repository</Button></div>
        </form>
      )}
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} height={90} /> : !data?.items.length ? <Empty title="No repositories yet">Add one above to scan every push.</Empty> :
        data.items.map((item) => (
          <article key={item.id} className="panel">
            <div className="spread">
              <div><h3>{item.repository_url.replace('https://', '')}</h3><p className="small muted">{item.provider.toLowerCase()}, branch {item.default_branch}, {item.events_count} deliveries{item.last_event_status ? `, last ${item.last_event_status.toLowerCase()}` : ''}</p></div>
              <span className={`badge ${item.status === 'ACTIVE' ? 'badge-ok' : 'sev-medium'}`}>{item.status === 'ACTIVE' ? 'Connected' : 'Not connected'}</span>
            </div>
            <div className="field"><span>Webhook address (paste into the provider's webhook settings)</span><CopyBox value={item.webhook_url} /></div>
            <div className="row">
              {item.status !== 'ACTIVE' && isAdmin && <Button onClick={() => connect(item.id)}>Connect {item.provider === 'GITHUB' ? 'GitHub' : 'GitLab'} account</Button>}
              {item.status === 'ACTIVE' && <Button loading={sync.isPending && sync.variables === item.id} loadingText="Queuing"
                onClick={() => sync.mutate(item.id, { onSuccess: (r: any) => toast(`Queued ${r.file_count} files for scanning.`), onError: (e) => toast(e.message, 'error') })}>Scan branch now</Button>}
            </div>
          </article>
        ))}
    </div>
  )
}
