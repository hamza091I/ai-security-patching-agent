import { KeyboardEvent, useEffect, useId, useRef, useState } from 'react'
import { Check, ChevronDown } from 'lucide-react'

export type Option = { value: string; label: string; color?: string; note?: string }

/** Accessible custom select (listbox) with keyboard support and coloured markers. */
export function Select({ label, value, options, onChange }: { label: string; value: string; options: Option[]; onChange: (v: string) => void }) {
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(Math.max(0, options.findIndex((o) => o.value === value)))
  const root = useRef<HTMLDivElement>(null)
  const id = useId()
  const current = options.find((o) => o.value === value) ?? options[0]

  useEffect(() => {
    const close = (e: MouseEvent) => !root.current?.contains(e.target as Node) && setOpen(false)
    document.addEventListener('mousedown', close)
    return () => document.removeEventListener('mousedown', close)
  }, [])

  const choose = (index: number) => { onChange(options[index].value); setOpen(false) }
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setOpen(true); setActive((i) => Math.min(options.length - 1, i + 1)) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive((i) => Math.max(0, i - 1)) }
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open ? choose(active) : setOpen(true) }
    else if (e.key === 'Escape') setOpen(false)
  }

  return (
    <div className="field select" ref={root}>
      <span id={`${id}-label`}>{label}</span>
      <button type="button" className="select-trigger" aria-haspopup="listbox" aria-expanded={open}
        aria-labelledby={`${id}-label`} onClick={() => setOpen((o) => !o)} onKeyDown={onKey}>
        {current.color && <i className="lang-dot" style={{ background: current.color }} />}
        <span style={{ flex: 1 }}>{current.label}</span>
        <ChevronDown size={16} aria-hidden />
      </button>
      {open && (
        <ul className="select-menu" role="listbox" aria-labelledby={`${id}-label`}>
          {options.map((option, index) => (
            <li key={option.value} role="option" aria-selected={option.value === value}
              className={`select-option ${index === active ? 'active' : ''}`}
              onMouseEnter={() => setActive(index)} onMouseDown={(e) => { e.preventDefault(); choose(index) }}>
              {option.color && <i className="lang-dot" style={{ background: option.color }} />}
              {option.label}
              {option.note && <small>{option.note}</small>}
              {option.value === value && <Check size={15} aria-hidden />}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
