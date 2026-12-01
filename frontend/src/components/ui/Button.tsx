import { ButtonHTMLAttributes } from 'react'
import { LoaderCircle } from 'lucide-react'

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
  size?: 'md' | 'sm'
  wide?: boolean
  loading?: boolean
  loadingText?: string
}

/** A button that locks itself while its action runs, so nobody can press it twice. */
export function Button({ variant = 'secondary', size = 'md', wide, loading, loadingText, children, disabled, className = '', ...rest }: Props) {
  const classes = ['btn', variant !== 'secondary' && `btn-${variant}`, size === 'sm' && 'btn-sm', wide && 'btn-wide', className].filter(Boolean).join(' ')
  return (
    <button className={classes} disabled={disabled || loading} aria-busy={loading || undefined} {...rest}>
      {loading ? <><LoaderCircle size={18} className="spin" aria-hidden /> {loadingText ?? children}</> : children}
    </button>
  )
}
