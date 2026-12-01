import { Link } from 'react-router'

/** The Tarmeem mark: a 3x3 tile grid with one mended seam. */
export function BrandMark({ to = '/app' }: { to?: string }) {
  return (
    <Link to={to} className="brand" aria-label="Tarmeem home">
      <span className="brand-mark" aria-hidden>
        <svg width="18" height="18" viewBox="0 0 18 18">
          {[0, 6, 12].flatMap((y) => [0, 6, 12].map((x) => (
            <rect key={`${x}${y}`} x={x} y={y} width="5" height="5" rx="1.2" fill={x === 6 && y === 6 ? '#eef2f8' : '#5d6e8f'} />
          )))}
        </svg>
      </span>
      Tarmeem
    </Link>
  )
}
