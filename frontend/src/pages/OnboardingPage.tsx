import { FormEvent, useState } from 'react'
import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { Plus, ShieldCheck, Trash2 } from 'lucide-react'
import { BrandMark } from '../components/BrandMark'
import { PixelHorizon } from '../components/visual/PixelHorizon'
import { Button } from '../components/ui/Button'
import { Field } from '../components/ui/Field'
import { ApiError } from '../data/api'
import { useSession } from '../data/session'
import { createWorkspace } from '../data/workspace'

const ROLES = [
  { value: 'ADMIN', label: 'Admin', note: 'Manages people, keys and repositories' },
  { value: 'DEVELOPER', label: 'Developer', note: 'Scans code and triages findings' },
  { value: 'VIEWER', label: 'Viewer', note: 'Reads results only' },
]

/** Two steps: name the workspace, then invite people (optional). */
export default function OnboardingPage() {
  const navigate = useNavigate()
  const client = useQueryClient()
  const { data } = useSession()
  const [step, setStep] = useState(1)
  const [name, setName] = useState('')
  const [invites, setInvites] = useState([{ email: '', role: 'DEVELOPER' }])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const update = (i: number, key: 'email' | 'role', value: string) => setInvites((rows) => rows.map((r, j) => (j === i ? { ...r, [key]: value } : r)))

  const finish = async (event?: FormEvent) => {
    event?.preventDefault()
    setBusy(true); setError('')
    try {
      await createWorkspace({ name: name.trim(), invites: invites.filter((r) => r.email.trim()) })
      await client.invalidateQueries({ queryKey: ['session'] })
      navigate('/welcome', { replace: true })
    } catch (e) {
      setError((e as ApiError).message)
      setBusy(false)
    }
  }

  return (
    <div className="auth">
      <PixelHorizon />
      <header className="auth-nav"><BrandMark to="/onboarding" /><span className="muted small" style={{ marginLeft: 'auto' }}>{data?.user?.email}</span></header>
      <main id="main" className="onboarding">
        <div className="stack auth-card glass">
          <div className="steps" aria-label={`Step ${step} of 2`}><span className="done" /><span className={step === 2 ? 'done' : ''} /></div>
          {error && <div className="alert alert-error" role="alert">{error}</div>}
          {step === 1 ? (
            <form className="stack" onSubmit={(e) => { e.preventDefault(); if (name.trim().length >= 2) setStep(2) }}>
              <h1>Name your workspace</h1>
              <p className="muted">Usually your company or team. Everyone you invite will see this name.</p>
              <Field label="Workspace name" value={name} onChange={(e) => setName(e.target.value)} placeholder="Acme Security" required minLength={2} maxLength={80} autoFocus
                hint={name ? `Your workspace address will start with ${name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}` : undefined} />
              <Button type="submit" variant="primary" wide disabled={name.trim().length < 2}>Continue</Button>
            </form>
          ) : (
            <form className="stack" onSubmit={finish}>
              <h1>Invite your team</h1>
              <div className="role-note"><ShieldCheck size={22} aria-hidden /><div><strong>You're the owner of {name}.</strong><p className="muted small">Owners can do everything, including billing and deleting the workspace. Pick a role for each person below.</p></div></div>
              {invites.map((row, i) => (
                <div className="invite-row" key={i}>
                  <input className="input" type="email" placeholder="teammate@company.com" aria-label={`Teammate ${i + 1} email`} value={row.email} onChange={(e) => update(i, 'email', e.target.value)} />
                  <select className="input" aria-label={`Teammate ${i + 1} role`} value={row.role} onChange={(e) => update(i, 'role', e.target.value)}>
                    {ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
                  </select>
                  <button type="button" className="btn btn-ghost" aria-label="Remove row" onClick={() => setInvites((rows) => rows.filter((_, j) => j !== i))} disabled={invites.length === 1}><Trash2 size={16} /></button>
                </div>
              ))}
              <div><Button type="button" size="sm" onClick={() => setInvites((rows) => [...rows, { email: '', role: 'DEVELOPER' }])} disabled={invites.length >= 20}><Plus size={15} /> Add another</Button></div>
              <ul className="small muted" style={{ margin: 0, paddingLeft: 18 }}>{ROLES.map((r) => <li key={r.value}><strong>{r.label}</strong>: {r.note}</li>)}</ul>
              <Button type="submit" variant="primary" wide loading={busy} loadingText="Creating workspace">Create workspace</Button>
              <div className="row"><Button type="button" variant="ghost" onClick={() => setStep(1)}>Back</Button>
                <Button type="button" variant="ghost" onClick={() => { setInvites([{ email: '', role: 'DEVELOPER' }]); finish() }} disabled={busy}>Skip invites for now</Button></div>
            </form>
          )}
        </div>
      </main>
    </div>
  )
}
