import { useEffect, useState } from 'react'

/** Returns `value`, but only after it has stopped changing for `ms` milliseconds. */
export function useDebounce<T>(value: T, ms = 300): T {
  const [settled, setSettled] = useState(value)
  useEffect(() => {
    const timer = window.setTimeout(() => setSettled(value), ms)
    return () => window.clearTimeout(timer)
  }, [value, ms])
  return settled
}
