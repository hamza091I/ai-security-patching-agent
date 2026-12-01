import { KeyboardEvent, useState } from 'react'

/** Tracks Caps Lock while the user types in a field. */
export function useCapsLock() {
  const [on, setOn] = useState(false)
  const check = (event: KeyboardEvent) => setOn(event.getModifierState?.('CapsLock') ?? false)
  return { capsOn: on, onKeyDown: check, onKeyUp: check, clear: () => setOn(false) }
}
