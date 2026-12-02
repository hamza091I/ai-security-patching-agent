import { FormEvent, useState } from 'react'
import { Trash2 } from 'lucide-react'
import { Empty, ErrorNote, PageHead, SkeletonRows } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { useToast } from '../components/ui/Toast'
import { useCan } from '../data/session'
import { useCreateProject, useDeleteProject, useProjects } from '../data/workspace'
import { useT } from '../i18n/I18nProvider'

export default function ProjectsPage() {
  const { data, isPending, error } = useProjects()
  const create = useCreateProject()
  const remove = useDeleteProject()
  const canCreate = useCan('DEVELOPER')
  const canDelete = useCan('ADMIN')
  const toast = useToast()
  const { t } = useT()
  const [name, setName] = useState('')
  const [url, setUrl] = useState('')
  const submit = (e: FormEvent) => {
    e.preventDefault()
    create.mutate({ name, repository_url: url }, { onSuccess: () => { setName(''); setUrl(''); toast(t('Project created.')) } })
  }
  return (
    <div className="page">
      <PageHead title={t('Projects')} intro={t('Group scans by app or repository so trends and findings stay organised.')} />
      {canCreate && (
        <form className="panel" onSubmit={submit}>
          <h2>{t('New project')}</h2>
          <div className="grid-2">
            <Field label={t('Name')} value={name} onChange={(e) => setName(e.target.value)} placeholder={t('Payments API')} required minLength={2} />
            <Field label={t('Repository link (optional)')} dir="ltr" type="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://github.com/acme/payments" />
          </div>
          <ErrorNote error={create.error} />
          <div><Button type="submit" variant="primary" loading={create.isPending} loadingText={t('Creating')}>{t('Create project')}</Button></div>
        </form>
      )}
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={4} /> : !data?.items.length ? <Empty title={t('No projects yet')}>{t("Create one above, or connect a repository and we'll make one for you.")}</Empty> : (
        <div className="table-wrap"><table className="table">
          <thead><tr><th>{t('Name')}</th><th>{t('Repository')}</th><th>{t('Scans')}</th><th>{t('Open findings')}</th><th /></tr></thead>
          <tbody>{data.items.map((p) => (
            <tr key={p.id}>
              <td><strong>{p.name}</strong></td>
              <td className="muted">{p.repository_url ? <a href={p.repository_url} target="_blank" rel="noreferrer noopener">{p.repository_url.replace('https://', '')}</a> : t('none')}</td>
              <td>{p.scan_count}</td><td>{p.open_findings}</td>
              <td>{canDelete && <Button size="sm" variant="ghost" aria-label={t('Delete {name}', { name: p.name })} onClick={() => confirm(t('Delete {name}? Its scans stay in history.', { name: p.name })) && remove.mutate(p.id)}><Trash2 size={15} /></Button>}</td>
            </tr>))}
          </tbody>
        </table></div>
      )}
    </div>
  )
}
