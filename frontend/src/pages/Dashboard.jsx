import { useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { getMe, parseUser } from '../api/auth'
import Brand from '../components/Brand'
import UserMenu from '../components/UserMenu'
import { useAuth } from '../context/AuthContext'
import { firstName } from '../lib/displayName'
import useTitle from '../lib/useTitle'

export default function Dashboard() {
  useTitle('Dashboard')
  const navigate = useNavigate()
  const { user, token, signOut, updateUser } = useAuth()

  // Refresh the user from the API on load. An expired or invalid token sends the user to Login.
  useEffect(() => {
    let active = true
    getMe(token)
      .then((data) => {
        if (active && data?.user) updateUser(parseUser(data.user))
      })
      .catch((err) => {
        if (err.status === 401) {
          signOut()
          navigate('/login', { replace: true })
        }
      })
    return () => {
      active = false
    }
  }, [token]) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="app">
      <aside className="sidebar">
        <Brand to="/dashboard" />
        <nav className="side-nav" aria-label="Main">
          <Link className="side-link active" to="/dashboard" aria-current="page">
            Projects
          </Link>
          <span className="side-link disabled" aria-disabled="true">
            Datasets <span className="tag">Soon</span>
          </span>
          <span className="side-link disabled" aria-disabled="true">
            Models <span className="tag">Soon</span>
          </span>
        </nav>
      </aside>

      <div className="app-main">
        <header className="topbar">
          <span className="topbar-title">Dashboard</span>
          <UserMenu />
        </header>

        <main className="content">
          <div className="page-head">
            <div>
              <h1>Hi, {firstName(user)}</h1>
              <p>Your projects live here.</p>
            </div>
            <button type="button" className="btn btn-primary" disabled title="Projects are coming soon">
              New project
            </button>
          </div>

          <section className="empty">
            <svg width="120" height="72" viewBox="0 0 120 72" aria-hidden="true">
              <defs>
                <pattern id="empty-cloth" width="12" height="12" patternUnits="userSpaceOnUse">
                  <path d="M12 0H0V12" fill="none" stroke="#26327F" strokeOpacity=".18" />
                </pattern>
              </defs>
              <rect width="120" height="72" rx="10" fill="url(#empty-cloth)" />
              <path
                d="M8 52C32 52 32 20 60 20S88 36 112 36"
                fill="none"
                stroke="#C4364A"
                strokeWidth="3.5"
                strokeLinecap="round"
              />
            </svg>
            <h2>No projects yet</h2>
            <p>A project holds a dataset and every model you train on it. Your first one will show up here.</p>
          </section>
        </main>
      </div>
    </div>
  )
}