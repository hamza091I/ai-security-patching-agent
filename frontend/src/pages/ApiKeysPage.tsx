import { FormEvent, useState } from 'react'
import { Empty, ErrorNote, PageHead, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { CopyBox } from '../components/ui/CopyBox'
import { Field } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { useCreateKey, useKeyAction, useKeys } from '../data/workspace'

export default function ApiKeysPage() {
  const { data, isPending, error } = useKeys()
  const create = useCreateKey()
  const action = useKeyAction()
  const [name, setName] = useState('')
  const [shown, setShown] = useState<string | null>(null)
  const submit = (e: FormEvent) => {
    e.preventDefault()
    create.mutate(name, { onSuccess: (r) => { setShown(r.api_key.token ?? null); setName('') } })
  }
  return (
    <div className="page">
      <PageHead title="API keys" intro="Use a key in CI to scan on every build: send it as Authorization: Bearer <key>. Keys can scan and read, never manage the workspace." />
      <form className="panel" onSubmit={submit}>
        <h2>Create a key</h2>
        <div className="invite-row" style={{ gridTemplateColumns: '1fr auto', alignItems: 'end' }}>
          <Field label="What is it for?" value={name} onChange={(e) => setName(e.target.value)} placeholder="GitHub Actions" required minLength={2} maxLength={100} />
          <Button type="submit" variant="primary" loading={create.isPending} loadingText="Creating">Create key</Button>
        </div>
        <ErrorNote error={create.error} />
      </form>
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} /> : !data?.items.length ? <Empty title="No keys yet">Create one above when you're ready to add Tarmeem to CI.</Empty> : (
        <div className="table-wrap"><table className="table">
          <thead><tr><th>Name</th><th>Key starts with</th><th>Last used</th><th>Status</th><th /></tr></thead>
          <tbody>{data.items.map((k) => (
            <tr key={k.prefix}>
              <td>{k.name}</td><td><code>{k.prefix}...</code></td>
              <td className="muted">{k.last_used_at ? timeAgo(k.last_used_at) : 'never'}</td>
              <td>{k.revoked ? <span className="badge">revoked</span> : <span className="badge badge-ok">active</span>}</td>
              <td>{!k.revoked && <div className="row">
                <Button size="sm" onClick={() => action.mutate({ prefix: k.prefix, action: 'rotate' }, { onSuccess: (r) => setShown(r.api_key?.token ?? null) })}>Rotate</Button>
                <Button size="sm" variant="danger" onClick={() => confirm(`Revoke "${k.name}"? Anything using it stops working.`) && action.mutate({ prefix: k.prefix, action: 'revoke' })}>Revoke</Button>
              </div>}</td>
            </tr>))}
          </tbody>
        </table></div>
      )}
      {shown && (
        <Modal title="Copy your new key" onClose={() => setShown(null)}>
          <p className="muted small">This is the only time you'll see it. Store it in your CI secrets.</p>
          <CopyBox value={shown} />
          <Button variant="primary" onClick={() => setShown(null)}>I saved it</Button>
        </Modal>
      )}
    </div>
  )
}
