import { Link } from 'react-router'
import { Skeleton } from './ui/Bits'
import { useEngines } from '../data/insights'
import { useT } from '../i18n/I18nProvider'

export default function EngineSummary() {
  const { data, isPending } = useEngines()
  const { t } = useT()
  if (isPending) return <Skeleton height={200} />
  if (!data) return null
  return (
    <section className="panel">
      <div className="spread"><h2>{t('Who found what')}</h2><Link to="/app/engines" className="small">{t('Engine details')}</Link></div>
      <div className="grid-4">
        {data.engines.map((e) => (
          <div key={e.id} className="stat"><strong>{e.findings}</strong><span>{t('{name}, {rules} rules', { name: e.name, rules: e.rules })}</span></div>
        ))}
      </div>
    </section>
  )
}
