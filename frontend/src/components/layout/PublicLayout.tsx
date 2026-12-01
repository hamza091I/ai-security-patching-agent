import { ReactNode } from 'react'
import { Link } from 'react-router'
import { BrandMark } from '../BrandMark'
import { useSession } from '../../data/session'

export function PublicLayout({ children }: { children: ReactNode }) {
  const { data } = useSession()
  return (
    <div className="public">
      <header className="public-nav">
        <BrandMark to={data?.authenticated ? '/app' : '/'} />
        <nav aria-label="Site">
          <Link className="btn btn-ghost btn-sm" to="/about">About</Link>
          <Link className="btn btn-ghost btn-sm" to="/contact">Contact</Link>
          {data?.authenticated
            ? <Link className="btn btn-primary btn-sm" to="/app">Open workspace</Link>
            : <><Link className="btn btn-ghost btn-sm" to="/login">Sign in</Link><Link className="btn btn-primary btn-sm" to="/signup">Create account</Link></>}
        </nav>
      </header>
      <main id="main">{children}</main>
      <footer><span>Tarmeem. Find it, fix it, prove it.</span><a href="mailto:tarmeem.official@gmail.com">tarmeem.official@gmail.com</a></footer>
    </div>
  )
}
