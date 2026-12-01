import { useState } from 'react'
import { Check, Copy } from 'lucide-react'

export function CopyBox({ value }: { value: string }) {
  const [copied, setCopied] = useState(false)
  const copy = async () => { await navigator.clipboard.writeText(value); setCopied(true); window.setTimeout(() => setCopied(false), 1500) }
  return (
    <div className="copy-box">
      <span style={{ flex: 1 }}>{value}</span>
      <button className="btn btn-sm btn-ghost" onClick={copy} aria-label="Copy">{copied ? <Check size={15} /> : <Copy size={15} />}</button>
    </div>
  )
}
