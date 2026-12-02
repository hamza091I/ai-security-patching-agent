// Plain translation helpers (no React), so they also work in tests and utilities.
export type Lang = 'en' | 'ar'
export type Vars = Record<string, string | number>

let current: Lang = 'en'
export const currentLang = () => current
export const setCurrentLang = (lang: Lang) => { current = lang }

/** Swap {name} placeholders for values. */
export function fill(text: string, vars?: Vars) {
  return vars ? text.replace(/\{(\w+)\}/g, (_, key) => String(vars[key] ?? `{${key}}`)) : text
}

/** English text is the key. Arabic comes from the dictionary; anything missing falls back to English. */
export function translate(dictionary: Record<string, string>, lang: Lang, key: string, vars?: Vars) {
  return fill(lang === 'ar' ? dictionary[key] ?? key : key, vars)
}

export function guessLang(): Lang {
  try {
    const saved = localStorage.getItem('tarmeem-lang')
    if (saved === 'ar' || saved === 'en') return saved
  } catch { /* private mode: fall through */ }
  return navigator.language?.toLowerCase().startsWith('ar') ? 'ar' : 'en'
}

export function saveLang(lang: Lang) {
  try { localStorage.setItem('tarmeem-lang', lang) } catch { /* not critical */ }
}

/** Marks English text that is stored in a list and translated later with t(). Returns it unchanged. */
export const tk = (text: string) => text
