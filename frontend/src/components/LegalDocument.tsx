import { PublicLayout } from './layout/PublicLayout'
import { useT } from '../i18n/I18nProvider'

export type LegalSection = { heading: string; body: string[] }
export type LegalText = { title: string; updated: string; intro: string; sections: LegalSection[] }

/** Lays out a legal page (terms, privacy) in the reader's language. */
export function LegalDocument({ en, ar }: { en: LegalText; ar: LegalText }) {
  const { lang, t } = useT()
  const doc = lang === 'ar' ? ar : en
  return (
    <PublicLayout>
      <article className="legal stack">
        <header className="stack" style={{ gap: 8 }}>
          <h1>{doc.title}</h1>
          <p className="muted small">{t('Last updated')}: {doc.updated}</p>
          <p className="muted">{doc.intro}</p>
        </header>
        {doc.sections.map((section, i) => (
          <section key={section.heading} className="stack" style={{ gap: 8 }}>
            <h2>{i + 1}. {section.heading}</h2>
            {section.body.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
          </section>
        ))}
        <p className="muted small">{t('Questions about this page? Write to')} <a href="mailto:tarmeem.official@gmail.com" dir="ltr">tarmeem.official@gmail.com</a></p>
      </article>
    </PublicLayout>
  )
}
