import { useCallback, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

// Returns guard(err). On a 401 it clears the session, sends the user to Login and returns true.
// The returned function keeps the same identity, so it is safe in effect dependency lists.
export default function useSessionGuard() {
  const { signOut } = useAuth()
  const navigate = useNavigate()
  const latest = useRef({ signOut, navigate })
  latest.current = { signOut, navigate }

  return useCallback((err) => {
    if (err?.status !== 401) return false
    latest.current.signOut()
    latest.current.navigate('/login', { replace: true })
    return true
  }, [])
}