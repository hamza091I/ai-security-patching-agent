// A quick, local estimate of password strength. The server has the final say.
const COMMON = ['password', '123456', 'qwerty', 'letmein', 'admin', 'welcome', 'iloveyou', 'monkey', 'dragon', 'tarmeem']

export type Strength = { score: 0 | 1 | 2 | 3 | 4; label: string; tips: string[] }

export function passwordStrength(password: string, email = ''): Strength {
  const tips: string[] = []
  if (password.length < 12) tips.push('Use at least 12 characters')
  const kinds = [/[a-z]/, /[A-Z]/, /\d/, /[^A-Za-z0-9]/].filter((r) => r.test(password)).length
  if (kinds < 3) tips.push('Mix upper and lower case, numbers or symbols')
  const lower = password.toLowerCase()
  const name = email.split('@')[0].toLowerCase()
  if (COMMON.some((w) => lower.includes(w))) tips.push('Avoid common words like "password"')
  if (name.length > 2 && lower.includes(name)) tips.push("Don't include your email name")
  if (/(.)\1{2,}/.test(password)) tips.push('Avoid repeating the same character')

  let score = 0
  if (password.length >= 8) score++
  if (password.length >= 12) score++
  if (password.length >= 16) score++
  if (kinds >= 3) score++
  score -= Math.min(2, tips.length - (password.length < 12 ? 1 : 0) - (kinds < 3 ? 1 : 0))
  const clamped = Math.max(0, Math.min(4, password ? score : 0)) as Strength['score']
  const labels = ['Too weak', 'Weak', 'Okay', 'Strong', 'Very strong']
  return { score: tips.length && clamped > 2 ? 2 : clamped, label: labels[tips.length && clamped > 2 ? 2 : clamped], tips }
}
