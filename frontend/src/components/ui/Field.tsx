import { InputHTMLAttributes, ReactNode, useId } from 'react'

type Props = InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: ReactNode; error?: string }

export function Field({ label, hint, error, id, ...input }: Props) {
  const autoId = useId()
  const fieldId = id ?? autoId
  return (
    <label className="field" htmlFor={fieldId}>
      <span>{label}</span>
      <input id={fieldId} className="input" aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${fieldId}-error` : hint ? `${fieldId}-hint` : undefined} {...input} />
      {error ? <small id={`${fieldId}-error`} className="field-error" role="alert">{error}</small>
        : hint ? <small id={`${fieldId}-hint`} className="field-hint">{hint}</small> : null}
    </label>
  )
}
