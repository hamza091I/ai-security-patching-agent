import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { arabic } from './ar/index'
import { guessLang, Lang, saveLang, setCurrentLang, translate, Vars } from './translate'

type I18n = { lang: Lang; dir: 'ltr' | 'rtl'; t: (key: string, vars?: Vars) => string; setLang: (lang: Lang) => void }

const I18nContext = createContext<I18n>({ lang: 'en', dir: 'ltr', t: (key) => key, setLang: () => {} })

/** Holds the chosen language and flips the whole page to right-to-left for Arabic. */
export function I18nProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(() => { const first = guessLang(); setCurrentLang(first); return first })
  const dir = lang === 'ar' ? 'rtl' : 'ltr'

  useEffect(() => {
    document.documentElement.lang = lang
    document.documentElement.dir = dir
  }, [lang, dir])

  const setLang = useCallback((next: Lang) => { setCurrentLang(next); saveLang(next); setLangState(next) }, [])
  const t = useCallback((key: string, vars?: Vars) => translate(arabic, lang, key, vars), [lang])
  const value = useMemo(() => ({ lang, dir, t, setLang }), [lang, dir, t, setLang]) as I18n
  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>
}

/** `const { t } = useT()` then `t('Sign in')`. */
export const useT = () => useContext(I18nContext)
