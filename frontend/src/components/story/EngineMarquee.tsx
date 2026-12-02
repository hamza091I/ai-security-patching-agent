import { useScrollProgress } from '../../hooks/useScrollProgress'
import { useT } from '../../i18n/I18nProvider'

const WORDS = ['Python AST', 'Bandit', 'JS/TS rules', 'Catalog', 'IaC', 'Secrets']

/** Engine names in huge type, sliding sideways as you scroll. The one in the middle turns solid. */
export function EngineMarquee() {
  const { ref, progress } = useScrollProgress<HTMLDivElement>()
  const { t } = useT()
  const active = Math.min(WORDS.length - 1, Math.floor(progress * WORDS.length))
  return (
    <div ref={ref} className="marquee" dir="ltr" aria-label={t('Engines: {list}', { list: WORDS.join(', ') })}>
      <div className="marquee-track" style={{ transform: `translateX(${25 - progress * 110}%)` }} aria-hidden>
        {WORDS.map((word, i) => <span key={word} className={`marquee-word ${i === active ? 'solid' : ''}`}>{word}</span>)}
      </div>
    </div>
  )
}
