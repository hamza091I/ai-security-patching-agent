import type { ReactElement } from 'react'
import { useT } from '../../i18n/I18nProvider'

const ICONS: Record<string, ReactElement> = {
  github: <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden fill="currentColor"><path d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.04 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.58.23 2.75.11 3.04.74.81 1.19 1.84 1.19 3.1 0 4.42-2.7 5.39-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5Z" /></svg>,
  google: <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden><path fill="#d7deea" d="M21.6 12.23c0-.68-.06-1.36-.18-2.02H12v3.83h5.39a4.6 4.6 0 0 1-2 3.02v2.5h3.23c1.9-1.75 2.98-4.32 2.98-7.33Z" /><path fill="#b8c3d6" d="M12 22c2.7 0 4.97-.9 6.62-2.43l-3.23-2.5c-.9.6-2.04.95-3.39.95-2.6 0-4.81-1.76-5.6-4.12H3.07v2.58A10 10 0 0 0 12 22Z" /><path fill="#8c9ab3" d="M6.4 13.9a6 6 0 0 1 0-3.8V7.52H3.07a10 10 0 0 0 0 8.96L6.4 13.9Z" /><path fill="#eef2f8" d="M12 5.98c1.47 0 2.79.5 3.83 1.5l2.86-2.86A9.6 9.6 0 0 0 12 2a10 10 0 0 0-8.93 5.52L6.4 10.1C7.19 7.74 9.4 5.98 12 5.98Z" /></svg>,
}

/** "Continue with GitHub/Google". Only shows providers the server has keys for. */
export function SsoButtons({ providers }: { providers: string[] }) {
  const { t } = useT()
  if (!providers.length) return null
  return (
    <>
      <div className="divider">{t('or')}</div>
      <div className="grid-2" style={{ gap: 8 }}>
        {providers.map((p) => (
          <a key={p} className="btn" href={`/api/v1/auth/sso/${p}/start/`}>{ICONS[p]} {p === 'github' ? 'GitHub' : 'Google'}</a>
        ))}
      </div>
    </>
  )
}
