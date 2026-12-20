import { Link } from 'react-router-dom'

export function LogoMark({ size = 28 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="8" fill="#26327F" />
      <path d="M9 6v20M16 6v20M23 6v20" stroke="#fff" strokeOpacity=".35" strokeWidth="2" strokeLinecap="round" />
      <path d="M4 22c6 0 6-12 12-12s6 0 12 0" fill="none" stroke="#C4364A" strokeWidth="3.2" strokeLinecap="round" />
    </svg>
  )
}

export default function Brand({ to = '/' }) {
  return (
    <Link to={to} className="brand" aria-label="Loomi home">
      <LogoMark />
      <span>Loomi</span>
    </Link>
  )
}
