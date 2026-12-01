import { ReactNode } from 'react'
import { BrandMark } from '../BrandMark'
import { PixelField } from './PixelField'

/** Form on the left where the eye lands first; the healing pixel field fills the right. */
export function AuthLayout({ children, title, copy }: { children: ReactNode; title: string; copy: string }) {
  return (
    <div className="auth">
      <div className="auth-form-side">
        <BrandMark to="/" />
        <main id="main" className="auth-form">{children}</main>
        <nav className="row small muted"><a href="/about">About</a><a href="/contact">Contact</a></nav>
      </div>
      <aside className="auth-art">
        <PixelField />
        <div className="auth-art-copy"><h2>{title}</h2><p>{copy}</p></div>
      </aside>
    </div>
  )
}
