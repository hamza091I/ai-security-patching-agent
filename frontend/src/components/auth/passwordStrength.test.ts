import { describe, expect, it } from 'vitest'
import { passwordStrength } from './passwordStrength'

describe('passwordStrength', () => {
  it('calls short or common passwords weak', () => {
    expect(passwordStrength('abc').score).toBeLessThanOrEqual(1)
    expect(passwordStrength('password1234').score).toBeLessThanOrEqual(2)
  })
  it('rewards long mixed passwords', () => {
    expect(passwordStrength('Correct-Horse-42!battery').score).toBeGreaterThanOrEqual(3)
  })
  it('warns when the email name is inside the password', () => {
    expect(passwordStrength('Sara-Strong-2026!', 'sara@gmail.com').tips).toContain("Don't include your email name")
  })
})
