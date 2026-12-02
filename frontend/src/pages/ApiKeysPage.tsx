import { FormEvent, useState } from 'react'
import { Empty, ErrorNote, PageHead, SkeletonRows, timeAgo } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { CopyBox } from '../components/ui/CopyBox'
import { Field } from '../components/ui/Field'
import { Modal } from '../components/ui/Modal'
import { useCreateKey, useKeyAction, useKeys } from '../data/workspace'
import { useT } from '../i18n/I18nProvider'

export default function ApiKeysPage() {
  const { data, isPending, error } = useKeys()
  const create = useCreateKey()
  const action = useKeyAction()
  const [name, setName] = useState('')
  const [shown, setShown] = useState<string | null>(null)
  const { t } = useT()
  const submit = (e: FormEvent) => {
    e.preventDefault()
    create.mutate(name, { onSuccess: (r) => { setShown(r.api_key.token ?? null); setName('') } })
  }
  return (
    <div className="page">
      <PageHead title={t('API keys')} intro={t('Use a key in CI to scan on every build: send it as Authorization: Bearer <key>. Keys can scan and read, never manage the workspace.')} />
      <form className="panel" onSubmit={submit}>
        <h2>{t('Create a key')}</h2>
        <div className="invite-row" style={{ gridTemplateColumns: '1fr auto', alignItems: 'end' }}>
          <Field label={t('What is it for?')} value={name} onChange={(e) => setName(e.target.value)} placeholder="GitHub Actions" required minLength={2} maxLength={100} />
          <Button type="submit" variant="primary" loading={create.isPending} loadingText={t('Creating')}>{t('Create key')}</Button>
        </div>
        <ErrorNote error={create.error} />
      </form>
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={3} /> : !data?.items.length ? <Empty title={t('No keys yet')}>{t("Create one above when you're ready to add Tarmeem to CI.")}</Empty> : (
        <div className="table-wrap"><table className="table">
          <thead><tr><th>{t('Name')}</th><th>{t('Key starts with')}</th><th>{t('Last used')}</th><th>{t('Status')}</th><th /></tr></thead>
          <tbody>{data.items.map((k) => (
            <tr key={k.prefix}>
              <td>{k.name}</td><td><code dir="ltr">{k.prefix}...</code></td>
              <td className="muted">{k.last_used_at ? timeAgo(k.last_used_at) : t('never')}</td>
              <td>{k.revoked ? <span className="badge">{t('revoked')}</span> : <span className="badge badge-ok">{t('active')}</span>}</td>
              <td>{!k.revoked && <div className="row">
                <Button size="sm" onClick={() => action.mutate({ prefix: k.prefix, action: 'rotate' }, { onSuccess: (r) => setShown(r.api_key?.token ?? null) })}>{t('Rotate')}</Button>
                <Button size="sm" variant="danger" onClick={() => confirm(t('Revoke "{name}"? Anything using it stops working.', { name: k.name })) && action.mutate({ prefix: k.prefix, action: 'revoke' })}>{t('Revoke')}</Button>
              </div>}</td>
            </tr>))}
          </tbody>
        </table></div>
      )}
      {shown && (
        <Modal title={t('Copy your new key')} onClose={() => setShown(null)}>
          <p className="muted small">{t("This is the only time you'll see it. Store it in your CI secrets.")}</p>
          <CopyBox value={shown} />
          <Button variant="primary" onClick={() => setShown(null)}>{t('I saved it')}</Button>
        </Modal>
      )}
    </div>
  )
}
