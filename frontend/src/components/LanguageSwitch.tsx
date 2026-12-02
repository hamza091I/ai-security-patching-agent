import { Languages } from 'lucide-react'
import { useT } from '../i18n/I18nProvider'

/** One button that flips between English and Arabic. Shows the language you'd switch to. */
export function LanguageSwitch({ className = 'btn btn-ghost btn-sm' }: { className?: string }) {
  const { lang, setLang } = useT()
  const next = lang === 'ar' ? 'en' : 'ar'
  return (
    <button type="button" className={className} onClick={() => setLang(next)} lang={next}
      aria-label={next === 'ar' ? 'التبديل إلى العربية' : 'Switch to English'}>
      <Languages size={16} aria-hidden /> <span className="hide-on-phone">{next === 'ar' ? 'العربية' : 'English'}</span>
    </button>
  )
}
