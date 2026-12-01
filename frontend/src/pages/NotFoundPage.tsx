import { Link } from 'react-router'
import { PublicLayout } from '../components/layout/PublicLayout'

export default function NotFoundPage() {
  return (
    <PublicLayout>
      <section className="stack" style={{ maxWidth: 520 }}>
        <h1>This page doesn't exist</h1>
        <p className="muted">The link may be old or mistyped.</p>
        <div><Link className="btn btn-primary" to="/app">Go to your workspace</Link></div>
      </section>
    </PublicLayout>
  )
}
