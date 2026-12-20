import { useEffect } from 'react'
import { Link, Outlet } from 'react-router-dom'
import { getMe, parseUser } from '../api/auth'
import { useAuth } from '../context/AuthContext'
import useSessionGuard from '../lib/useSessionGuard'
import Brand from './Brand'
import UserMenu from './UserMenu'

// Layout for every signed-in page: sidebar, top bar, and the page itself in <Outlet />.
export default function AppShell() {
  const { token, updateUser } = useAuth()
  const guard = useSessionGuard()

  // Refresh the user once per visit. An expired or invalid token sends the user to Login.
  useEffect(() => {
    let active = true
    getMe(token)
      .then((data) => {
        if (active && data?.user) updateUser(parseUser(data.user))
      })
      .catch(guard)
    return () => {
      active = false
    }
  }, [token, updateUser, guard])

  return (
    <div className="app">
      <aside className="sidebar">
        <Brand to="/dashboard" />
        <nav className="side-nav" aria-label="Main">
          <Link className="side-link active" to="/dashboard">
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
          <UserMenu />
        </header>
        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}