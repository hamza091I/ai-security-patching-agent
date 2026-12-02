import { Link } from 'react-router'
import { PublicLayout } from '../components/layout/PublicLayout'
import { useT } from '../i18n/I18nProvider'

export default function NotFoundPage() {
  const { t } = useT()
  return (
    <PublicLayout>
      <section className="stack" style={{ maxWidth: 520 }}>
        <h1>{t("This page doesn't exist")}</h1>
        <p className="muted">{t('The link may be old or mistyped.')}</p>
        <div><Link className="btn btn-primary" to="/app">{t('Go to your workspace')}</Link></div>
      </section>
    </PublicLayout>
  )
}
