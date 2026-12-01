import { Link } from 'react-router'
import { Skeleton } from './ui/Bits'
import { useEngines } from '../data/insights'

export default function EngineSummary() {
  const { data, isPending } = useEngines()
  if (isPending) return <Skeleton height={200} />
  if (!data) return null
  return (
    <section className="panel">
      <div className="spread"><h2>Who found what</h2><Link to="/app/engines" className="small">Engine details</Link></div>
      <div className="grid-4">
        {data.engines.map((e) => (
          <div key={e.id} className="stat"><strong>{e.findings}</strong><span>{e.name}, {e.rules} rules</span></div>
        ))}
      </div>
    </section>
  )
}
