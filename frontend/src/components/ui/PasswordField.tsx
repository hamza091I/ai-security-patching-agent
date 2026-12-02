import { InputHTMLAttributes, ReactNode, useId, useState } from 'react'
import { Eye, EyeOff, TriangleAlert } from 'lucide-react'
import { useCapsLock } from '../../hooks/useCapsLock'
import { useT } from '../../i18n/I18nProvider'

type Props = InputHTMLAttributes<HTMLInputElement> & { label: string; error?: string; below?: ReactNode }

/** Password input with a show/hide button and a Caps Lock warning. */
export function PasswordField({ label, error, below, ...input }: Props) {
  const id = useId()
  const [visible, setVisible] = useState(false)
  const caps = useCapsLock()
  const { t } = useT()
  return (
    <div className="field">
      <label htmlFor={id}><span>{label}</span></label>
      <div className="input-wrap">
        <input id={id} className="input" dir="ltr" type={visible ? 'text' : 'password'} aria-invalid={error ? true : undefined}
          onKeyDown={caps.onKeyDown} onKeyUp={caps.onKeyUp} onBlur={caps.clear} {...input} />
        <button type="button" className="input-icon-btn" onClick={() => setVisible((v) => !v)}
          aria-label={visible ? t('Hide password') : t('Show password')} aria-pressed={visible}>
          {visible ? <EyeOff size={18} /> : <Eye size={18} />}
        </button>
      </div>
      {caps.capsOn && <small className="caps-warning" role="status"><TriangleAlert size={14} /> {t('Caps Lock is on')}</small>}
      {error && <small className="field-error" role="alert">{error}</small>}
      {below}
    </div>
  )
}
