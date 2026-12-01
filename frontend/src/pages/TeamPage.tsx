import { FormEvent, useState } from 'react'
import { Empty, ErrorNote, PageHead, SkeletonRows } from '../components/ui/Bits'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { useToast } from '../components/ui/Toast'
import { useCan, useSession } from '../data/session'
import { useChangeRole, useInvite, useRemoveMember, useTeam } from '../data/workspace'

const ROLES = ['ADMIN', 'DEVELOPER', 'VIEWER']

export default function TeamPage() {
  const { data, isPending, error } = useTeam()
  const { data: session } = useSession()
  const invite = useInvite()
  const changeRole = useChangeRole()
  const remove = useRemoveMember()
  const isAdmin = useCan('ADMIN')
  const toast = useToast()
  const [email, setEmail] = useState('')
  const [role, setRole] = useState('DEVELOPER')
  const submit = (e: FormEvent) => {
    e.preventDefault()
    invite.mutate({ email, role }, { onSuccess: () => { setEmail(''); toast(`Invite sent to ${email}.`) } })
  }
  return (
    <div className="page">
      <PageHead title="Team" intro="Owners and admins manage people. Developers scan and fix. Viewers read." />
      {isAdmin && (
        <form className="panel" onSubmit={submit}>
          <h2>Invite someone</h2>
          <div className="invite-row" style={{ alignItems: 'end' }}>
            <Field label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="teammate@company.com" required />
            <label className="field"><span>Role</span><select className="input" value={role} onChange={(e) => setRole(e.target.value)}>{ROLES.map((r) => <option key={r} value={r}>{r.toLowerCase()}</option>)}</select></label>
            <Button type="submit" variant="primary" loading={invite.isPending} loadingText="Sending">Send invite</Button>
          </div>
          <ErrorNote error={invite.error} />
        </form>
      )}
      <ErrorNote error={error} />
      {isPending ? <SkeletonRows rows={4} /> : (
        <>
          <div className="table-wrap"><table className="table">
            <thead><tr><th>Person</th><th>Role</th><th>Joined</th><th /></tr></thead>
            <tbody>{data!.items.map((m) => (
              <tr key={m.user_id}>
                <td><strong>{m.name || m.email}</strong><br /><small className="muted">{m.email}</small></td>
                <td>{isAdmin && m.role !== 'OWNER' && m.email !== session?.user?.email ? (
                  <select className="input" style={{ minHeight: 36, width: 150 }} aria-label={`Role for ${m.email}`} value={m.role}
                    onChange={(e) => changeRole.mutate({ id: m.user_id, role: e.target.value }, { onError: (err) => toast(err.message, 'error') })}>
                    {ROLES.map((r) => <option key={r} value={r}>{r.toLowerCase()}</option>)}
                  </select>) : <span className="badge">{m.role.toLowerCase()}</span>}</td>
                <td className="muted">{new Date(m.joined_at).toLocaleDateString()}</td>
                <td>{isAdmin && m.role !== 'OWNER' && m.email !== session?.user?.email &&
                  <Button size="sm" variant="ghost" onClick={() => confirm(`Remove ${m.email} from the workspace?`) && remove.mutate(m.user_id)}>Remove</Button>}</td>
              </tr>))}
            </tbody>
          </table></div>
          {data!.pending_invites.length > 0 ? (
            <section className="panel"><h2>Waiting to join</h2>
              {data!.pending_invites.map((i) => <div key={i.id} className="spread small"><span>{i.email}</span><span className="badge">{i.role.toLowerCase()}</span></div>)}
            </section>
          ) : data!.items.length === 1 && <Empty title="It's just you so far">Invite a teammate so findings get fixed faster.</Empty>}
        </>
      )}
    </div>
  )
}
