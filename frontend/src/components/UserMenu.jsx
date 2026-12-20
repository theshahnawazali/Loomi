import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { firstName } from '../lib/displayName'
import EditProfileDialog from './EditProfileDialog'

export default function UserMenu() {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState(false)
  const ref = useRef(null)

  // Close on outside click or Escape.
  useEffect(() => {
    if (!open) return
    const onDown = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false)
    }
    const onKey = (e) => {
      if (e.key === 'Escape') setOpen(false)
    }
    document.addEventListener('mousedown', onDown)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onDown)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])

  const fullName = user?.name || firstName(user)
  const initial = fullName.charAt(0).toUpperCase()
  const since = user?.createdAt
    ? new Date(user.createdAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
    : null

  function onLogout() {
    signOut()
    navigate('/', { replace: true })
  }

  function onEdit() {
    setOpen(false)
    setEditing(true)
  }

  return (
    <div className="user-menu" ref={ref}>
      <button
        type="button"
        className="user-trigger"
        aria-haspopup="true"
        aria-expanded={open}
        onClick={() => setOpen((o) => !o)}
      >
        <span className="avatar" aria-hidden="true">
          {initial}
        </span>
        <span className="user-name">{fullName}</span>
      </button>

      {open && (
        <div className="user-pop" role="dialog" aria-label="Your account">
          <div className="user-pop-head">
            <span className="avatar avatar-lg" aria-hidden="true">
              {initial}
            </span>
            <div>
              <p className="pop-name">{fullName}</p>
              <p className="pop-email">{user?.email}</p>
            </div>
          </div>

          {(since || user?.pendingEmail) && (
            <dl className="pop-details">
              {user?.pendingEmail && (
                <div>
                  <dt>Pending email</dt>
                  <dd>{user.pendingEmail}</dd>
                </div>
              )}
              {since && (
                <div>
                  <dt>Member since</dt>
                  <dd>{since}</dd>
                </div>
              )}
            </dl>
          )}

          <div className="pop-actions">
            <button type="button" className="btn btn-ghost btn-sm" onClick={onEdit}>
              Edit profile
            </button>
            <button type="button" className="btn btn-ghost btn-sm" onClick={onLogout}>
              Log out
            </button>
          </div>
        </div>
      )}

      <EditProfileDialog open={editing} onClose={() => setEditing(false)} />
    </div>
  )
}