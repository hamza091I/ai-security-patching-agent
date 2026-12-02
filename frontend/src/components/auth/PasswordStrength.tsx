import { passwordStrength } from './passwordStrength'
import { useT } from '../../i18n/I18nProvider'

const COLORS = ['var(--sev-critical)', 'var(--sev-critical)', 'var(--sev-medium)', 'var(--ok)', 'var(--ok)']

export function PasswordStrength({ password, email }: { password: string; email: string }) {
  const { t } = useT()
  if (!password) return <small className="field-hint">{t('At least 12 characters with a mix of letters, numbers or symbols.')}</small>
  const { score, label, tips } = passwordStrength(password, email)
  return (
    <div className="stack" style={{ gap: 6 }} aria-live="polite">
      <div className="row" style={{ gap: 4 }}>
        {[0, 1, 2, 3].map((i) => (
          <span key={i} style={{ flex: 1, height: 4, borderRadius: 4, background: i < score ? COLORS[score] : 'var(--steel-700)' }} />
        ))}
      </div>
      <small className="field-hint">{t(label)}{tips.length ? `: ${t(tips[0])}` : ` ${t('Nice.')}`}</small>
    </div>
  )
}
